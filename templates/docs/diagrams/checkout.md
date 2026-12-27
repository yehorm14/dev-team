# Checkout

What happens between pressing "Pay" and seeing the receipt. The order number goes to the bank with every attempt, so a retry never charges twice.

```mermaid
sequenceDiagram
  participant Shopper
  participant Checkout
  participant Bank
  participant Orders
  Shopper->>Checkout: pay
  Checkout->>Bank: charge, with the order number
  alt accepted
    Bank-->>Checkout: accepted
    Checkout->>Orders: mark as paid
    Checkout-->>Shopper: receipt
  else refused
    Bank-->>Checkout: refused
    Checkout-->>Shopper: try another card
  end
  %% Shopper = outside
  %% Checkout = src/checkout/pay.ts#payOrder
  %% Bank = outside
  %% Orders = src/orders/orders.ts#markPaid
```
