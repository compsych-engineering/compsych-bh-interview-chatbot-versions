"""Invoked explicitly by run_rubric.py. Each selected answer is one pytest case."""
import pytest

from harness.rubric import inspect_answer


def test_answer(answer):
    findings = inspect_answer(answer["question"], answer["text"])
    results = answer["results"]
    reasons = []
    for criterion in results:
        grade, reason = findings.get(criterion, ("Pass", ""))
        results[criterion] = grade
        if reason and reason not in reasons:
            reasons.append(reason)
    answer["reason"] = " ".join(reasons)
    if reasons:
        pytest.fail(answer["reason"], pytrace=False)
