#!/bin/bash

echo "🔄 Cleaning up existing processes..."
pkill -f python || true
# Kill any process using port 8080
lsof -ti:8080 | xargs kill -9 2>/dev/null || true

echo "🗑️  Removing old database..."
rm -f data/acdb.sqlite

echo "🔧 Initializing new database..."
.venv/bin/python init_db.py

echo "🚀 Starting server..."
echo "The server will start at http://localhost:8080"
echo "Use Ctrl+C to stop the server"
echo "Run '.venv/bin/python examples/demo.py' in another terminal to test the demo"
FLASK_APP=run.py FLASK_ENV=development .venv/bin/python run.py --port 8080 