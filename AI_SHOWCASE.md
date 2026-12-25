# AI + PyCharm Workflow Story — JetFeint

This document is submitted for **Bonus Prize: Best AI-Powered Workflow Story**.

## Summary

JetFeint was built by a solo entrant pairing an AI coding agent (OpenAI Codex) with **PyCharm** as the verification and project-management environment. The core lesson of the workflow: the AI was fast at generating gameplay code, but PyCharm's deterministic test runner was what caught a subtle fairness defect that would have ruined a public booth game.

## 1. AI generates a compact first draft, PyCharm breaks false confidence

Codex proposed a 12-signal go/no-go duel and drafted `build.py` to generate signal schedules. Early intuition was that 12 random signals per match were already "random enough". Running the project's card tests in **PyCharm's Python test runner** produced a real failure, preserved verbatim in `docs/pycharm/pytest-before.txt`:

```
##teamcity[testFailed ... message='test_no_free_turns' ...
test_cards.py:8: AssertionError: assert {1} == {0, 1}
=================== 1 failed, 2 passed in 0.20s ====================
```

The failing assertion showed that the signal column for a given round could be `{1}` — all GO, zero HOLD. An attendee standing at the booth for three rounds would learn that the first and last signals never require restraint. That is a social/playability defect, not a syntax bug, and static code generation did not catch it until tests were run under the IDE runner.

## 2. AI and PyCharm iterate against explicit invariants

After seeing PyCharm's diff output (`expected {0, 1}` vs `actual {1}`), Codex replaced the draft generator with a combinatorial design in `build.py`:

- Enumerate combinations of 3 HOLD positions out of an 11-position pool for 12 slots (`combinations(range(11), 3)` sampled to 220 distinct balanced cards).
- Shuffle response delays with a per-card seeded `random.Random` so card generation is reproducible.
- Verify with PyCharm: every slot is GO in 165 of 220 cards (75% GO / 25% HOLD), every card has exactly 9 presses and 3 holds, and the sum of delays is constant (`28,620`).

Re-running pytest in PyCharm gave `3 passed` (`docs/pycharm/pytest-after.txt`).

## 3. PyCharm inspection and formatter close the loop

Rather than trusting a code-review glance, we ran PyCharm's offline **Inspection** engine with the Default profile across the Python test/build scripts and `cards.js` (`docs/pycharm/inspect-log.txt`) and **PyCharm Formatter** on `build.py` (`docs/pycharm/format-log.txt`), then opened the project in the PyCharm GUI so the committed `.idea/` module, SDK and inspection-profile configuration reflect a real IDE project. Codex also drove Python Playwright against the running game to test full real-time matches, deliberate false presses, automatic 12-second lobby reset, a second-screen standings board and a 360px touch screen.

## Why this division of labor matters

AI handled creative iteration and boilerplate; PyCharm provided repeatable project state, an inspectable test runner with structured diffs, a code inspection profile and formatting. For an event game where fairness and fast unattended turnover are the product, having IDE-level automated checks on game-design invariants (not just syntax) was the difference between a demo and a reliable booth build.
