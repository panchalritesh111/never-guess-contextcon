# Never Guess — ContextCon starter slice

Built 2026-12-18, ahead of Ritesh's concept approval, so his 1-hour block
goes to login + register + approve instead of starting from zero.
Deadline: 17 Jan 2027 (ContextCon, HackerEarth). Registration still needs
his HackerEarth login in the working browser.

## What already works

Three agents (Intake, Evidence, Reviewer) share one memory record.
Agents never talk directly — everything goes through `SharedMemory`,
which is the seam where the Meko Context Engine plugs in next.

The 3 demo cases from the concept file, running today:

1. **Answered with proof** — "How many days of paid leave?" → 20 days,
   cited to the handbook passage.
2. **Conflicting sources** — refund window 30 days (policy) vs 14 days
   (FAQ) → flagged as conflict, no silent pick.
3. **No evidence** — question outside the documents → abstains and
   hands off to a human. The never-guess moment.

Every run leaves a full trace (question → evidence → verdict) that
replays exactly why the system answered, flagged, or refused.

## Run it

```
python3 never_guess.py
python3 -m pytest -q   # 4 tests: answer, conflict, abstain, trace
```

No keys, no dependencies — Python standard library only.

## Next steps (after concept approval + registration)

1. Swap `SharedMemory`'s local store for the Meko Context Engine.
2. Pick the real demo document set.
3. Metrics from the concept file: citation coverage, correct
   abstentions, trace completeness — measured, never invented.
4. Public GitHub repo + under-5-minute demo video (submission rules).
