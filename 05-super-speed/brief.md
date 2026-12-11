# Release 4.2: what happened to Vesper, and what we should build

**To:** Helen Achebe, Director of Product
**From:** Dispatch PM
**Status:** draft for discussion. Built from the routing code and our analysis of `pings`, `travel_times`, tickets and interviews. Engineering hasn't confirmed any of it yet.

---

## The ask, and our answer

Engineering can change a number this afternoon. We don't think that fixes the problem. A number change on its own leaves the responders who were hurt stuck where they are, and it leaves Wen's 2019 question about the scoring code unanswered.

**Our recommendation:** fix the scoring rule, not only the wait. Ship four changes together in 4.2.x: restore the 90s wait, stop counting a missed ping as a refusal, reset the four affected responders once, and alert the handler when a callout runs out of people to ask.

---

## What it looked like for Vesper

Before 4.2, Vesper took nearly every Old Town callout, usually as the first person pinged.

- **13–16 Aug:** Vesper misses a few pings, mostly out of area (Lakeshore, Hillcrest). The system estimates 14 minutes to get there; it's really about 2, because Vesper flies.
- **From 14 Aug:** The Longcast, Nightwell and Captain Vantage are pinged ahead of Vesper, even in Old Town.
- **17 Aug:** Vesper takes a callout for the last time. Of 7 pings after that, Vesper takes none.
- **24 and 26 Aug:** Vesper is the only responder asked. Vesper misses, nobody else is asked, and both callouts go uncovered. No one is told.

Nothing on Vesper's phone explained any of this, and the handler saw nothing either. Vesper never filed a ticket. We only know about it from the interviews (Aunt Dot describes not reaching the phone in time).

Vesper isn't alone. Farlight, The Undertow and Meteor Mite followed the same path: from about 12 pings a week to 0–1.

---

## What the data says

- **The drop is missed pings, not refusals.** Missed pings went from 2.3% to 18% on 12 Aug, the day 4.2 shipped. Turned-down rates stayed flat.
- **The share of pings taken fell from 75–78% to 54% in release week** (72.7% by 31 Aug).
- **The harm landed on four people.** They went from 28% of all pings to 9%, and from 28% of callouts taken to 3%. After 4.2 they missed 59% of their pings, against 14% for everyone else.
- **Callouts started dying.** Callouts nobody took doubled (5.5% → 11.1%). 21 stopped after a single missed ping, with nobody else asked.

---

## Three hypotheses

### 1. The 60s wait set off the misses, and an old scoring rule keeps those responders ranked low. **Confidence: High** ← we recommend acting on this
- **Trigger:** 4.2 cut the wait from 90s to 60s. Push delivery time counts against it (`offer.py` starts the clock after the push is sent).
- **Amplifier:** in `history.py`, a miss costs the same as a refusal (−0.12), a yes earns only +0.08, and scores never recover. That's the rule behind Wen's 2019 TODO. It predates 4.2; the shorter wait fed it.
- **Evidence:** misses jumped on release day. All 15 "gone before I could answer" tickets match real missed pings. Replaying pings through the scoring code puts all four at 0 by late August, with no way back.
- **Gap:** the wait is the same for everyone, so it doesn't explain why the misses landed on these four. There's no answer-time data in the database.

### 2. Callouts end silently when the list runs out. **Confidence: Medium** (21 callouts)
- `dispatch()` only asks responders in the callout's own region. When the list runs out it returns nothing and alerts nobody.
- On 24 and 26 Aug, Vesper was the only person on the list.
- **Gap:** small numbers. We don't yet know whether anything outside the routing code closes or flags these callouts.

### 3. Pings that never reach the phone are logged as missed. **Confidence: Medium-low to Medium**
- The code can't tell "the phone never buzzed" from "nobody answered". Both are logged as missed.
- 4.2 shipped a push-notification fix on the same day misses jumped. It's the only hypothesis that could explain why the misses concentrated on four people, and it matches the "my phone never goes off" tickets.
- **Gap:** the only evidence so far is timing. The push code isn't in the routing repo.

---

## Why we recommend #1, with a bundled fix

#1 is the only hypothesis backed by both the code and the data, and it's the one Wen flagged years ago. The 90s wait on its own won't help Vesper. Vesper's score is already at 0, and nothing in the code brings it back up. Our scenario model (pings replayed through `history.py`) shows:

- If 90s prevented 30% of the extra misses, the four would still sit near 0.
- If it prevented all of them, missed pings drop to 2.5%, untaken callouts fall from 49 to 29, and the one-miss stops fall from 21 to 0.
- Before 4.2, no responder's score ever fell below 0.30. Under a 60s wait from 29 Jun, the four would have hit 0 by early July.

**What ships in 4.2.x:**

| Change | What Vesper (or the handler) would notice | Signal we watch |
|---|---|---|
| Restore the 90s wait | Time to get downstairs and answer | Missed-ping share; answer times |
| Score a miss separately from a refusal | A missed ping no longer counts as "I won't go" | Rank and pings per week for the four |
| One-time reset for the four | Back in rotation for Old Town | Same as above |
| Alert when a callout's list runs out | The handler knows when nobody's coming | Count of callouts that end with no one left |

Scores that recover over time (decay) follow in 4.3.

**Trade-off:** shipping together means we can't fully separate which change moved acceptance rate overall. Watching one signal per change limits that. Ravi preferred shipping 90s alone first, and we considered that. Staging would leave Vesper and the other three ranked low for another week.

---

## Decisions we need from you

1. **Approve the bundled 4.2.x patch.** 4.2 is a locked release, so changes go through you.
2. **Approve the one-time score reset.** It's a manual change to responder scores. We'll log it.
3. **A two-week timebox** to confirm or rule out #1, before we commit to 4.3 work.

**First check before any code changes:** scores live in memory. Wen and Marcus need to confirm whether the 12 Aug deploy reset everyone to 0.5 (about a day).

---

## What this leaves out

- **Hypothesis 3 (push delivery).** Not fixed here. It needs Marcus's push logs first.
- **Travel estimates for flight-capable responders.** They're about 6× too long and part of Vesper's story. Fixing them touches the Responder Availability Record, which Supply reads, so it's not a patch item. No live location: Security Policy 4.1 comes first.
- **Corporal Ashgrove and Halfmoon.** They lost pings while their scores stayed high, so this fix doesn't explain them.
- **Priya's seasonal theory.** We can't test it yet. Our data starts 29 Jun 2026, so we need Ravi's August 2024 and 2025 numbers.
- **Visibility.** Responders still won't be told they missed a ping. That's a design question for Sofia, not a patch.

---

**Supporting work:** [`04-x-ray-vision/code-tour.html`](../04-x-ray-vision/code-tour.html) · [`04-x-ray-vision/4.2-hypotheses.md`](../04-x-ray-vision/4.2-hypotheses.md) · [`04-x-ray-vision/90s-scenario-model.html`](../04-x-ray-vision/90s-scenario-model.html) · [`03-rewind/responder-perspective.html`](../03-rewind/responder-perspective.html)
