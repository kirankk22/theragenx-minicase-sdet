#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

RUN_DIR="$(mktemp -d)"
export MINICASE_DB="$RUN_DIR/minicase.db"
export MINICASE_BASE_URL="http://127.0.0.1:8765"

SERVER_PID=""

cleanup() {
    RESULT=$?

    if [[ -n "$SERVER_PID" ]]; then
        kill "$SERVER_PID" 2>/dev/null || true
        wait "$SERVER_PID" 2>/dev/null || true
    fi

    if [[ -f "$RUN_DIR/server.log" ]]; then
        cp "$RUN_DIR/server.log" evidence/runner/server.log
    fi

    rm -rf "$RUN_DIR"

    if [[ $RESULT -eq 0 ]]; then
        echo "All checks completed successfully."
    else
        echo "Checks failed. See evidence/runner/server.log"
    fi

    exit "$RESULT"
}

trap cleanup EXIT

mkdir -p evidence/runner

echo "Starting isolated MiniCase service..."
echo "Database: $MINICASE_DB"
echo "Base URL: $MINICASE_BASE_URL"

python -m uvicorn minicase.main:app \
    --app-dir app \
    --host 127.0.0.1 \
    --port 8765 \
    > "$RUN_DIR/server.log" 2>&1 &

SERVER_PID=$!

echo "Waiting for service readiness..."

READY=0

for attempt in $(seq 1 30); do
    if curl -fsS "$MINICASE_BASE_URL/health" >/dev/null; then
        READY=1
        break
    fi

    if ! kill -0 "$SERVER_PID" 2>/dev/null; then
        echo "Service stopped unexpectedly."
        cat "$RUN_DIR/server.log"
        exit 1
    fi

    sleep 1
done

if [[ "$READY" -ne 1 ]]; then
    echo "Service did not become ready."
    cat "$RUN_DIR/server.log"
    exit 1
fi

echo "Service is ready."

echo "Running API, browser and scoring tests..."
python -m pytest \
    tests/api \
    tests/ui \
    tests/evaluation \
    -v \
    --junitxml=evidence/pytest-results.xml

echo "Running 30-call extractor evaluation..."
python -m tests.evaluation.evaluate_extractor

echo "All automated checks passed."
