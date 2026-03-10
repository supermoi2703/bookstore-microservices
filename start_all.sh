#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# start_all.sh  —  Start all BookStore microservices
# Run from project root:  bash start_all.sh
# ─────────────────────────────────────────────────────────────────────────────

BASE="$(cd "$(dirname "$0")" && pwd)"
VENV="$BASE/.venv/bin/python"

if [ ! -f "$VENV" ]; then
    echo "venv not found at $VENV — using system python3"
    VENV="python3"
fi

run_service() {
    local name="$1"
    local dir="$2"
    local port="$3"
    echo "Starting $name on port $port ..."
    cd "$BASE/$dir"
    $VENV manage.py runserver "0.0.0.0:$port" &
    cd "$BASE"
}

# ── Core services ──────────────────────────────────────────────────────────
run_service "book-service"           "book-service"           8001
run_service "cart-service"           "cart-service"           8002
run_service "customer-service"       "customer-service"       8003
run_service "order-service"          "order-service"          8004
run_service "pay-service"            "pay-service"            8005
run_service "ship-service"           "ship-service"           8006
run_service "comment-rate-service"   "comment-rate-service"   8007
run_service "staff-service"          "staff-service"          8008
run_service "manager-service"        "manager-service"        8009
run_service "catalog-service"        "catalog-service"        8010
run_service "recommender-ai-service" "recommender-ai-service" 8011

# ── API Gateway ─────────────────────────────────────────────────────────────
run_service "gateway"                "gateway"                8000

echo ""
echo "All services started!"
echo "  Gateway UI : http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop all services."
wait
