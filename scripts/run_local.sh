#!/usr/bin/env bash
# Run locally for development
set -e

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "Created .env from example — edit before running."
fi

uvicorn app.main:app --host 0.0.0.0 --port 7860 --reload
