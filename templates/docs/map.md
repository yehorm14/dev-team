# Map

What exists, and where. Look here before writing something new: if a part already does the job, use it.

`devteam check` compares this page with the code. Every folder in `source_dirs` has to be here, and every `path#symbol` has to exist.

| Part | What it does | Code | Tests |
|---|---|---|---|
| Checkout | Takes a basket to a paid order | `src/checkout/pay.ts#payOrder` | `src/checkout/pay.test.ts` |
| Money | Every amount and rounding rule. Never do money sums elsewhere | `src/money/money.ts#Money` | `src/money/money.test.ts` |

## Who may use whom

<Which part may call which, and the check that enforces it.>
