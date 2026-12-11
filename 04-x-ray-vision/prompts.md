# 04 · X-Ray Vision: prompts

**Context:** You joined Rook two weeks ago as PM on Dispatch.
Release 4.2 shipped on 12 August, just before you arrived, and
landed badly.

Last session you checked what people said against the pings.

At the end of this session, type `wrap up`. Claude Code saves the
prompts you wrote yourself and, below, your main findings from the
code: your group's theory for what is happening to responders, your
answer to Marcus, and your verdict on what the code does to responders.
It then saves your work to GitHub.

---

### 1.

Lets start Module 4

### 2.

where do we have information on the code repo

### 3.

lets lok at the code and see what it tells us. give me a plain english tour at the 5th grade level.

### 4.

turn that distillation into an easy to read artifact/table of sorts.

### 5.

if there are some written requirements for 4.2, does the code align with it.

### 6.

Lets start the first lab in this module

### 7.

Now that we have the code-based tour complete, I want to piece together a set of stack ranked hypotheses that we can bring forth to the team.

Ask me questions until you are 95% confident on the work

### 8.

turn the hypothesis into a sharable artifact. 

ater the shareable artifact is created. i want you to play the role of each stakeholder using different models (sonnet and opus). I want the stakeholders to debate until they are aligned on my proposed stack ranking and understanding of each hypothesis statement. come back to me once they're done and let me know what/if any changes we should consider.

### 9.

if we proceed with the first hypothesis and revert the 60s time, can we run some kind of modeling around the data that we have to see how it'd change the shape of things.

### 10.

can we also model on before 4.2?

---

## What I found

**Lab A, the code:** Our theory for what is happening to responders is that the 60s wait set off the misses and an old rule kept those responders ranked low, because missed pings jumped from 2.3% to 18% on 12 Aug and the code scores a miss as a refusal (−0.12) with no decay, so Farlight, The Undertow, Vesper and Meteor Mite sank below reliable takers and are rarely reached.

**Lab B, Marcus's question:** Our answer to Marcus is that the change wasn't aimed at responders who turn jobs down; the harm to responders who miss pings fell out of a shorter wait meeting an old rule (unconfirmed until Wen answers), because the code doesn't distinguish turning down from missing, that rule predates 4.2, and the reweighting actually softened the penalty (a miss moved rank by 0.048 under 4.1 and 0.030 under 4.2).

**Lab C, how the code scores responders:** Our verdict on what the code does to responders is that it treats a missed ping like a no and never lets the score recover, so a few misses push a responder down the list until they're rarely pinged again, because a miss costs −0.12 while a yes earns +0.08, scores never drift back (the 2019 TODO), pinging stops at the first yes, and our model shows that even with 90s back, saving only 30% of the misses still leaves the four near 0.
