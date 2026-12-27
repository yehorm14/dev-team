------------------------------ MODULE Payment ------------------------------
EXTENDS Naturals

CONSTANTS Attempts, OrderNumberIsSent

VARIABLES
  server,    \* what our server is doing for each attempt to pay
  bank,      \* what the bank has done with each attempt
  charges,   \* how often the bank took the money
  known,     \* whether the bank has seen this order number
  paid       \* what our own database says

vars == <<server, bank, charges, known, paid>>

Init ==
  /\ server = [a \in Attempts |-> "new"]
  /\ bank = [a \in Attempts |-> "nothing"]
  /\ charges = 0
  /\ known = FALSE
  /\ paid = FALSE

AskBank(a) ==
  /\ server[a] = "new"
  /\ ~paid
  /\ server' = [server EXCEPT ![a] = "waiting"]
  /\ bank' = [bank EXCEPT ![a] = "asked"]
  /\ UNCHANGED <<charges, known, paid>>

BankCharges(a) ==
  /\ bank[a] = "asked"
  /\ bank' = [bank EXCEPT ![a] = "answered"]
  /\ charges' = IF OrderNumberIsSent /\ known THEN charges ELSE charges + 1
  /\ known' = TRUE
  /\ UNCHANGED <<server, paid>>

SaveAsPaid(a) ==
  /\ server[a] = "waiting"
  /\ bank[a] = "answered"
  /\ server' = [server EXCEPT ![a] = "done"]
  /\ paid' = TRUE
  /\ UNCHANGED <<bank, charges, known>>

ServerRestarts(a) ==
  /\ server[a] = "waiting"
  /\ server' = [server EXCEPT ![a] = "lost"]
  /\ UNCHANGED <<bank, charges, known, paid>>

Next == \E a \in Attempts : AskBank(a) \/ BankCharges(a) \/ SaveAsPaid(a) \/ ServerRestarts(a)

Spec == Init /\ [][Next]_vars

NeverChargedTwice == charges <= 1
PaidMeansCharged == paid => charges = 1
=============================================================================
