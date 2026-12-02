# Rook Dispatch — 30-day onboarding plan

New PM, Rook Dispatch. Built from the rook-wiki (About Rook, Glossary, Team directory, Releases, Q3 roadmap, product briefs), Priya's handoff (`00-rook/company/notes/handoff-from-priya.docx`), and the routing code in `00-rook/code/dispatch-routing`.

The one thing that should shape the first month: **the team has held the 4.2 regroup for me.** Get to a grounded view of 4.2 quickly, without being rushed into anyone's conclusion, including Priya's.

---

## Where to focus, in priority order

1. **Find out what's behind the 4.2 drop.** Callout tickets are running about 3× normal. Two thirds say "my phone never goes off" and one third say "gone before I could answer." Nobody has brought real numbers yet. This is the most urgent problem and where people will judge me first.
2. **Reset the roadmap with Helen.** It hasn't been reviewed since 30 June, every item still lists Priya as owner, and Availability Confidence was committed for 4.2 but never shipped.
3. **Learn how routing actually works, and write it down.** No written description exists, and Priya asked for one. The code is small (about 250 lines), so the write-up can start from it.
4. **Build my own picture of what customers say.** Use Sofia's September interviews (the Customer interviews database in the wiki) and Nadia's tickets, rather than secondhand summaries.

---

## What the routing code already tells us about 4.2

These are worked out from the code and have not been checked against data.

- **What 4.2 changed** ([config.py](00-rook/code/dispatch-routing/config.py)):
  - Proximity weight went from 0.45 to 0.60.
  - Recent-acceptance weight went from 0.40 to 0.25.
  - Ping wait went from 90s to 60s.
- **A missed ping is penalized the same as a turned-down one,** −0.12 each ([history.py](00-rook/code/dispatch-routing/history.py)). The Glossary says the two are recorded separately, but in scoring they're identical.
- **Penalties never fade.** A 2019 TODO about letting scores drift back to neutral was never acted on. The only way back up is to take pings, at +0.08 each, so losing points is faster than earning them back.
- **Pinging stops at the first yes** ([offer.py](00-rook/code/dispatch-routing/offer.py)). Responders low in the ranking may never be pinged at all.
- **Marcus's 14 August question has an answer:** the config has no separate treatment for responders who've been turning jobs down. Whether that was intended is still a question for Wen.

**Two hypotheses to test:**
- **The "gone before I could answer" tickets:** the shorter ping wait means more misses, and each miss counts as a refusal permanently.
- **The "my phone never goes off" tickets:** the reweighting moved far-away responders with good records down the ranking, so they're now pinged less. This may also lower the acceptance rate, because first pings now go more often to nearby responders who historically take fewer of them.

---

## Who to meet

| # | Person | Role | Why | What to ask or get |
|---|---|---|---|---|
| 1 | **Helen Achebe** | Director of Product, my director | Owns the roadmap and commitments | Her view of 4.2 and how much room I have. Which items squeezed out of 4.2 (e.g. Availability Confidence) are still Q3 commitments. Confirm I now own the roadmap items Priya held. |
| 2 | **Marcus Oyelaran** | Engineering Manager | Priya's first port of call; he called the regroup | His view of 4.2. Close the loop on his routing question. Is a hotfix possible, or does a config change wait for 4.3? |
| 3 | **Ravi Menon** | Data Analyst | Owns the official acceptance numbers; nobody has asked him yet | Weekly taken / turned-down / missed counts before and after 12 Aug. Pings per callout and time-to-accept. How many responders have an acceptance score at or near zero. The same weeks from previous Augusts, to test the seasonal claim. |
| 4 | **Wen Li** | Staff Engineer | Built the routing; there's no document for it | Walk through the ranking. Was treating a missed ping like a refusal deliberate? What about the TODO on penalties never fading? Was the reweighting meant to apply to everyone? Her answers become the routing write-up. |
| 5 | **Nadia Hoffmann** | Support Lead | Hears about problems first; bringing the ticket breakdown | The latest ticket split. Are the "never goes off" complainers mostly far-away responders with good records, or responders with many misses? An intro to the handler who emailed her. Set up a standing 15 minutes. |
| 6 | **Sofia Marino** | Product Designer | Owns the console and phone app; ran the September interviews | The interview findings. Where the Handler Phone App exploration stands, since the brief and roadmap disagree on who owns it. |
| Later | **One or two handlers** | Customers | The people who actually use the product | What's changed for them since August. |
| Later | **Rook Supply PM or team** | Peer team | Supply reads the Responder Availability Record that Dispatch writes | Any effect on maintenance scheduling since 4.2. (The code suggests none.) |

**The meetings most likely to get skipped are Ravi and Wen.** Neither was pulled into the 4.2 thread, and they hold the two facts that matter most: the data, and how routing actually ranks responders.

---

## Week by week

### Week 1: listen and gather
- [ ] Meet Helen, Marcus, Nadia and Ravi.
- [ ] Send Ravi the data request (see the table above).
- [ ] Read Sofia's September customer interviews.
- [ ] Read Security Policy 4.1 before touching anything involving responder records.
- [ ] Don't commit to a cause for 4.2 yet.

### Week 2: diagnose
- [ ] Walk through routing with Wen, using the code findings above.
- [ ] Review Ravi's split. If missed pings jumped, look at the ping wait and the miss penalty first. If they didn't, look at the reweighting.
- [ ] Check Nadia's tickets: who is actually complaining?
- [ ] Run the 4.2 regroup with Marcus, Nadia, Wen and Ravi, with the data on the table.

### Week 3: decide and reset
- [ ] Bring Helen a 4.2 recommendation. Options that keep the proximity change responders asked for:
  - A longer ping wait.
  - Don't penalize missed pings, or penalize them less than refusals.
  - Let penalties fade over time.
  - Hold steady, if the data shows the drop really is seasonal.
- [ ] Agree the Q3/Q4 roadmap with Helen: Availability Confidence, the owner fields, and the scope of Requisition Approval Chains, which has grown.

### Week 4: document and communicate
- [ ] Publish "How Dispatch decides who gets pinged" in the wiki.
- [ ] Fix the stale wiki pages:
  - Roadmap owners and status.
  - The Bulk Callout brief, which describes work shipped in 4.1 as unbuilt.
  - The Audit Log brief, which describes work shipped in 4.0 as unbuilt.
  - The Glossary entry on missed pings, which doesn't match how they're scored.
- [ ] Send handlers a short update, through Nadia, on what's being done about 4.2.

---

## Traps to avoid
- **Don't accept the seasonal explanation without data, and don't rule out a revert up front.** Both are Priya's views, not findings.
- **Don't let the filter persistence tickets eat the first month.** Priya calls them cosmetic noise.
- **Don't design anything that infers who a responder is.** About Rook says two people have been fired for it.
- **Do use being new.** Ask "why is it like this?" early. Priya's advice was that this advantage wears off within a month.

## Open questions to close
- Was treating a missed ping like a refusal deliberate, and is it intended for penalties never to fade? (Wen)
- Was the 4.2 reweighting meant to apply to responders who've been turning jobs down? (Wen and Marcus)
- Is the drop seasonal? (Ravi: prior Augusts)
- Which items squeezed out of 4.2 are still Q3 commitments? (Helen)
- Who owns the Handler Phone App exploration? (Helen and Sofia)
