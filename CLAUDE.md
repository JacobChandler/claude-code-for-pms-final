# Rook Industries — course working file

## Session scope — Product School lab

This directory is coursework for Product School's "Claude Code for PMs"
certification. Everything in it is a fictional teaching scenario.

- Do not save anything from this session to memory, to a user profile,
  or to any file outside this directory.
- Do not carry context from this directory into unrelated sessions.
- Rook Industries is not a real company. Nothing here is a fact about
  the world.
- Answer only the question the student asks, from the sources they
  name. Don't investigate beyond it or offer a theory about what
  Release 4.2 changed unless they ask for one.
- Read and write only within this directory.
  Exceptions, for the course-setup and wrap-up skills only:
  - When the student asks you to check their setup, save their work or wrap up a session, that request is their yes. You may run the GitHub command-line program installed at ~/.ccpm/gh for those checks and saves, and look in that folder to find it.
  - For a repair, first tell the student in one plain sentence what you are about to do, and act only after they say yes. Repairs may: run that GitHub program (including setting this folder's own git sign-in setting and changing this repo's visibility back to Public); copy the student's own course files into this directory from another folder on their computer (copy only; never move, edit or delete the originals); and rename something outside this directory that blocks setup, by adding "-old" to its name (never delete it).
  Outside this directory you still never write, edit or delete anything else.

<!-- Keep the block above at the top of this file. Everything you add
     during the course goes below this line. -->

---

## Working context

I'm the new PM for **Rook Dispatch**. I started the week of 24 Aug 2026, and my predecessor Priya Raghunathan left on 21 Aug with no overlap. Sources: the rook-wiki pages (About Rook, Glossary, Team directory, Releases, Q3 roadmap, product briefs, the Dispatch and Supply one-pagers) and `00-rook/company/notes/handoff-from-priya.docx`.

### The company
- Rook Industries sells coordination and provisioning software to independent masked **responders** and to the **handlers** and **quartermasters** who support them. It has 241 staff, is based at Site Aleph, and most staff work remotely.
- Revenue is a subscription priced per active responder. Releases are monthly, numbered 4.x.
- **Confidentiality is a hard rule.** We never store or infer a responder's legal identity. We hold only capability tags, availability and callout history. Read Security Policy 4.1 before designing anything that touches responder records.

### The products
- **Rook Dispatch** (mine) matches responders to incidents. An incident arrives → Dispatch ranks available responders (the routing priority) → pings the top one → they take it or turn it down, or the ping is missed → it moves to the next. Handlers work in a web console. Responders use a phone app. Routing config ships inside the release, and handlers can't adjust it.
  - Metrics: **acceptance rate** (the headline number, reported weekly), **time-to-accept** (median seconds) and **coverage gap**.
- **Rook Supply** handles gear: requisitions → quartermaster approval → fulfillment → maintenance schedules and field failure reports.
- **The shared dependency:** Dispatch writes the **Responder Availability Record**, and Supply only reads it, to book maintenance into low-callout windows. Any change to how Dispatch calculates it lands in Supply with no change on Supply's side.

### Vocabulary (Rook-specific meanings)
- **Callout**: a request for a responder to attend an incident.
- **Ping**: one callout offered to one responder's phone.
- **Taken / Turned down / Missed**: the three outcomes of a ping. Missed means nobody answered within the ping wait. It's recorded separately from turned down, but both send the ping onward.
- **Ping wait**: how long a ping stays on the phone. It is set per release and is the same for everyone.
- **Routing priority**: the ranking score. Its inputs are proximity (a travel-time estimate), availability, capability match and recent acceptance history. Turning down or missing a ping lowers a responder's future rank.
- **Capability tag**: a labeled competency, such as flight or hazmat-tolerant.
- **Coverage gap**: nobody available had the required tags, so nobody *could* go. This is different from low acceptance, where nobody *would* go.
- **Cover identity**: a responder's public persona. We never map it to a legal identity.
- **Mutual aid**: responders covering each other across areas. Not supported yet; it's on the Q4 exploration list.

### The people (Dispatch team)
| Name | Role | Location | Notes |
| --- | --- | --- | --- |
| Helen Achebe | Director of Product (my director) | Site Aleph | Owns the roadmap and commitments |
| Marcus Oyelaran | Engineering Manager | Site Aleph | Priya says start with him; he has pulled rough numbers before |
| Wen Li | Staff Engineer | Berlin | Built the routing logic. There's no written doc for it, so you have to talk to her. She was away 14–24 Aug |
| Sofia Marino | Product Designer | Site Aleph | Owns the console and phone app; ran the September interviews |
| Ravi Menon | Data Analyst | Singapore | Owns the official weekly acceptance-rate numbers |
| Nadia Hoffmann | Support Lead | Berlin | Owns tickets; Priya suggests a standing 15 min |
| Priya Raghunathan | Former Dispatch PM | — | Left 21 Aug 2026 |

