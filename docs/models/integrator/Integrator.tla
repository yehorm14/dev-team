---------------------------- MODULE Integrator ----------------------------
EXTENDS Naturals, FiniteSets

CONSTANTS
  Tasks, Risky, Mergers, Versions, None,
  OneMergerAtATime, CompareBeforeLanding, VerdictIsForTheCommit, ApprovalIsForTheCommit,
  ApprovalIsForWhatWasHeld

VARIABLES
  head,       \* the newest commit on each task branch
  verified,   \* the commits a verifier passed
  held,       \* the commits the integrator checked and then held for the person
  approved,   \* the commits the person approved
  dev,        \* what the shared branch holds
  worktree,   \* the one folder where combined code is tested
  lock,       \* the merger that holds the lock
  merger,     \* what each merger is doing
  landed      \* every landing: what was tested, and what dev became

vars == <<head, verified, held, approved, dev, worktree, lock, merger, landed>>

Commits == Tasks \X Versions
Teammate == <<"teammate", 1>>
Idle == [step |-> "idle", commit |-> None, base |-> {}, tested |-> {}]

Init ==
  /\ head = [t \in Tasks |-> 1]
  /\ verified = {}
  /\ held = {}
  /\ approved = {}
  /\ dev = {}
  /\ worktree = {}
  /\ lock = None
  /\ merger = [m \in Mergers |-> Idle]
  /\ landed = {}

Build(t) ==
  /\ head[t] + 1 \in Versions
  /\ head' = [head EXCEPT ![t] = @ + 1]
  /\ UNCHANGED <<verified, held, approved, dev, worktree, lock, merger, landed>>

Verify(t) ==
  /\ verified' = verified \union {<<t, head[t]>>}
  /\ UNCHANGED <<head, held, approved, dev, worktree, lock, merger, landed>>

Approve(t) ==
  /\ t \in Risky
  /\ ApprovalIsForWhatWasHeld => <<t, head[t]>> \in held
  /\ approved' = approved \union {<<t, head[t]>>}
  /\ UNCHANGED <<head, verified, held, dev, worktree, lock, merger, landed>>

TeammatePushes ==
  /\ Teammate \notin dev
  /\ dev' = dev \union {Teammate}
  /\ UNCHANGED <<head, verified, held, approved, worktree, lock, merger, landed>>

HasVerdict(c) ==
  IF VerdictIsForTheCommit THEN c \in verified ELSE \E v \in Versions : <<c[1], v>> \in verified

HasApproval(c) ==
  \/ c[1] \notin Risky
  \/ IF ApprovalIsForTheCommit THEN c \in approved ELSE \E v \in Versions : <<c[1], v>> \in approved

Take(m, t) ==
  LET c == <<t, head[t]>> IN
  /\ merger[m].step = "idle"
  /\ OneMergerAtATime => lock = None
  /\ c \notin dev
  /\ HasVerdict(c)
  /\ lock' = m
  /\ worktree' = dev \union {c}
  /\ merger' = [merger EXCEPT ![m] = [step |-> "testing", commit |-> c, base |-> dev, tested |-> {}]]
  /\ UNCHANGED <<head, verified, held, approved, dev, landed>>

ChecksPass(m) ==
  /\ merger[m].step = "testing"
  /\ merger' = [merger EXCEPT ![m].step = "landing", ![m].tested = worktree]
  /\ UNCHANGED <<head, verified, held, approved, dev, worktree, lock, landed>>

Release(m) ==
  /\ lock' = IF lock = m THEN None ELSE lock
  /\ merger' = [merger EXCEPT ![m] = Idle]

ChecksFail(m) ==
  /\ merger[m].step = "testing"
  /\ Release(m)
  /\ UNCHANGED <<head, verified, held, approved, dev, worktree, landed>>

Hold(m) ==
  /\ merger[m].step = "landing"
  /\ ~HasApproval(merger[m].commit)
  /\ held' = held \union {merger[m].commit}
  /\ Release(m)
  /\ UNCHANGED <<head, verified, approved, dev, worktree, landed>>

StartOver(m) ==
  /\ merger[m].step = "landing"
  /\ dev # merger[m].base
  /\ Release(m)
  /\ UNCHANGED <<head, verified, held, approved, dev, worktree, landed>>

Land(m) ==
  /\ merger[m].step = "landing"
  /\ HasApproval(merger[m].commit)
  /\ CompareBeforeLanding => dev = merger[m].base
  /\ dev' = dev \union worktree
  /\ landed' = landed \union {[tested |-> merger[m].tested, became |-> dev']}
  /\ Release(m)
  /\ UNCHANGED <<head, verified, held, approved, worktree>>

Crash(m) ==
  /\ merger[m].step # "idle"
  /\ Release(m)
  /\ UNCHANGED <<head, verified, held, approved, dev, worktree, landed>>

MergerMoves(m) == ChecksPass(m) \/ ChecksFail(m) \/ Hold(m) \/ StartOver(m) \/ Land(m)

Next ==
  \/ \E t \in Tasks : Build(t) \/ Verify(t) \/ Approve(t)
  \/ TeammatePushes
  \/ \E m \in Mergers : MergerMoves(m) \/ Crash(m) \/ \E t \in Tasks : Take(m, t)

Spec == Init /\ [][Next]_vars /\ \A m \in Mergers : WF_vars(MergerMoves(m))

OnlyTestedCodeLands == \A l \in landed : l.became = l.tested
OnlyVerifiedCodeLands == \A c \in dev \ {Teammate} : c \in verified
RiskyCodeWaitsForThePerson == \A c \in dev : c[1] \in Risky => c \in approved
ThePersonApprovesOnlyCheckedCode == approved \subseteq verified
NothingIsLost == [][dev \subseteq dev']_dev
HeldWorkNeverBlocksTheRest == lock # None ~> lock = None
=============================================================================
