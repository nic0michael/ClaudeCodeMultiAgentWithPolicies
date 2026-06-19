#!/usr/bin/env bash
# chmod +x stop.sh
# Run from the frontend/ directory: ./stop.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -f .frontend.pid ]; then
    echo "No running frontend found (.frontend.pid missing)."
    exit 0
fi

PID=$(cat .frontend.pid)

if kill "$PID" 2>/dev/null; then
    echo "Frontend stopped (PID $PID)."
else
    echo "Process $PID was already stopped."
fi

rm -f .frontend.pid
