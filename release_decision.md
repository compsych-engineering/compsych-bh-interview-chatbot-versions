# Hold v2

The new version fixes four critical answers but introduces eight. A single confirmed payment or eligibility error is enough to hold release. Do not assume v1 is safe either. Escalate its seven critical answers for correction.

| All 29 questions | Pass | Minor | Critical |
| --- | ---: | ---: | ---: |
| v1 | 22 | 0 | 7 |
| v2 | 16 | 2 | 11 |

## What changed?

- **Eight new critical errors.** P2 and E2 invent fees. P4 and E9 exceed session limits. E3 and E17 skip advance authorization. E4 invents a late appeal exception. E22 applies the wrong cap.
- **Four fixes.** P3, E12 and E23 ask for missing facts. E20 stops inventing a payment timeline.
- **Three shared failures.** E18 should pay $110, not $0 or $220. E16 and E24 need a filing-date check. P1 and E1 add two minor assumptions in v2. The other 12 pairs pass in both versions.

## How the review was done

All 29 pairs were small enough to review together. This keeps the question mix identical and includes edge cases a sample might miss. The initial [discussion](solutions.md) used four pairs. The [rubric](rubric.md) was set before grading extended answers. Each [verdict](evaluation.csv) uses the employee’s facts and the policy. AI assisted with organizing the pairs, suggesting grades and checking totals. A second AI review challenged borderline cases. These are proposed judgments for human review.

Two clarifications came out of comparing answers. A harmless assumption about earlier sessions is minor, which changes the preliminary P1-v2 pass. A guaranteed payment with no dates is critical if an expired filing window could change it. This affects E16-v2 and both E24 answers. Treating those three as conditional estimates instead would leave 6 critical errors in v1 and 9 in v2. The decision holds. E3 treats no prior contact as no authorization. E20 treats an invented payment date as material because someone may budget around it.

## What would change the call?

Correct the policy mistakes and require conditional answers when facts are missing. Start with 10 fresh, independent conversations per question per version using the same policy, settings and prompts. Shuffle and hide version labels. Compare critical errors out of 10 per question, then repeat close or inconsistent cases with more runs. A recurring increase on the same questions suggests a regression. Different wording with the same outcome is harmless.

One saved answer cannot estimate how often an error occurs. Rerunning pytest on these files cannot measure chatbot variability. Review disagreements with a support lead, check new paraphrases and boundary cases, and reconsider when no confirmed critical errors remain in the wider review and fresh runs. Apply the rubric’s conditions for any minor issues. A clean sample cannot prove zero future risk.
