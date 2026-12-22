#!/usr/bin/env bash
# Thin wrapper so Spec Kit can expose the Python checks as the command's {SCRIPT}.
set -euo pipefail
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/run_checks.py" "$@"
