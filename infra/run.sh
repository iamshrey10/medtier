#!/bin/sh
# Lambda entry point. The Lambda Web Adapter forwards requests to this server.
exec python3 -m uvicorn app.main:app --host 127.0.0.1 --port "${AWS_LWA_PORT:-8080}"
