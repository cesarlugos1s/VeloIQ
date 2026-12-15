"""Open a generated HTML file in the developer's browser, for `veloiq docs board` and `veloiq docs site build`."""
from __future__ import annotations

import os
import shutil
import subprocess
import webbrowser


# spec: open-documentation-site-after-build :: Same behavior in the project explorer and Studio
def open_file_in_browser(path):
    """Open a file (the kanban board, the documentation site) in the default browser; under WSL, in the Windows one (via a \\wsl.localhost path).

    The browser is detached from this process's standard streams. Studio runs a command such as `veloiq docs board` with its output piped back to
    the page: a browser that inherited that pipe would keep it open after the command ended, and Studio would show "Running..."
    forever.
    """
    detached = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "start_new_session": True}
    explorer, wslpath = shutil.which("explorer.exe"), shutil.which("wslpath")
    if explorer and wslpath:
        windows_path = subprocess.run([wslpath, "-w", str(path)], capture_output=True, text=True).stdout.strip()
        if windows_path:
            subprocess.Popen([explorer, windows_path], **detached)  # explorer.exe reports 1 even on success
            return
    # webbrowser starts the browser with this process's streams: point them at /dev/null while it does.
    saved_streams = [os.dup(1), os.dup(2)]
    null_stream = os.open(os.devnull, os.O_RDWR)
    try:
        os.dup2(null_stream, 1)
        os.dup2(null_stream, 2)
        webbrowser.open(path.resolve().as_uri())
    finally:
        os.dup2(saved_streams[0], 1)
        os.dup2(saved_streams[1], 2)
        for descriptor in (*saved_streams, null_stream):
            os.close(descriptor)
