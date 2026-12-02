# How Rook Dispatch decides who gets pinged

**Status:** Draft for review by Wen Li (Staff Engineer, routing owner).
**Applies to:** Release 4.2 (shipped 12 August 2026).
**Source:** the routing service in `00-rook/code/dispatch-routing`. Nothing else in Dispatch decides the order of pings.

Until now no written description of this existed. This document says what the code does. Where the *intent* behind a rule isn't documented anywhere, it's listed under "Open questions" rather than guessed at.

---

## In one paragraph

When a callout comes in, Dispatch takes everyone marked available in that region, gives each of them a score out of 1.0, and sorts them highest first. Proximity counts for most of the score; how often the responder has taken pings lately and whether they have the required capability tags make up the rest. Dispatch pings the top responder and waits 60 seconds. If they take it, the callout is theirs. If they turn it down or don't answer in time, their acceptance score drops and the next person on the list gets the ping. This repeats until someone takes it or the list runs out.

---

## Step 1: Who is considered

*Code:* `availability.available_for(region, at)`

- Everyone marked **available** in the callout's region at that moment.
- The responder or their handler sets availability in the app. Routing reads it and never changes it.
- **Nobody is filtered out.** A responder with none of the required capability tags is still on the list, just lower down. Ranking decides the order, not whether someone is eligible.

## Step 2: The score

*Code:* `routing.score()` · *Values:* `config.py`

```
score = 0.60 × proximity  +  0.25 × recent acceptance  +  0.15 × capability match
```

Each part is between 0 and 1, so the total score is between 0 and 1.

| Part | Weight in 4.2 | Weight in 4.1 | How the part is scored |
|---|---|---|---|
| **Proximity** | 0.60 | 0.45 | `1 − (travel minutes ÷ 45)`. 1.0 if they're already there; 0 at 45 minutes or more. Uses road-network travel time (since 4.1), not straight-line distance. |
| **Recent acceptance** | 0.25 | 0.40 | The responder's running acceptance score (see Step 3). |
| **Capability match** | 0.15 | 0.15 | The share of the callout's required tags the responder has. 1.0 if the callout needs no tags. |

### Worked example (4.2 vs 4.1)

Two responders, both with every required tag:
- **A** is 10 minutes away with an average acceptance score (0.5).
- **B** is 25 minutes away with a strong acceptance score (0.9).

| | A | B | Pinged first |
|---|---|---|---|
| 4.1 | 0.70 | 0.71 | B |
| 4.2 | 0.74 | 0.64 | **A** |

This is the change responders who cover wide areas asked for: a nearby responder is no longer passed over for one with a better record who is much further away.

## Step 3: The recent-acceptance score

*Code:* `history.py`

| Event | Change to score |
|---|---|
| New responder | Starts at **0.5** |
| Takes a ping | **+0.08** |
| Turns a ping down | **−0.12** |
| Misses a ping (no answer within the ping wait) | **−0.12** (the same as turning it down) |

- The score is capped between **0 and 1**.
- **It never fades over time.** The only way back up is to take pings.
- **Losing points is faster than earning them back.** From 0.5, about five misses or refusals take a responder to 0. Climbing back from 0 to 0.5 takes seven taken pings.

## Step 4: Sending the pings

*Code:* `offer.dispatch()`, `offer.offer_to()`

1. Push the ping to the top-ranked responder's phone.
2. Wait up to **60 seconds** (`OFFER_TIMEOUT_SECONDS`; it was 90 before 4.2).
3. Then:
   - **Taken:** add 0.08 to their score and assign the callout. **Stop.**
   - **Turned down:** subtract 0.12 and go to the next responder.
   - **Missed:** take the ping off their phone, subtract 0.12, and go to the next responder.
4. If everyone on the list has been tried without a yes, the callout ends unassigned.

---

## Consequences worth knowing

- **Proximity dominates.** In 4.2 travel time is 60% of the score. The full range of acceptance score is worth about 19 minutes of travel time, down from about 40 in 4.1.
- **Capability counts for little.** At 15%, a nearby responder with only some of the required tags can outrank a more distant one who has them all.
- **A missed ping costs the same as a refusal.** A responder who couldn't reach their phone within 60 seconds is scored exactly as if they had said no.
- **Penalties are permanent until the responder takes more pings.** A responder at the bottom of the list is rarely pinged, so they rarely get the chance to recover.
- **Responders lower in the ranking may never be pinged.** Pinging stops at the first yes. "Everyone available is on the list" is true, but in practice only the top few are reached on most callouts.
- **Handlers can't tune any of this.** All values ship in the release (`config.py`); there are no runtime settings. Handlers can manually override the recommended responder, and since 4.0 each override is logged.
- **No effect on Rook Supply.** Routing only *reads* availability. The Responder Availability Record that Supply depends on is written separately, and 4.2 didn't change it.

---

## Where docs and code disagree

| Document says | Code does |
|---|---|
| Glossary: a missed ping is "recorded separately from turned down." | The ping outcome is tracked separately, but scoring treats the two identically. |
| README: "Everyone available is on the list." | True, but pinging stops at the first yes, so responders lower down may never be reached. |
| The release notes describe proximity weighted up "relative to recent acceptance history." | Proximity went from 0.45 to 0.60 **and** acceptance went from 0.40 to 0.25. Both changed. |

---

## Open questions (for Wen and Marcus)

1. **Missed = turned down.** Was scoring a missed ping the same as a refusal deliberate? It matters more now that the ping wait is 60 seconds.
2. **No fading.** A 2019 TODO in `history.py` asks whether scores should drift back toward 0.5 over time. Should we decide that now?
3. **Unequal points.** Why is the penalty (0.12) larger than the credit (0.08)?
4. **Repeat decliners.** Was the 4.2 reweighting meant to apply to responders who've been turning jobs down? The config treats everyone the same. This is Marcus's question from 14 August.
5. **Low capability weight.** Is 15% intended, given that a responder with no matching tags can still be ranked above one who has them all?

---

## Config reference (4.2)

| Setting | Value | Was |
|---|---|---|
| `OFFER_TIMEOUT_SECONDS` | 60 | 90 |
| `WEIGHT_PROXIMITY` | 0.60 | 0.45 |
| `WEIGHT_RECENT_ACCEPTANCE` | 0.25 | 0.40 |
| `WEIGHT_CAPABILITY_MATCH` | 0.15 | — |
| `ACCEPTANCE_CREDIT` | 0.08 | — |
| `DECLINE_PENALTY` | 0.12 | — |
| `SCORE_FLOOR` / `SCORE_CEILING` | 0.0 / 1.0 | — |
| `PROXIMITY_HORIZON_MINUTES` | 45 | — |
| Neutral starting score (`history.NEUTRAL_SCORE`) | 0.5 | — |

"—" means unchanged in 4.2.
