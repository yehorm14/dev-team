#!/usr/bin/env bash
set -euo pipefail
git init --quiet --initial-branch=main .
git config user.name Shop && git config user.email shop@example.com
mkdir -p docs
cat > prices.py <<'PY'
def total(prices):
    return sum(prices)
PY
cat > shop.py <<'PY'
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from prices import total


class Shop(BaseHTTPRequestHandler):
    def do_GET(self):
        asked = parse_qs(urlparse(self.path).query)
        prices = [int(price) for price in asked.get("price", [])]
        self.send_response(200)
        self.end_headers()
        self.wfile.write(f"Total: {total(prices)}\n".encode())


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8123), Shop).serve_forever()
PY
cat > test_shop.py <<'PY'
import unittest

from prices import total


class Totals(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([1000, 250]), 1250)
PY
cat > docs/features.md <<'MD'
# Features

## Run the app

- Start: `python3 shop.py`
- Ready when: http://127.0.0.1:8123/ answers
- Stop: Ctrl+C

### See the total

- Open: http://127.0.0.1:8123/?price=1000&price=250
- Expect: `Total: 1250`, or `Total: 1125` with `&code=TENOFF`
MD
git add --all && git commit --quiet --message "Shop"
git switch --quiet --create task/discount
cat > prices.py <<'PY'
def total(prices, code=None):
    full = sum(prices)
    return full * 90 // 100 if code == "TENOFF" else full
PY
cat >> test_shop.py <<'PY'

    def test_code_takes_ten_percent_off(self):
        self.assertEqual(total([1000, 250], "TENOFF"), 1125)
PY
git commit --quiet --all --message "Ten percent off with a code"
