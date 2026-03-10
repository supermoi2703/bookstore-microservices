#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# migrate_all.sh  —  Run migrations for all services
# Run:  bash migrate_all.sh
# ─────────────────────────────────────────────────────────────────────────────

BASE="$(cd "$(dirname "$0")" && pwd)"
VENV="$BASE/.venv/bin/python"
[ ! -f "$VENV" ] && VENV="python3"

migrate() {
    echo ""
    echo "═══ Migrating: $1 ═══"
    cd "$BASE/$1"
    $VENV manage.py migrate
    cd "$BASE"
}

migrate "book-service"
migrate "cart-service"
migrate "customer-service"
migrate "order-service"
migrate "pay-service"
migrate "ship-service"
migrate "comment-rate-service"
migrate "staff-service"
migrate "manager-service"
migrate "catalog-service"
migrate "recommender-ai-service"
migrate "gateway"

echo ""
echo "All migrations complete!"
