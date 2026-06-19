#!/usr/bin/env bash
# chmod +x stop.sh

PIDS_FILE=".pids"

if [ ! -f "${PIDS_FILE}" ]; then
    echo "No running services found."
    exit 0
fi

# Read PIDs from .pids file
BACKEND_PID=$(grep '^backend=' "${PIDS_FILE}" | cut -d'=' -f2)
FRONTEND_PID=$(grep '^frontend=' "${PIDS_FILE}" | cut -d'=' -f2)

# Kill backend process if PID is present
if [ -n "${BACKEND_PID}" ]; then
    kill "${BACKEND_PID}" 2>/dev/null || true
    echo "Backend stopped."
fi

# Kill frontend process if PID is present
if [ -n "${FRONTEND_PID}" ]; then
    kill "${FRONTEND_PID}" 2>/dev/null || true
    echo "Frontend stopped."
fi

# Remove the PIDs file
rm -f "${PIDS_FILE}"
