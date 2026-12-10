#!/usr/bin/env bash
# Local guardrails, same as CI. Exits non-zero on the first failure.
set -euo pipefail
black --check .
ruff check .
pytest
