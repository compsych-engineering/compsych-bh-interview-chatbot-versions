# Meridian EAP chatbot review

**Hold v2.** Eight questions that passed in v1 now give advice that could change an employee’s payment or coverage. Four earlier critical errors improved. A higher average cannot offset a confirmed harmful answer.

[Open the dashboard](https://lakviat.github.io/compsych-bh-interview-chatbot-versions/) or open [docs/index.html](docs/index.html) in a browser. The report works offline. Select a question in the grid to read both answers. [Export CSV](docs/meridian-review.csv) downloads the 58 individual verdicts.

## Walkthrough

1. Use the [grading guide](rubric.md) with the [fictional policy](PROBLEM.md#the-policy).
2. Compare [all 29 pairs](evaluation.csv) and read the reason for each grade. The first four examples are also in the [initial discussion](solutions.md).
3. Read the [release decision](release_decision.md), including assumptions, disputed cases and how to test repeated runs.
4. Run the [P2 payment check](python/tests/test_payment.py). It checks the final amount because both answers mention $300 but only one promises it.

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
