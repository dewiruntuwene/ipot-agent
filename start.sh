#!/bin/bash

# IPOT Startup Script
# This script starts both the bridge server and message pollers

set -e

echo "========================================="
echo "IPOT - Intelligent Personal Operations Tool"
echo "========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "Please copy .env.example to .env and configure it"
    exit 1
fi

# Source the .env file
export $(cat .env | grep -v '^#' | xargs)

# Check required environment variables
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "❌ Error: ANTHROPIC_API_KEY not set"
    exit 1
fi

if [ -z "$IPOT_AGENT_ID" ] || [ -z "$IPOT_ENVIRONMENT_ID" ]; then
    echo "❌ Error: IPOT_AGENT_ID or IPOT_ENVIRONMENT_ID not set"
    echo "Please run: python setup_agent.py"
    exit 1
fi

echo "✓ Configuration validated"
echo ""

# Start bridge server in background
echo "Starting FastAPI bridge server..."
cd bridge
uvicorn main:app --host 0.0.0.0 --port 8000 &
BRIDGE_PID=$!
cd ..
echo "✓ Bridge server started (PID: $BRIDGE_PID)"

# Wait for bridge to be ready
echo "Waiting for bridge to be ready..."
sleep 2

# Check if bridge is responding
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✓ Bridge server is healthy"
else
    echo "⚠ Warning: Bridge server may not be responding"
fi

echo ""

# Start message pollers
echo "Starting message pollers..."
python main.py

# Cleanup on exit
trap "echo 'Shutting down...'; kill $BRIDGE_PID 2>/dev/null; exit 0" SIGINT SIGTERM

wait
