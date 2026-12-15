#!/usr/bin/env python3
"""Build a read-only kanban board of the OpenSpec changes of one or more repositories.

Nothing is stored: every run reads the `openspec/` folder (and the built documentation site, when there is one) of each
repository and writes one static, self-contained HTML file (no internet access needed) with a repository selector.

Columns (derived, never typed):
  Pending                         change still in openspec/changes/
  Applied, not fully implemented  archived change; some element it touches is `planned` or `partial`
  Implemented                     archived change; every tracked element it touches is `implemented`
  Applied, not tracked            archived change that touches no element with an implementation status (shown only when not empty)

Each card links to the change page of the repository's documentation site (`documentation-site/site/<version>/changes/<change>/`)
when that site is built, and otherwise to the change's proposal.

Used by `veloiq docs board`, the documentation actions of the project explorer (TUI) and of VeloIQ Studio.
"""

import json
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from veloiq_framework.documentation_workflow.find_specification_elements_in_modules import (
    ELEMENT_TYPES_IN_MODULE_FOLDERS, find_element_folder, list_element_folders,
)
from veloiq_framework.documentation_workflow.open_file_in_browser import open_file_in_browser
from veloiq_framework.documentation_workflow.record_priority_of_a_change import priority_of_change
from veloiq_framework.documentation_workflow.workflow_constants import (
    CHANGE_PRIORITIES, ELEMENT_TYPE_CAPABILITIES, ELEMENT_TYPE_FEATURES,
)

DEFAULT_SITE = Path("documentation-site") / "site"
COLUMNS = [
    ("pending", "Pending"),
    ("applied", "Applied, not fully implemented"),
    ("implemented", "Implemented"),
    ("untracked", "Applied, not tracked"),
]


def read_front_matter(path):
    """Top-level `key: value` scalars of a file's front matter (no YAML library)."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    result = {}
    for line in text[3:end].splitlines():
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if match:
            result[match.group(1)] = match.group(2).strip().strip("'\"")
    return result


def read_change_meta(change_dir):
    meta = read_front_matter_yaml(change_dir / ".openspec.yaml")
    proposal = change_dir / "proposal.md"
    why = ""
    if proposal.is_file():
        text = proposal.read_text(encoding="utf-8")
        match = re.search(r"##\s*Why\s*\n+(.*?)(?:\n##|\Z)", text, re.S)
        if match:
            why = " ".join(match.group(1).split())
    meta["why"] = why
    meta["summary"] = shorten(why, 200)
    meta["tasks"] = task_progress(change_dir / "tasks.md")
    return meta


def shorten(text, limit):
    """Cut at the end of a sentence or a word, never mid-word."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    sentence = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    if sentence >= limit // 2:
        return cut[:sentence + 1]
    return cut.rsplit(" ", 1)[0].rstrip(",;:") + "\u2026"