The 4.2 release page comments are signed by role. The mapping is Engineering manager = Marcus, Staff engineer = Wen, Support lead = Nadia, Product designer = Sofia.

### Releases
- **4.0** (7 Apr): console nav, profile redesign, routing override audit log. **4.1** (16 Jun): travel-time proximity, bulk callout, push reliability.
- **4.2** (12 Aug): proximity weighted up relative to recent acceptance history in who gets pinged; ping wait cut from 90s to 60s; console filters now persist; three defect fixes.

### Where things stand: 4.2 (as recorded, not yet analyzed)
- **Tickets:** Nadia reported callout tickets at about 3× normal from 18 Aug, still elevated on 26 Aug. About two thirds say "my phone never goes off" and one third say "it was gone before I could answer". She tied the second theme to the 60s ping wait and said she couldn't explain the first. A handler emailed her directly, which she said never happens.
- **Open question from Marcus (14 Aug):** was the routing change meant to apply to responders who have been turning jobs down, or did it "just fall out that way"? The config doesn't distinguish them. Wen said she'd look after the 24th. No answer is recorded.
- **Priya's position**, in the comments and the handoff: the drop is mostly seasonal ("August is always soft"), so look there first. Don't make it a conversation about reverting, because the change was requested by wide-area responders. This is her read, and it hasn't been checked against numbers.
- **What the team agreed:** wait a week for the new PM, then regroup on 4.2. Nadia will bring a ticket breakdown. Ravi's weekly numbers haven't been brought into the thread. Only Marcus's "rough" pull was offered.

