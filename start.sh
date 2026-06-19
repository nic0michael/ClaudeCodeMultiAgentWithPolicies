#!/usr/bin/env bash
# chmod +x start.sh
# Run from the project root: ./start.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

mkdir -p logs

# Seed the database if it does not exist
if [ ! -f "backend/shop.db" ]; then
    echo "Database not found. Running seed script..."
    cd backend
    python seed.py
    cd "$SCRIPT_DIR"
fi

# Start the FastAPI backend
echo "Starting backend..."
cd backend
python main.py >> "$SCRIPT_DIR/logs/backend.log" 2>&1 &
BACKEND_PID=$!
cd "$SCRIPT_DIR"

# Start the Angular frontend with browser auto-open
echo "Starting frontend..."
cd frontend
npx ng serve --open --port 4200 >> "$SCRIPT_DIR/logs/frontend.log" 2>&1 &
FRONTEND_PID=$!
cd "$SCRIPT_DIR"

# Store PIDs
{
    echo "backend=${BACKEND_PID}"
    echo "frontend=${FRONTEND_PID}"
} > .pids

echo "Backend  : http://localhost:8000"
echo "Swagger  : http://localhost:8000/docs"
echo "Frontend : http://localhost:4200  (browser will open automatically)"
echo "Logs     : logs/backend.log  |  logs/frontend.log"
echo "Stop     : ./stop.sh"