def task_progress(path):
    """Checked and total task checkboxes of tasks.md, or None when it has none."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    boxes = re.findall(r"^\s*[-*]\s+\[([ xX])\]", text, re.M)
    if not boxes:
        return None
    return {"done": sum(1 for b in boxes if b != " "), "total": len(boxes)}


def read_front_matter_yaml(path):
    """`created` and the `affected_areas` list of .openspec.yaml."""
    meta = {"created": "", "areas": []}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return meta
    in_areas = False
    for line in lines:
        if line.startswith("created:"):
            meta["created"] = line.split(":", 1)[1].strip().strip("'\"")
            in_areas = False
        elif line.startswith("affected_areas:"):
            in_areas = True
        elif in_areas and line.lstrip().startswith("- "):
            meta["areas"].append(line.lstrip()[2:].strip())
        elif not line.startswith(" "):
            in_areas = False
    return meta


def element_name(spec_file):
    return read_front_matter(spec_file).get("name") or spec_file.parent.name


def index_current_specs(openspec_dir):
    """Map (type, name) to implementation status, for elements that have one."""
    statuses = {}
    specs_dir = openspec_dir / "specs"
    if not specs_dir.is_dir():
        return statuses
    for spec_file in specs_dir.rglob("spec.md"):
        element_type = spec_file.relative_to(specs_dir).parts[0]
        meta = read_front_matter(spec_file)
        status = meta.get("implementation-status")
        if status:
            statuses[(element_type, meta.get("name") or spec_file.parent.name)] = status
    return statuses


def touched_elements(change_dir):
    """(type, name) of every element with a delta specification in the change."""
    specs_dir = change_dir / "specs"
    touched = []
    if not specs_dir.is_dir():
        return touched
    for spec_file in specs_dir.rglob("spec.md"):
        element_type = spec_file.relative_to(specs_dir).parts[0]
        touched.append((element_type, element_name(spec_file)))
    return touched


def site_versions(site_dir):
    """Version folders of the built site, newest first ('unreleased' leads)."""
    if not site_dir.is_dir():
        return []

    versions = [p.name for p in site_dir.iterdir() if p.is_dir() and (p / "changes").is_dir()]
    unreleased = [v for v in versions if v == "unreleased"]
    released = sorted(
        (v for v in versions if v != "unreleased"),
        key=lambda v: [int(n) for n in re.findall(r"\d+", v)],
        reverse=True,
    )
    return unreleased + released


def change_link(site_dir, versions, change_name, out_dir):
    for version in versions:
        page = site_dir / version / "changes" / change_name / "index.html"
        if page.is_file():
            # Relative to the board file, so the link works wherever the file is opened from
            # (a Windows browser cannot follow absolute file:///home/... paths into WSL).
            return quote(os.path.relpath(page.resolve(), out_dir).replace(os.sep, "/"))
    return ""


def source_link(change_dir, out_dir):
    proposal = change_dir / "proposal.md"
    if proposal.is_file():
        return quote(os.path.relpath(proposal.resolve(), out_dir).replace(os.sep, "/"))
    return ""


def classify(archived, touched, statuses):
    """Column, the elements still open, and implemented/total counts of the tracked elements."""
    if not archived:
        return "pending", [], None
    tracked = [(t, n, statuses[(t, n)]) for (t, n) in touched if (t, n) in statuses]
    if not tracked:
        return "untracked", [], None
    open_items = [f"{t}/{n}: {s}" for (t, n, s) in tracked if s != "implemented"]
    counts = {
        "implemented": sum(1 for x in tracked if x[2] == "implemented"),
        "partial": sum(1 for x in tracked if x[2] == "partial"),
        "planned": sum(1 for x in tracked if x[2] not in ("implemented", "partial")),
        "total": len(tracked),
    }
    return ("applied" if open_items else "implemented"), open_items, counts


def modules_of_change_specifications(change_dir, current_specifications_dir):
    """Modules of the elements a change touches: the module folder of each element, and for a feature the module of its capability
    (looked up in the change itself, then in the current specification). Most changes record no `affected_areas`, so this is
    what places them under a module."""
    change_specifications_dir = change_dir / "specs"
    modules = set()
    for element_type in ELEMENT_TYPES_IN_MODULE_FOLDERS:
        modules.update(e.module for e in list_element_folders(change_specifications_dir, element_type) if e.module)
    for feature in list_element_folders(change_specifications_dir, ELEMENT_TYPE_FEATURES):
        capability = read_front_matter(feature.folder / "spec.md").get("capability", "")
        for specifications_dir in (change_specifications_dir, current_specifications_dir):
            capability_folder = find_element_folder(specifications_dir, ELEMENT_TYPE_CAPABILITIES, capability) if capability else None
            if capability_folder is not None:
                if capability_folder.module:
                    modules.add(capability_folder.module)
                break
    return sorted(modules)


def application_module_names(repo):
    """Names of the module folders of the application (`app/modules/*`, or `backend/app/modules/*`), so the module filter
    offers every module of the application and not only those that a change names in `affected_areas`."""
    for modules_dir in (repo / "backend" / "app" / "modules", repo / "app" / "modules"):
        if modules_dir.is_dir():
            return sorted(d.name for d in modules_dir.iterdir() if d.is_dir() and not d.name.startswith(("_", ".")))
    return []


# spec: filter-kanban-board-by-priority :: Priority on each card
# spec: filter-kanban-board-by-priority :: Priority filter
# spec: filter-kanban-board-by-priority :: Combine with other filters
def board_for_repo(repo, out_dir, site_override=None):
    openspec_dir = repo / "openspec"
    changes_dir = openspec_dir / "changes"
    site_dir = (site_override or (repo / DEFAULT_SITE)).resolve()
    versions = site_versions(site_dir)
    statuses = index_current_specs(openspec_dir)

    cards = []
    sources = [(d, False) for d in sorted(changes_dir.iterdir()) if d.is_dir() and d.name != "archive"]
    archive = changes_dir / "archive"
    if archive.is_dir():
        sources += [(d, True) for d in sorted(archive.iterdir()) if d.is_dir()]

    for change_dir, archived in sources:
        name = change_dir.name
        date = ""
        if archived:
            match = re.match(r"^(\d{4}-\d{2}-\d{2})-(.+)$", name)
            if match:
                date, name = match.groups()
        meta = read_change_meta(change_dir)
        meta["areas"] = sorted({*meta["areas"], *modules_of_change_specifications(change_dir, openspec_dir / "specs")})
        column, open_items, counts = classify(archived, touched_elements(change_dir), statuses)
        link = change_link(site_dir, versions, name, out_dir)
        cards.append({
            "name": name,
            "column": column,
            "date": date or meta["created"],
            "areas": meta["areas"],
            "priority": priority_of_change(change_dir),
            "why": meta["why"],
            "summary": meta["summary"],
            "tasks": meta["tasks"],
            "counts": counts,
            "open": open_items,
            "link": link or source_link(change_dir, out_dir),
            "link_kind": "site" if link else "source",
        })
    cards.sort(key=lambda c: c["date"], reverse=True)
    index = openspec_dir / "reverse-views" / "implementation-status-by-epic.md"
    indexed = datetime.fromtimestamp(index.stat().st_mtime).strftime("%Y-%m-%d %H:%M") if index.is_file() else ""
    return {"name": repo.name, "path": str(repo), "site_built": bool(versions), "modules": application_module_names(repo), "status_indexed": indexed, "cards": cards}


def discover(roots):
    found = []
    for root in roots:
        for candidate in [root, *sorted(p for p in root.glob("*") if p.is_dir()),
                          *sorted(p for p in root.glob("*/*") if p.is_dir())]:
            if (candidate / "openspec" / "changes").is_dir() and candidate not in found:
                found.append(candidate)
    return found


# VeloIQ model tones (light, dark); the last entry is the plain tone for changes without a module.
MODULE_TONES = [
    ("#2563eb", "#dbeafe", "#eff6ff", "#1e3a8a", "#93c5fd", "rgba(37,99,235,.22)", "#2563eb",
     "#3b82f6", "#1e3a5f", "#0f2040", "#93c5fd", "#3b82f6", "rgba(59,130,246,.35)", "#93c5fd"),
    ("#0f766e", "#ccfbf1", "#f0fdfa", "#115e59", "#5eead4", "rgba(15,118,110,.22)", "#0f766e",
     "#14b8a6", "#134e4a", "#0c3330", "#5eead4", "#14b8a6", "rgba(20,184,166,.35)", "#5eead4"),
    ("#059669", "#d1fae5", "#ecfdf5", "#065f46", "#6ee7b7", "rgba(5,150,105,.22)", "#047857",
     "#10b981", "#064e3b", "#032b20", "#6ee7b7", "#10b981", "rgba(16,185,129,.35)", "#6ee7b7"),
    ("#d97706", "#fef3c7", "#fffbeb", "#92400e", "#fcd34d", "rgba(217,119,6,.24)", "#b45309",
     "#f59e0b", "#451a03", "#2d1000", "#fcd34d", "#f59e0b", "rgba(245,158,11,.35)", "#fcd34d"),
    ("#7c3aed", "#ede9fe", "#f5f3ff", "#5b21b6", "#c4b5fd", "rgba(124,58,237,.22)", "#6d28d9",
     "#8b5cf6", "#2e1065", "#1a0840", "#c4b5fd", "#8b5cf6", "rgba(139,92,246,.35)", "#c4b5fd"),
    ("#e11d48", "#ffe4e6", "#fff1f2", "#9f1239", "#fda4af", "rgba(225,29,72,.22)", "#be123c",
     "#f43f5e", "#4c0519", "#2d0310", "#fda4af", "#f43f5e", "rgba(244,63,94,.35)", "#fda4af"),
    ("#6b7280", "#f3f4f6", "#f9fafb", "#374151", "#d1d5db", "rgba(55,65,81,.18)", "#4b5563",
     "#9ca3af", "#1f2937", "#111827", "#d1d5db", "#6b7280", "rgba(156,163,175,.3)", "#d1d5db"),
]


def tone_css():
    rules = []
    for i, t in enumerate(MODULE_TONES):
        name = "n" if i == len(MODULE_TONES) - 1 else str(i)
        light = "--solid:%s;--soft:%s;--softer:%s;--tx:%s;--bd:%s;--sh:%s;--link:%s" % t[:7]
        dark = "--solid:%s;--soft:%s;--softer:%s;--tx:%s;--bd:%s;--sh:%s;--link:%s" % t[7:]
        rules.append(".tone%s{%s}" % (name, light))
        rules.append(":root[data-theme=dark] .tone%s{%s}" % (name, dark))
    return "\n".join(rules)


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OpenSpec change board</title>
<script>
// Theme before first paint: the saved choice, else the system preference.
document.documentElement.dataset.theme = localStorage.getItem('specBoardTheme')
  || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
</script>
<style>
:root{color-scheme:light;--bg:#eef1f6;--fg:#1c1e21;--card:#fff;--col:#fff;--muted:#5f6670;--line:#d9dde4;--accent:#2563eb;
  --hdr:#2563eb;--hdr-fg:#fff;--hdr-line:#1d4ed8;--ctl:#fff}
:root[data-theme=dark]{color-scheme:dark;--bg:#0e1013;--fg:#e8eaed;--card:#22252b;--col:#1a1c21;--muted:#9aa1ab;--line:#33373e;--accent:#7aa2ff;
  --hdr:#0f2040;--hdr-fg:#e8eaed;--hdr-line:#1e3a5f;--ctl:#22252b}
/* Columns are neutral: colour on the board means module, the column title says the status. */
.col{--soft:#e9ecf1;--tx:#374151;--bd:#cfd4dc;--sh:rgba(55,65,81,.18)}
:root[data-theme=dark] .col{--soft:#262a31;--tx:#d1d5db;--bd:#3a3f48;--sh:rgba(0,0,0,.45)}
*{box-sizing:border-box}body{margin:0;font:17px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg)}
header{display:flex;gap:14px;align-items:center;padding:14px 24px;flex-wrap:wrap;background:var(--hdr);color:var(--hdr-fg);
  border-bottom:1px solid var(--hdr-line);box-shadow:0 6px 18px -10px rgba(0,0,0,.45);position:sticky;top:0;z-index:10}
h1{font-size:21px;margin:0;letter-spacing:.2px}header label{opacity:.9}
select,input{font:inherit;padding:6px 10px;background:var(--ctl);color:var(--fg);border:1px solid var(--line);border-radius:8px}
.note{color:var(--muted);font-size:14px}header .note{color:var(--hdr-fg);opacity:.8}
#theme{font:inherit;padding:6px 12px;background:rgba(255,255,255,.14);color:var(--hdr-fg);border:1px solid rgba(255,255,255,.35);border-radius:8px;cursor:pointer;margin-left:auto}
#theme:hover{background:rgba(255,255,255,.26)}
main{display:flex;gap:18px;padding:20px 24px;align-items:flex-start;overflow-x:auto}
.col{background:var(--col);border:1px solid var(--bd);border-radius:10px;min-width:320px;flex:1;overflow:hidden;box-shadow:0 8px 20px -16px var(--sh)}
.col h2{font-size:16px;margin:0;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;gap:8px;background:var(--soft);color:var(--tx)}
.col h2 .note{color:var(--tx);background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:0 9px;font-weight:600;min-width:28px;text-align:center}
.colbody{padding:12px;display:flex;flex-direction:column;gap:10px}
.empty{color:var(--muted);text-align:center;padding:18px 0;font-size:14px}
.card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--solid);border-radius:8px;overflow:hidden;
  box-shadow:0 8px 20px -16px var(--sh);transition:transform .12s,box-shadow .12s}
.card:hover{transform:translateY(-1px);box-shadow:0 10px 22px -14px var(--sh)}
.card a,.card .nolink{font-weight:600;word-break:break-word}.card a{color:var(--link);text-decoration:none}.card a:hover{text-decoration:underline}
.chead{background:var(--softer);padding:9px 13px 8px;display:flex;flex-direction:column;gap:2px}
.ctitle{min-width:0}.cmeta{margin-top:5px;display:flex;flex-wrap:wrap;align-items:center;gap:4px 6px}.cmeta .tag{margin:0}.cdate{color:var(--tx);opacity:.8;font-size:13px}
.cbody{padding:9px 13px 12px}
.meta{color:var(--muted);font-size:14px;margin-top:4px}
.tag{display:inline-block;border:1px solid var(--bd);background:var(--softer);color:var(--tx);border-radius:12px;padding:0 9px;margin:4px 4px 0 0;font-size:13px}
button.tag{font:inherit;font-size:13px;cursor:pointer}button.tag:hover,button.tag.on{background:var(--solid);color:#fff;border-color:var(--solid)}
.bar{height:7px;border-radius:4px;background:var(--line);margin-top:6px;display:flex;overflow:hidden}.bar i{display:block;height:100%}
.bar .done{background:#2f9e5b}.bar .part{background:#d9a21b}
.tag.pri{font-weight:600}.pri-critical{background:#b91c1c;color:#fff;border-color:#b91c1c}.pri-high{background:#ea580c;color:#fff;border-color:#ea580c}
.pri-medium{background:#ca8a04;color:#fff;border-color:#ca8a04}.pri-low{background:#2563eb;color:#fff;border-color:#2563eb}.pri-very-low{background:#6b7280;color:#fff;border-color:#6b7280}
.sw{display:inline-block;width:12px;height:12px;border-radius:3px;background:var(--solid);vertical-align:-1px}
.src{display:block;color:var(--muted);font-size:13px;font-weight:400}[hidden]{display:none!important}.sub{flex-basis:100%;margin-top:-6px}
details{margin-top:6px;font-size:14px}summary{cursor:pointer;color:var(--muted)}
.multi{position:relative;margin:0;font-size:17px}.multi>summary{padding:6px 10px;background:var(--ctl);border:1px solid var(--line);border-radius:8px;color:var(--fg)}
.multi>div{max-height:60vh;overflow:auto;position:absolute;z-index:20;top:100%;left:0;margin-top:4px;background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:8px;padding:6px 12px;min-width:300px;box-shadow:0 12px 28px -12px rgba(0,0,0,.4)}
.multi label{display:block;padding:2px 0;white-space:nowrap;opacity:1}
__TONES__
</style></head><body>
<header><h1>OpenSpec change board</h1>
<label>Repository <select id="repo"></select></label>
<details class="multi" id="modsel"><summary>Modules</summary><div id="modlist"></div></details>
<details class="multi" id="colsel"><summary>Columns</summary><div id="collist"></div></details>
<details class="multi" id="prisel"><summary>Priority</summary><div id="prilist"></div></details>
<input id="filter" type="search" placeholder="Filter changes">
<select id="progress" title="Task progress"><option value="">Any progress</option><option value="none">Not started</option>
<option value="some">In progress</option><option value="all">All tasks done</option><option value="notasks">No task list</option></select>
<select id="range" title="Date range"><option value="">Any date</option><option value="7">Last 7 days</option>
<option value="30">Last 30 days</option><option value="custom">Custom range\u2026</option></select>
<span id="dates" hidden><input type="date" id="from" title="From"> <input type="date" id="to" title="To"></span>
<button id="theme" type="button"></button>
<div class="sub"><span class="note" id="info"></span><span class="note" id="stamp"></span></div></header>
<main id="board"></main>
<script id="data" type="application/json">__DATA__</script>
<script>
const data = JSON.parse(document.getElementById('data').textContent);
const columns = __COLUMNS__;
const priorities = __PRIORITIES__;   // [value, label], most urgent first
const repoSel = document.getElementById('repo'), board = document.getElementById('board');
const filter = document.getElementById('filter'), info = document.getElementById('info');
const stamp = document.getElementById('stamp');
const modSel = document.getElementById('modsel'), modList = document.getElementById('modlist');
const progressSel = document.getElementById('progress'), rangeSel = document.getElementById('range');
const datesBox = document.getElementById('dates'), fromIn = document.getElementById('from'), toIn = document.getElementById('to');
const NO_MODULE = '(no module)';
const priSel = document.getElementById('prisel'), priList = document.getElementById('prilist');
let chosenPriorities = new Set(JSON.parse(localStorage.getItem('specBoardPriorities') || '[]'));   // empty means all
priorities.forEach(([value, label]) => {
  const l = document.createElement('label'), cb = document.createElement('input');
  cb.type = 'checkbox'; cb.checked = chosenPriorities.has(value);
  cb.onchange = () => { cb.checked ? chosenPriorities.add(value) : chosenPriorities.delete(value);
    localStorage.setItem('specBoardPriorities', JSON.stringify([...chosenPriorities])); syncPriorities(); render(); };
  l.append(cb, ' ' + label); priList.append(l);
});
function syncPriorities() { priSel.querySelector('summary').textContent = 'Priority' + (chosenPriorities.size ? ' (' + chosenPriorities.size + ')' : ''); }
syncPriorities();
function priorityLabel(value) { return (priorities.find(p => p[0] === value) || [value, value])[1]; }
let modules = new Set();               // chosen modules; empty means all
function moduleOf(c) { return c.areas.length ? c.areas : [NO_MODULE]; }
let toneOf = new Map();                // module -> tone class, distinct within the repository
const toneCount = __TONECOUNT__;
function toneClass(m) { return 'tone' + (toneOf.get(m) ?? 'n'); }
function buildModules(repo) {
  const counts = new Map((repo.modules || []).map(m => [m, 0]));
  repo.cards.forEach(c => moduleOf(c).forEach(m => counts.set(m, (counts.get(m) || 0) + 1)));
  modules = new Set([...modules].filter(m => counts.has(m)));
  toneOf = new Map([...counts.keys()].filter(m => m !== NO_MODULE).sort((a, b) => a.localeCompare(b)).map((m, i) => [m, i % toneCount]));
  modList.replaceChildren();
  [...counts.keys()].sort((a, b) => (a === NO_MODULE) - (b === NO_MODULE) || a.localeCompare(b)).forEach(m => {
    const l = document.createElement('label'), cb = document.createElement('input');
    cb.type = 'checkbox'; cb.checked = modules.has(m); cb.dataset.module = m;
    cb.onchange = () => { cb.checked ? modules.add(m) : modules.delete(m); syncModules(); render(); };
    const sw = el('i', 'sw ' + toneClass(m)); l.append(cb, ' ', sw, ' ' + m + ' (' + counts.get(m) + ')'); modList.append(l);
  });
  syncModules();
}
function syncModules() {
  modList.querySelectorAll('input').forEach(cb => cb.checked = modules.has(cb.dataset.module));
  modSel.querySelector('summary').textContent = 'Modules' + (modules.size ? ' (' + modules.size + ')' : '');
}
function toggleModule(m) { modules.has(m) ? modules.delete(m) : modules.add(m); syncModules(); render(); }
// Column order: changes of several modules first, then one module at a time (A to Z), changes without a module
// last. Inside a group the newest change comes first.
function groupKey(c) { return [c.areas.length > 1 ? 0 : c.areas.length === 1 ? 1 : 2, [...c.areas].sort().join(', ')]; }
function byModuleGroup(a, b) {
  const [ta, ka] = groupKey(a), [tb, kb] = groupKey(b);
  return ta - tb || ka.localeCompare(kb) || (b.date || '').localeCompare(a.date || '') || a.name.localeCompare(b.name);
}
function inProgress(c, kind) {
  if (!kind) return true;
  if (kind === 'notasks') return !c.tasks;
  if (!c.tasks) return false;
  return kind === 'none' ? c.tasks.done === 0 : kind === 'all' ? c.tasks.done === c.tasks.total : c.tasks.done > 0 && c.tasks.done < c.tasks.total;
}
function inRange(c) {
  const r = rangeSel.value; if (!r) return true;
  if (!c.date) return false;
  if (r === 'custom') return (!fromIn.value || c.date >= fromIn.value) && (!toIn.value || c.date <= toIn.value);
  const limit = new Date(Date.now() - Number(r) * 86400000), pad = n => String(n).padStart(2, '0');
  return c.date >= limit.getFullYear() + '-' + pad(limit.getMonth() + 1) + '-' + pad(limit.getDate());
}
data.repos.forEach((r, i) => repoSel.add(new Option(r.name + ' (' + r.cards.length + ')', i)));
const colSel = document.getElementById('colsel'), colList = document.getElementById('collist');
const hiddenByDefault = ['implemented'];
let shown = new Set(JSON.parse(localStorage.getItem('specBoardColumns') || 'null') || columns.map(c => c[0]).filter(k => !hiddenByDefault.includes(k)));
columns.forEach(([key, title]) => {
  const l = document.createElement('label'), cb = document.createElement('input');
  cb.type = 'checkbox'; cb.checked = shown.has(key);
  cb.onchange = () => { cb.checked ? shown.add(key) : shown.delete(key);
    localStorage.setItem('specBoardColumns', JSON.stringify([...shown])); updateColSummary(); render(); };
  l.append(cb, ' ' + title); colList.append(l);
});
function updateColSummary() { colSel.querySelector('summary').textContent = 'Columns (' + shown.size + '/' + columns.length + ')'; }
updateColSummary();
document.addEventListener('click', e => { if (!colSel.contains(e.target)) colSel.open = false; if (!modSel.contains(e.target)) modSel.open = false; if (!priSel.contains(e.target)) priSel.open = false; });
const saved = localStorage.getItem('specBoardRepo');
if (saved && data.repos.some(r => r.name === saved)) repoSel.value = data.repos.findIndex(r => r.name === saved);
function bar(done, part, total) { const b = el('div', 'bar'), d = el('i', 'done'), p = el('i', 'part');
  d.style.width = (100 * done / total) + '%'; p.style.width = (100 * part / total) + '%'; b.append(d, p); return b; }
function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
function render() {
  const repo = data.repos[repoSel.value]; if (!repo) return;
  localStorage.setItem('specBoardRepo', repo.name);
  info.textContent = repo.path + (repo.site_built ? '' : ' · documentation site not built') + ' · ';
  stamp.textContent = 'board generated ' + data.generated + (repo.status_indexed ? ' · implementation status indexed ' + repo.status_indexed : '');
  const q = filter.value.trim().toLowerCase();
  board.replaceChildren();
  columns.forEach(([key, title]) => {
    const cards = repo.cards.filter(c => c.column === key && (!modules.size || moduleOf(c).some(m => modules.has(m))) && (!chosenPriorities.size || chosenPriorities.has(c.priority)) && inProgress(c, progressSel.value) && inRange(c) && (!q || (c.name + ' ' + c.areas.join(' ')).toLowerCase().includes(q))).sort(byModuleGroup);
    if (!shown.has(key) || (key === 'untracked' && !repo.cards.some(c => c.column === key))) return;
    const col = el('section', 'col ' + key), h = el('h2'), body = el('div', 'colbody'); h.append(el('span', '', title), el('span', 'note', String(cards.length)));
    col.append(h, body);
    if (!cards.length) body.append(el('div', 'empty', 'No changes'));
    cards.forEach(c => {
      const card = el('div', 'card ' + toneClass(moduleOf(c)[0])), head = el('div', 'chead'), title = el('div', 'ctitle'), inner = el('div', 'cbody');
      if (c.link) { const a = el('a', '', c.name); a.href = c.link; a.target = '_blank'; a.rel = 'noopener'; title.append(a);
        if (c.link_kind === 'source') title.append(el('span', 'src', 'proposal, site not built')); } else title.append(el('span', 'nolink', c.name));
      head.append(title); const meta = el('div', 'cmeta');
      meta.append(el('span', 'tag pri pri-' + c.priority, priorityLabel(c.priority)));
      c.areas.forEach(a => { const t = el('button', 'tag ' + toneClass(a) + (modules.has(a) ? ' on' : ''), a); t.type = 'button';
        t.title = 'Add or remove this module in the filter'; t.onclick = () => toggleModule(a); meta.append(t); });
      if (c.date) meta.append(el('span', 'cdate', c.date));
      if (meta.childNodes.length) head.append(meta);
      card.append(head, inner);
      if (c.why) { if (c.summary !== c.why) { const d = el('details'); d.append(el('summary', '', c.summary)); d.append(el('div', 'meta', c.why)); inner.append(d); }
        else inner.append(el('div', 'meta', c.why)); }
      if (c.tasks) { inner.append(el('div', 'meta', c.tasks.done + ' of ' + c.tasks.total + ' tasks done')); inner.append(bar(c.tasks.done, 0, c.tasks.total)); }
      if (c.counts) { const n = c.counts; inner.append(el('div', 'meta', n.implemented + ' of ' + n.total + ' elements implemented' +
          (n.partial || n.planned ? ' (' + [n.partial && n.partial + ' partial', n.planned && n.planned + ' planned'].filter(Boolean).join(', ') + ')' : '')));
        inner.append(bar(n.implemented, n.partial, n.total)); }
      if (c.open.length) { const d = el('details'); d.append(el('summary', '', c.open.length + ' element(s) not implemented'));
        c.open.forEach(o => d.append(el('div', 'meta', o))); inner.append(d); }
      body.append(card);
    });
    board.append(col);
  });
}
const themeBtn = document.getElementById('theme');
function showTheme() { const dark = document.documentElement.dataset.theme === 'dark';
  themeBtn.textContent = dark ? 'Light mode' : 'Dark mode'; themeBtn.setAttribute('aria-pressed', dark); }
themeBtn.onclick = () => { const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = next; localStorage.setItem('specBoardTheme', next); showTheme(); };
showTheme();
repoSel.onchange = () => { modules.clear(); buildModules(data.repos[repoSel.value]); render(); };
progressSel.onchange = render; filter.oninput = render; fromIn.oninput = render; toIn.oninput = render;
rangeSel.onchange = () => { datesBox.hidden = rangeSel.value !== 'custom'; render(); };
buildModules(data.repos[repoSel.value]); render();
</script></body></html>
"""


def write_specification_kanban_board(repositories, output_path, site_folder_override=None):
    """Write the board of `repositories` (folders that have `openspec/changes`) to `output_path` and return that path.

    `site_folder_override` is the documentation site folder relative to each repository (default `documentation-site/site`).
    Raises ValueError when no repository has an `openspec/changes` folder.
    """
    repositories = [Path(r).resolve() for r in repositories if (Path(r) / "openspec" / "changes").is_dir()]
    if not repositories:
        raise ValueError("No repository with openspec/changes found.")
    output_path = Path(output_path).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    boards = [board_for_repo(repo, output_path.parent, (repo / site_folder_override) if site_folder_override else None)
              for repo in repositories]
    generated = datetime.now().strftime("%Y-%m-%d %H:%M")
    payload = json.dumps({"generated": generated, "repos": boards}).replace("</", "<\\/")
    html = (PAGE.replace("__TONECOUNT__", str(len(MODULE_TONES) - 1)).replace("__TONES__", tone_css())
            .replace("__DATA__", payload).replace("__COLUMNS__", json.dumps(COLUMNS))
            .replace("__PRIORITIES__", json.dumps(CHANGE_PRIORITIES)))
    output_path.write_text(html, encoding="utf-8")
    return output_path
