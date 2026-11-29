#!/bin/bash
# Run the pytest suite from the repository root.

cd "$(dirname "$0")/.."

if [ ! -d "venv" ]; then
    echo "Virtual environment not found."
    echo "  Run: ./scripts/setup.sh"
    exit 1
fi

# shellcheck disable=SC1091
source venv/bin/activate
python -m pytest
exit $?
