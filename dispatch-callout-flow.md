# Rook Dispatch — callout flow diagram

**Applies to:** Release 4.2 (shipped 12 August 2026)
**Sources:** the Rook Dispatch one-pager and Glossary (rook-wiki), and the routing service in `00-rook/code/dispatch-routing`
**Companion doc:** [how-dispatch-picks-who-to-ping.md](how-dispatch-picks-who-to-ping.md) covers the scoring in full.

This shows what happens from the moment an incident arrives until a responder takes the callout or the list runs out.

---

## The flow

```mermaid
flowchart TD
    A["Incident arrives in the console<br/>(entered by a handler or pushed from intake)"] --> B["Collect everyone marked available<br/>in the callout's region<br/><i>availability.py</i>"]
    B --> C["Score and rank every candidate<br/>0.60 proximity + 0.25 recent acceptance<br/>+ 0.15 capability match<br/><i>routing.py</i>"]
    C --> D["Ping the next responder<br/>on the ranked list<br/><i>offer.py</i>"]
    D --> E{"Answer within<br/>60 seconds?"}
    E -->|Taken| F["Acceptance score +0.08"]
    F --> G["Responder marked engaged<br/>Incident assigned"]
    E -->|Turned down| H["Acceptance score −0.12"]
    E -->|"Missed (no answer in 60s)"| I["Ping withdrawn from phone<br/>Acceptance score −0.12"]
    H --> J{"Anyone left<br/>on the list?"}
    I --> J
    J -->|Yes| D
    J -->|No| K["Callout ends unassigned"]
```

---

## Step by step

| Step | What happens | Where in code |
|---|---|---|
| 1. Incident arrives | A handler enters it in the web console, or an intake system pushes it in. | Outside the routing service |
| 2. Collect candidates | Everyone marked available in the callout's region at that moment. Nobody is filtered out, even someone with no matching capability tags. | `availability.available_for()` |
| 3. Rank | Each candidate is scored and the list is sorted highest first. See "The score" below. | `routing.rank_for_callout()`, `routing.score()` |
| 4. Ping | The callout goes to the next responder's phone. | `offer.offer_to()` |
| 5. Wait | Up to **60 seconds** (it was 90 before 4.2). | `config.OFFER_TIMEOUT_SECONDS` |
| 6a. Taken | Their acceptance score goes up 0.08, the callout is assigned, and pinging **stops**. | `history.record_accepted()` |
| 6b. Turned down | Their acceptance score goes down 0.12, and the next responder is pinged. | `history.record_declined()` |
| 6c. Missed | The ping is taken off their phone, their score goes down 0.12 (the same as turning it down), and the next responder is pinged. | `offer.withdraw_from_device()`, `history.record_declined()` |
| 7. List exhausted | If nobody takes it, the callout ends unassigned. | `offer.dispatch()` returns `None` |

## The score

```
score = 0.60 × proximity + 0.25 × recent acceptance + 0.15 × capability match
```

- **Proximity:** 1.0 if the responder is already there, falling to 0 at 45 minutes or more of road travel time.
- **Recent acceptance:** a running score between 0 and 1. It starts at 0.5, goes up 0.08 for each ping taken, and goes down 0.12 for each ping turned down or missed. It never fades over time.
- **Capability match:** the share of the callout's required tags the responder has.

In 4.1 the weights were 0.45 proximity, 0.40 recent acceptance and 0.15 capability match.

---

## Reading the diagram: things that aren't obvious

- **The loop back to "Ping the next responder" is one person at a time.** Each responder gets a full 60 seconds before the next is tried, so a callout that passes through several people takes several minutes.
- **Pinging stops at the first yes.** Responders lower in the ranking may never be pinged on most callouts.
- **"Turned down" and "Missed" are separate outcomes but cost the same.** The Glossary describes them as recorded separately. The outcome is tracked separately, but scoring treats them identically.
- **The score changes feed back into later callouts.** A responder who misses pings drops in the ranking for future callouts, and the penalty only recovers when they take pings.
- **Handlers can override.** A handler can manually pick a different responder from the recommended one (not shown in the diagram). Each override has been logged since 4.0.
- **Nothing on this diagram is a handler setting.** The ping wait, weights and points all ship with the release in `config.py`.

## Open questions

These affect how the diagram *should* behave, not how it does. They're for Wen Li and Marcus Oyelaran, and are covered in detail in [how-dispatch-picks-who-to-ping.md](how-dispatch-picks-who-to-ping.md).

1. Should a missed ping cost the same as a refusal?
2. Should acceptance penalties fade over time?
3. Is the 60-second ping wait long enough for a responder to reach their phone?
