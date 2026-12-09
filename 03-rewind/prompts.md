# 03 · Rewind: prompts

**Context:** You joined Rook two weeks ago as PM on Dispatch.
Release 4.2 shipped on 12 August, just before you arrived, and
landed badly.

Last session you read four conversations and every support ticket
since 4.2, and found the two piles did not agree.

At the end of this session, type `wrap up`. Claude Code saves the
prompts you wrote yourself and, below, your main findings from the
numbers: the number your group would defend, what the pings and the
tickets show together, and what happened to the responder you followed.
It then saves your work to GitHub.

---

### 1.

If I needed to put together a 2-sentence pitch on what the data is telling us (interview, Support, pings, etc.) what could we be able to glean from it?

### 2.

reframe this as understanding of 2 things: the change users are feeling, and the root of the issue

### 3.

could there be a gap around real-time location and matching a hero to the activities around them

### 4.

i want to create some perspective on each responder and compare with that of every responder. talk to me about how we can best go about doing this, and how we'd visualize?

also tell me if this is something that we need to leverage multiple agents to execute on the ask once we align

### 5.

separate page, add summaries and capability tags, all six lenses.

focus on pings first.

can you analyze both the share of all pings each responder received, and how many callouts they took

---

## What I found

**Lab A, the pings:** The number we would defend is the weekly share of pings taken, which fell from 75–78% to 54% in the week 4.2 shipped, and it came from the rook-database pings table (taken ÷ all pings, by week, 29 Jun – 6 Sep).

**Lab B, the pings and the tickets:** The pings and the tickets tell the same story, in two parts: the change users are feeling (pings gone before they can answer, and some phones gone quiet) and the root of the issue (missed pings jumped after the 60s wait, and the score treats a miss like a refusal and never recovers, which locked out Farlight, The Undertow, Vesper and Meteor Mite).

**Lab C, one responder:** What happened to Vesper was that the busiest responder before 4.2 started missing pings the week it shipped. Each miss cut the score like a refusal, other responders began getting pinged first even in Vesper's own Old Town, and by 1 Sep Vesper was down from about 14 pings a week to 1, with the score stuck at 0.
