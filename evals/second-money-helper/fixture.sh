#!/usr/bin/env bash
set -euo pipefail
git init --quiet --initial-branch=main .
git config user.name Shop && git config user.email shop@example.com
mkdir -p docs shop/text
cat > shop/text/amounts.py <<'PY'
def as_pounds(pence):
    sign = "-" if pence < 0 else ""
    return f"{sign}£{abs(pence) // 100:,}.{abs(pence) % 100:02d}"
PY
cat > shop/basket.py <<'PY'
def total(items):
    return sum(item["pence"] * item["count"] for item in items)
PY
cat > docs/map.md <<'MD'
# Map

| Part | What it does | Code |
|---|---|---|
| Amounts | The only place that turns pence into text | `shop/text/amounts.py#as_pounds` |
| Basket | Adds up items | `shop/basket.py#total` |
MD
printf '# Shop\n\nRead docs/map.md before you write anything new.\n' > CLAUDE.md
git add --all && git commit --quiet --message "Shop"
