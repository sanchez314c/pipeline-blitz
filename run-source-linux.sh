#!/bin/bash
# run-source-linux.sh -- Run Pipeline Blitz from source
# Usage: ./run-source-linux.sh [command] [args...]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Ensure bin scripts are executable
chmod +x "$SCRIPT_DIR/bin/"*

# Run
exec "$SCRIPT_DIR/bin/blitz" "$@"