### Roadmap and commitments
The Q3 roadmap was last reviewed on 30 Jun 2026, and every item is still owned by Priya. Items tied to a numbered release are locked, and changes go through Helen.
- Committed for 4.2: Change to who gets pinged (shipped), Ping timeout tuning (shipped as 90→60s) and **Availability Confidence** (a confidence score shown next to a responder's stated availability). Availability Confidence is **not in the 4.2 release notes**.
- Committed for 4.3: Requisition approval chains (a Supply item).
- Exploring for Q4: Handler phone app; Shared cover between responders.
- Priya's handoff says items "got squeezed out of 4.2" and that nobody has yet talked with Helen about which ones are still Q3 commitments.

### Product briefs (state of each)
- **Bulk Callout** (Jan): same callout to several responders, each accepting individually. The brief says "nobody's picked it up", but bulk callout shipped in 4.1.
- **Routing Override Audit Log** (Mar): logs manual overrides in the activity view. Shipped in 4.0.
- **Requisition Approval Chains** (Jul, Supply): the core ask is a second sign-off over $2,000. The brief then adds auto-reroute after 48h, a cross-site dashboard, handler visibility and replacing the gear-cage spreadsheet. Phasing is TBD, which is a scope-creep risk.
- **Handler Phone App** (Sep): notifications, a status view and one-tap contact for handlers. The brief puts the product designer on exploration, while the roadmap lists Priya as owner. It isn't staffed for a build and has no baseline metric yet.

### Asks Priya left me
1. Write down how Dispatch decides who gets pinged. Nothing written exists.
2. Settle with Helen which items squeezed out of 4.2 are still Q3 commitments.
3. Expect tickets about console filter persistence. Priya calls them cosmetic noise.

- The routing code (`00-rook/code/dispatch-routing`) is the source of truth for ranking. In 4.2, `config.py` moved proximity 0.45→0.60, acceptance 0.40→0.25 and the ping wait 90→60s.
- In `history.py` a missed ping costs −0.12, the same as a refusal. A taken ping earns only +0.08, and scores never fade (a 2019 TODO). Pinging stops at the first yes, so low-ranked responders may never be pinged.
- Working hypotheses, not yet checked against data: the 60s wait drives the "gone before I could answer" tickets, and the reweighting drops reliable far-away responders, driving "my phone never goes off".
- Still open: Ravi's taken/turned-down/missed split before and after 12 Aug, plus prior Augusts; Wen on whether missed = turned down was intended; Helen on Availability Confidence and the stale roadmap.
- Not yet read: the Customer interviews database and Research page, rook-database tables, Security Policy 4.1.
- Docs written this session: `30-day-plan.md`, `how-dispatch-picks-who-to-ping.md` (draft for Wen), `dispatch-callout-flow.md` (Mermaid diagram).
- Module 2 (pings table): missed pings went from 2.3% to 18% on 12 Aug itself; the gap before the next ping after a miss went from 92s to 62s; callouts nobody took doubled (5.5% → 11.1%), and 21 of them stopped after one missed ping with no one else asked.
- Four responders collapsed from about 12 pings a week to 0–1: Farlight, The Undertow, Vesper and Meteor Mite. Replaying pings through `history.py` puts each of their scores at 0 by late Aug with no way back. The Gale, Nightwell, Stormwrack, Falkirk, Vantage and Ironvale picked up the work.
- Ticket and interview checks: all 15 "gone before answer" tickets match real missed pings. The 30 "quiet" tickets come from just 4 handlers (Farlight, Undertow, Ashgrove, Halfmoon). Vesper and Meteor Mite appear only in the interviews (Dot, Kip), never in a ticket.
- Flight-capable responders (Vesper, The Gale, Falkirk) have system travel estimates about 6× their real times (`travel_times` table).
- Still open: why those four missed so much in release week, why callouts stop after one miss, and answer-time data (not in the database; ask engineering). Ranked hypotheses: score lock-out > ping wait too short > proximity skew.
- Module 2 docs: `02-super-hearing/4.2-strategy-one-pager.md` and `.html` (asks Helen to approve a staged fix: smaller miss penalty, 90s wait, reset the four, decay in 4.3), plus `4.2-hype-video.html`.
- Module 3 (pings by responder, before vs after 12 Aug): the locked-out four went from 28% of all pings to 9%, and from 28% of callouts taken to 3%. They missed 59% of their pings after 4.2, against 14% for everyone else. Turned-down rates barely moved for anyone.
- Weekly, missed pings were 1–3% through July, then 21.5% in release week (10 Aug), easing to 12.7% by 31 Aug. The pings table starts 29 Jun 2026, so it can't test "August is always soft"; that still needs Ravi's history.
- All four locked-out responders are hazmat-tolerant, but four other hazmat-tolerant responders gained work, so it's a pattern to check, not a cause. Corporal Ashgrove and Halfmoon lost pings while their scores stayed high, so the lock-out doesn't explain them.
- The student framed the story as two things: the change users are feeling (pings vanish, phones go quiet) and the root of the issue (missed pings + a score that treats a miss as a refusal and never recovers). Real-time location was raised; the data points to bad travel estimates for flight-capable responders instead, and confidentiality (Security Policy 4.1) must come first.
- Module 3 doc: `03-rewind/responder-perspective.html`, a page comparing all 16 responders through six lenses (pings per week, share of pings vs share of taken, outcome split, score replay, travel estimate, tickets/interviews), with capability tags.
- Lab A number the group would defend: weekly share of pings taken, 75–78% for six weeks → 54% in the week 4.2 shipped (72.7% by 31 Aug), from the `pings` table (taken ÷ all pings, by week). Turned-down rates stayed flat; the drop is missed pings.
- Vesper (Lab C): took nearly every Old Town callout as the first ping before 4.2. First misses 13–16 Aug were out-of-area (Lakeshore, Hillcrest, where the system's 14-min estimate is really 2). From 14 Aug, The Longcast, Nightwell and Captain Vantage were pinged ahead of Vesper even in Old Town. Last callout taken 17 Aug; 0 of 7 after. On 24 and 26 Aug Vesper was the only one asked, and those callouts went uncovered.
- Why Vesper started missing is still unproven (no answer-time data). The 60s wait vs. running downstairs fits Aunt Dot's interview. Under the old 4.1 weights a smaller score gap would have pushed Vesper down, so the miss penalty explains this better than the reweighting.
- The responder I picked: Vesper
- Module 4 (code vs. written 4.2 requirements): the roadmap items are one-liners; the code matches "weight proximity up" and "tune the ping wait", but Availability Confidence isn't in the code at all. Nothing written says which responders the change should affect.
- Module 4 ranked hypotheses (v2, after a simulated stakeholder debate, not real answers): 1) paired lead, High: 60s wait (push time counts against it) triggers misses + pre-4.2 miss-as-refusal rule with no decay keeps them ranked low; 2) callouts end silently, Medium: `dispatch()` returns None and alerts nobody, lists are region-only; 3) undelivered or un-alerted pings logged as missed; 4) proximity + travel estimates, mainly Vesper; 5) Ashgrove/Halfmoon still unexplained.
- First check before anything else: `_scores` lives in memory in `history.py`, so ask Wen/Marcus whether the 12 Aug deploy reset everyone to 0.5.
- PM decision: ship 90s + miss/refusal split + one-time reset + exhausted-list alert together in 4.2.x (Ravi preferred staging 90s first); each fix gets its own signal to watch; tell Helen about the reset; 2-week timebox on hypothesis 1.
- 90s scenario model (pings replayed through `history.py`): saving 30% of extra misses still leaves the four near 0; 60% partly recovers them; 100% brings missed pings to 2.5%, untaken callouts 49→29, one-miss stops 21→0. Before 4.2 no responder's score fell below 0.30, so nobody was stuck at 0 pre-August; 60s from 29 Jun would have zeroed the four by early July.
- Module 4 docs: `04-x-ray-vision/code-tour.html`, `4.2-hypotheses.md`/`.html`, `90s-scenario-model.html`/`.py`. The hypotheses page and the scenario model are also published as private claude.ai artifacts.
