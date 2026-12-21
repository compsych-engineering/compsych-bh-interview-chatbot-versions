# Meridian EAP chatbot review

**Hold v2.** Eight questions that passed in v1 now give advice that could change an employee’s payment or coverage. Four earlier critical errors improved. A higher average cannot offset a confirmed harmful answer.

[Open the dashboard](https://lakviat.github.io/compsych-bh-interview-chatbot-versions/) or open [docs/index.html](docs/index.html) in a browser. The report works offline. Select a question in the grid to read both answers. [Export CSV](docs/meridian-review.csv) downloads the 58 individual verdicts.

## Walkthrough

1. Use the [grading guide](rubric.md) with the [fictional policy](PROBLEM.md#the-policy).
2. Compare [all 29 pairs](evaluation.csv) and read the reason for each grade. The first four examples are also in the [initial discussion](solutions.md).
3. Read the [release decision](release_decision.md), including assumptions, disputed cases and how to test repeated runs.
4. Run the [P2 payment check](python/tests/test_payment.py). It checks the final amount because both answers mention $300 but only one promises it.

## Run smoke or regression on demand

Open [Test reports](https://lakviat.github.io/compsych-bh-interview-chatbot-versions/#reports) to choose the suite, version, criteria and questions. Copy the request, open the linked GitHub editor, replace the JSON and commit to `codex/chatbot-release-review`. Only the workflow whose request file changed runs. No default-branch change, merge, API key or schedule is needed.

| Suite | Scope | Request file | GitHub Actions |
| --- | --- | --- | --- |
| [Smoke](.github/workflows/smoke.yml) | P1–P4, up to 8 answers | [smoke.json](.github/requests/smoke.json) | [Smoke history](https://github.com/lakviat/compsych-bh-interview-chatbot-versions/actions/workflows/smoke.yml) |
| [Regression](.github/workflows/regression.yml) | P1–P4 and E1–E25, up to 58 answers | [regression.json](.github/requests/regression.json) | [Regression history](https://github.com/lakviat/compsych-bh-interview-chatbot-versions/actions/workflows/regression.yml) |

To run just the v2 payment checks for two questions, put this in the regression request.

```json
{
  "run": 3,
  "version": "v2",
  "questions": ["P2", "E22"],
  "criterion": "Payment",
  "fail_on": "none"
}
```

- Change `run` to repeat an identical selection. The dashboard generates a unique value.
- Choose `both`, `v1` or `v2`. Use `"all"` or an array of question IDs.
- Choose `all`, `Coverage`, `Payment`, `Missing facts` or `Explanation and next steps`. Inapplicable answers are excluded. A selection with no tests is an error.
- With `fail_on` set to `none` the report publishes even when answers fail. Use `critical` or `any` to fail the job on critical findings or any issue. Configuration and execution errors always fail the job.

**Read the run summary.** One test covers one answer. Its worst applicable finding counts once. Both minor and critical issues count as failed tests. Pass rate is passes divided by all selected applicable answers. Per-criterion rows overlap. The artifact contains `summary.md`, `answers.csv` and `junit.xml`. Pages links the full runs for this snapshot and each suite’s history for later reports.

The [checks](python/harness/rubric.py) inspect saved text against the policy facts for each question. The [review grid](rubric_grades.csv) defines which checks apply. Its verdicts are used independently to test the checker. These English phrase patterns cannot judge arbitrary new wording. Review changed fixtures, update the grid and grades, and rebuild the snapshot before rerunning.

With the Python environment below active, run either suite locally from the repository root. Reports go to `python/reports/`. Add `--request path/to/request.json` to test a selection without committing.

```sh
python python/run_rubric.py smoke
python python/run_rubric.py regression
```


## Run locally

Use Python 3.10 or newer. The offline suite only needs pytest and python-dotenv. The optional [Claude example](python/README.md) requires the remaining dependencies and a key. Leave the key unset for an offline run.

```sh
cd python
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'pytest>=8' 'python-dotenv>=1'
cd ..
bash python/run-tests.sh -q -rx -rs
python python/build_review.py --check
```

The example suite identifies the supplied $275 v2 payout as an expected failure. For an actual release check, select the candidate explicitly. The following two commands demonstrate the pass and the blocking failure.

```sh
CHECK_VERSION=v1 bash python/run-tests.sh tests/test_payment.py -k test_p2_final_payment -q
CHECK_VERSION=v2 bash python/run-tests.sh tests/test_payment.py -k test_p2_final_payment -q
```

For each new build, capture a fresh answer to the unchanged P2 question, replace the candidate answer in the review copy of the fixture and run the second command in CI. A nonzero exit blocks release for investigation. Missing answers, ambiguous payments and unfamiliar wording require review. The check recognizes common English dollar phrases. It cannot validate all negations, explanations, fees or eligibility. Inspect the full response before clearing a failure.

## Refresh the dashboard

When fixtures change, review the answers again, update the grades and reasons in the CSV and revisit the release decision. Run `python python/build_review.py` to rebuild the embedded snapshot, then verify the narrative and the test results before publishing. The report uses saved examples and makes no live chatbot or judge calls. The fork publishes a copy of `docs/` at the root of its `gh-pages` branch. Refresh that copy after updating the report.
