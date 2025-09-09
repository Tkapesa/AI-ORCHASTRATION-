#!/bin/bash

echo "🚀 Starting AI Orchestrator - Phase 1"
echo "=================================="

# Change to project directory
cd "$(dirname "$0")"

echo ""
echo "📦 Starting backend..."
echo "Starting FastAPI backend on http://localhost:8000"

# Start backend in background
cd backend
/Users/user/Desktop/PHASE-1-FILES/.venv/bin/python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

echo "Backend started with PID: $BACKEND_PID"

# Wait a moment for backend to start
sleep 3

echo ""
echo "🎨 Starting frontend..."
echo "Starting React app on http://localhost:3000"

# Start frontend
cd ../frontend/orchestrator-ui
npm start &
FRONTEND_PID=$!

echo "Frontend started with PID: $FRONTEND_PID"

echo ""
echo "✅ Both services are starting..."
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both services"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "Services stopped."
    exit
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for processes
wait
