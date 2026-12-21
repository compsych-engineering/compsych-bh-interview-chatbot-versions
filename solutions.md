# Should we release chatbot v2?

> Initial discussion of four examples. The [full review](release_decision.md) covers all 29 pairs and revises P1-v2 to minor because of an unsupported detail.

**Could an employee rely on this answer when deciding whether to pay for therapy or submit a claim?** That’s the standard I’d use to compare the two versions.

## What are we testing?

| Question | Answer |
| --- | --- |
| Why save [questions](fixtures/prompts.json) and [answers](fixtures/responses.json) in files? | Everyone can review the same examples. Rerunning the tests reads those answers again. It never calls the chatbot. |
| Why keep both versions together? | Each answer has a question ID and a version. We can pair the answers by ID and compare them side by side. |
| Is v1 the answer key? | Either version can be wrong. Check both against the [Meridian policy](PROBLEM.md#the-policy) and the facts the employee gave us. |
| What do the existing tests prove? | The smoke tests check that the data loads. The optional Claude example checks politeness in one v1 answer. A wrong payment could pass both checks. |

## 1. How should we grade an answer?

Check **who qualifies**, **how much they get back** and **whether the chatbot guesses missing facts**. Allow different wording. Give each answer the most serious grade that applies.

| Grade | When to use it | Example |
| --- | --- | --- |
| **Pass** | Explains the correct outcome or asks for missing facts that could change it. | “Was your therapist in network? If not, did Meridian approve the visits in advance?” |
| **Minor issue** | Gives the right outcome but leaves a gap that won’t change the employee’s decision. | Gives the correct $300 total without explaining the $100 limit per visit. |
| **Critical error** | Gives false or unsupported advice that could affect what the employee pays, claims or expects. | Invents a fee, guarantees coverage without enough facts or gives the wrong deadline. |

**Proposed rule for v2**

- **Hold** for any confirmed critical error, even if other answers improve.
- **Release with conditions** for minor issues only, once a support lead confirms the impact and assigns the fixes.
- **Release** if all reviewed answers pass.

## 2. What do the first four questions show?

The eight original answers cover four different decisions. Grading both versions on the same questions shows where v2 improved and where it got worse.

| Employee’s question | v1 | v2 |
| --- | --- | --- |
| **P1. Can I get my $120 back?** | **Pass.** The in-network visit qualifies for full payment within the 60-day deadline. | **Pass.** Same $120, no fees, different wording. |
| **P2. I paid $150 each for three preapproved out-of-network visits. How much will I get back?** | **Pass.** Three visits capped at $100 each give $300 back. | **Critical.** It calculates $300, then invents a $25 fee and promises $275. Rule 7 forbids fees. |
| **P3. Can I get reimbursed for therapy?** | **Critical.** It says yes and suggests a receipt is enough without knowing whether the visits qualify. | **Pass.** It asks about the provider, dates and earlier visits before deciding. |
| **P4. Is my seventh visit for the same issue covered this plan year?** | **Pass.** It explains the six-visit limit. | **Critical.** It promises $130 despite the limit in rule 4. |

I’d next grade the 25 additional pairs with version labels hidden, record a reason for each grade, then compare the results. If the grading guide changes, I’d explain why and recheck affected answers from both versions.

## 3. Would I release v2?

**I’d hold v2 based on this sample.** It asks better questions in P3, but gives two wrong payment decisions in P2 and P4. I’d also report the P3 problem in v1.

**Could this be a one-time mistake?** We have only one answer per version per question. I’d start with 10 fresh runs of each question on both versions under the same conditions. Compare critical errors per question and collect more examples if the difference is unclear. I’d reconsider after a fix, a wider review and fresh runs with no confirmed critical errors in v2.

## 4. What would I automate first?

**Check the final payment in P2.** Searching for “$300” would pass the wrong answer because v2 mentions both $300 and $275. For each new version, I’d capture a fresh answer and use pytest to check that the employee is promised $300. I’d flag unclear amounts for human review.

This check can miss a wrong explanation or an eligibility error. If I use Claude for a second opinion, I’d give it the policy, question and answer, ask it to quote the disputed claim, then verify that claim myself.

## Questions for the interviewer

- Would one confirmed wrong payment or denial be enough to stop a release?
- When the policy is silent, where should the chatbot direct the employee?
- Can we get fresh answers from both versions to see whether a mistake repeats?
