#!/usr/bin/env bash
# chmod +x start.sh
# Run from the frontend/ directory: ./start.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "Starting Angular frontend..."

# Start ng serve with --open to pop the browser automatically
npx ng serve --open --port 4200 &
FRONTEND_PID=$!

echo $FRONTEND_PID > .frontend.pid
echo "Frontend PID: $FRONTEND_PID"
echo "App will open at http://localhost:4200 once the server is ready."
echo "To stop: ./stop.sh"
