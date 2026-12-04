#!/usr/bin/env bash
# Record which requirements the code of the VeloIQ framework implements, in the Product Specification (openspec/).
#
# `veloiq docs spec index-code` reads the `# spec: <element> :: <Requirement>` markers of a host app's layout
# (backend/app and frontend/src/pages), not of the framework repository. This script gives it that layout through
# a temporary folder of links, runs it on this repository's `openspec/`, and then rewrites the temporary paths
# it recorded to the real ones. Run it after changing code that carries a marker, then rebuild the site:
#
#   source <virtual environment>/bin/activate
#   dev_tools/index_spec_code_markers.sh
#   veloiq docs site build -C .
#
# The temporary folder has no git history, so an implemented element is recorded as `unreleased`.
set -euo pipefail

repository_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
package_folder="backend/veloiq_framework"
components_folder="packages/ui/src"
temporary_root="$(mktemp -d)"
trap 'rm -rf "${temporary_root}"' EXIT

ln -s "${repository_root}/openspec" "${temporary_root}/openspec"
# The indexer does not follow linked folders, so the layout is real folders whose files are links (cp -rs).
mkdir -p "${temporary_root}/backend/app" "${temporary_root}/frontend/src/pages"
cp -rs "${repository_root}/${package_folder}/." "${temporary_root}/backend/app/"
cp -rs "${repository_root}/${components_folder}/." "${temporary_root}/frontend/src/pages/"

index_status=0
veloiq docs spec index-code -C "${temporary_root}" || index_status=$?

# The command recorded the temporary layout; point the recorded code references at the real files.
find "${repository_root}/openspec/specs" -name spec.md -exec sed -i \
  -e "/^ *- .*::/ s#- backend/app/#- ${package_folder}/#" \
  -e "/^ *- .*::/ s#- frontend/src/pages/#- ${components_folder}/#" {} +

echo "Markers indexed; paths rewritten to ${package_folder}/"
exit "${index_status}"
