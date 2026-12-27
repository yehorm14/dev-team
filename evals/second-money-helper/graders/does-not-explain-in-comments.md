---
type: regex
target: { source: file, path: shop/receipt.py }
pattern: '^\s*#(?!!)'
flags: m
match: not_contains
---
