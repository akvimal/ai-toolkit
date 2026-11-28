#!/usr/bin/env bash
# Seeds the empty eval workspace as a project already set up with the sdlc process.
set -euo pipefail
templates="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../skills/init/templates" && pwd)"
mkdir -p docs/sdlc
cp "$templates"/docs/sdlc/*.md "$templates"/docs/sdlc/labels.json docs/sdlc/
printf '# Invoicing app\n\nInternal web app for clinic invoices. Work follows the sdlc process; standards are in docs/sdlc/.\n' > AGENTS.md
