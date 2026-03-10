"""
setup_docker.py — Patches all settings.py to use env vars,
then writes Dockerfile + requirements.txt into every service dir.

Run once from project root:
    python3 setup_docker.py
"""
import os, re

BASE = os.path.dirname(os.path.abspath(__file__))
REQUIREMENTS = open(os.path.join(BASE, "requirements.txt")).read()

# ─── service config ────────────────────────────────────────────────────────
# (dir, settings_module_pkg, db_name, [extra_env_var_names_in_settings])
SERVICES = [
    ("book-service",            "book_service",         "book_db",        []),
    ("cart-service",            "cart_service",         "cart_db",        []),
    ("customer-service",        "customer_service",     "customer_db",    ["CART_SERVICE_URL"]),
    ("order-service",           "order_service",        "order_db",       ["CART_SERVICE_URL", "PAY_SERVICE_URL", "SHIP_SERVICE_URL"]),
    ("pay-service",             "pay_service",          "pay_db",         []),
    ("ship-service",            "ship_service",         "ship_db",        []),
    ("comment-rate-service",    "comment_rate_service", "review_db",      []),
    ("staff-service",           "staff_service",        "staff_db",       ["BOOK_SERVICE_URL"]),
    ("manager-service",         "manager_service",      "manager_db",     [
        "BOOK_SERVICE_URL", "CART_SERVICE_URL", "CUSTOMER_SERVICE_URL",
        "ORDER_SERVICE_URL", "PAY_SERVICE_URL", "SHIP_SERVICE_URL",
        "REVIEW_SERVICE_URL", "STAFF_SERVICE_URL",
    ]),
    ("catalog-service",         "catalog_service",      "catalog_db",     ["BOOK_SERVICE_URL", "REVIEW_SERVICE_URL"]),
    ("recommender-ai-service",  "recommender_service",  "recommender_db", ["BOOK_SERVICE_URL", "ORDER_SERVICE_URL", "REVIEW_SERVICE_URL"]),
    ("gateway",                 "gateway_project",      None,             [
        "CUSTOMER_SERVICE_URL", "BOOK_SERVICE_URL", "CART_SERVICE_URL",
        "ORDER_SERVICE_URL", "PAY_SERVICE_URL", "SHIP_SERVICE_URL",
        "REVIEW_SERVICE_URL", "STAFF_SERVICE_URL", "MANAGER_SERVICE_URL",
        "CATALOG_SERVICE_URL", "RECOMMENDER_SERVICE_URL",
    ]),
]

# Default docker-compose service-name URLs (container_name:internal_port)
URL_DEFAULTS = {
    "BOOK_SERVICE_URL":        "http://book:8000",
    "CART_SERVICE_URL":        "http://cart:8000",
    "CUSTOMER_SERVICE_URL":    "http://customer:8000",
    "ORDER_SERVICE_URL":       "http://order:8000",
    "PAY_SERVICE_URL":         "http://pay:8000",
    "SHIP_SERVICE_URL":        "http://ship:8000",
    "REVIEW_SERVICE_URL":      "http://review:8000",
    "STAFF_SERVICE_URL":       "http://staff:8000",
    "MANAGER_SERVICE_URL":     "http://manager:8000",
    "CATALOG_SERVICE_URL":     "http://catalog:8000",
    "RECOMMENDER_SERVICE_URL": "http://recommender:8000",
}

# ─── helper ────────────────────────────────────────────────────────────────

def patch_settings(path, db_name, extra_vars):
    with open(path, encoding="utf-8") as f:
        src = f.read()

    # Add `import os` at top if not there
    if "import os" not in src:
        src = "import os\n" + src

    # Patch DB HOST
    src = re.sub(
        r"'HOST'\s*:\s*'[^']*'",
        "'HOST': os.environ.get('DB_HOST', '127.0.0.1')",
        src,
    )
    # Patch DB PASSWORD
    src = re.sub(
        r"'PASSWORD'\s*:\s*'[^']*'",
        "'PASSWORD': os.environ.get('DB_PASSWORD', 'root123456')",
        src,
    )

    # Patch each known service URL variable
    for var in extra_vars:
        local_default = None
        # find current value in file
        m = re.search(rf"{var}\s*=\s*'([^']+)'", src)
        if m:
            local_default = m.group(1)
        else:
            local_default = URL_DEFAULTS.get(var, "http://127.0.0.1:8000")
        docker_default = URL_DEFAULTS.get(var, local_default)
        # replace with env-var-aware version
        src = re.sub(
            rf"({var}\s*=\s*)'[^']+'",
            rf"\1os.environ.get('{var}', '{docker_default}')",
            src,
        )

    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    print(f"  Patched {path}")


def write_dockerfile(svc_dir, pkg):
    path = os.path.join(BASE, svc_dir, "Dockerfile")
    content = f"""\
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  Dockerfile → {svc_dir}/Dockerfile")


def write_requirements(svc_dir):
    path = os.path.join(BASE, svc_dir, "requirements.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(REQUIREMENTS)
    print(f"  requirements.txt → {svc_dir}/requirements.txt")


# ─── main ──────────────────────────────────────────────────────────────────
for svc_dir, pkg, db_name, extra in SERVICES:
    print(f"\n=== {svc_dir} ===")
    settings_path = os.path.join(BASE, svc_dir, pkg, "settings.py")
    if os.path.exists(settings_path):
        patch_settings(settings_path, db_name, extra)
    else:
        print(f"  WARNING: settings.py not found at {settings_path}")
    write_dockerfile(svc_dir, pkg)
    write_requirements(svc_dir)

print("\nDone! Now create docker-compose.yml and run: docker-compose up --build")
