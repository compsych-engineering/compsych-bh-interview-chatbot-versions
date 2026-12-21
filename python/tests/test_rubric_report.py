"""Cross-check the independent policy assertions and exercise selection."""
import csv
from collections import Counter

import pytest

from build_review import ROOT, VERSIONS, snapshot
from harness.rubric import inspect_answer
from run_rubric import GRADES, select

FULL = dict(run=1, version="both", questions="all", criterion="all", fail_on="none")


def test_automated_grades_against_review():
    data = snapshot()
    with (ROOT / "rubric_grades.csv").open(encoding="utf-8") as source:
        grid = list(csv.DictReader(source))
    reviewed = {(r["id"], r["version"]): r for r in grid}
    assert len(grid) == len(reviewed) == len(data["cases"]) * 2
    for case in data["cases"]:
        for version in VERSIONS:
            key = case["id"], version
            findings = inspect_answer(case["id"], case[version]["text"])
            for criterion, *_ in data["rubric"]:
                expected = reviewed[key][criterion]
                if expected == "N/A":
                    assert criterion not in findings, key
                else:
                    assert findings.get(criterion, ("Pass", ""))[0] == expected, (key, criterion)
            worst = max((g for g, _ in findings.values()), key=GRADES.index, default="Pass")
            assert worst == case[version]["grade"], key


def test_select_both_suites_and_narrow_to_a_specific_answer():
    smoke, _ = select("smoke", FULL)
    regression, _ = select("regression", FULL)
    assert len(smoke) == 8
    assert Counter(r["version"] for r in regression) == {"v1": 29, "v2": 29}
    rows, _ = select("regression", dict(FULL, version="v2", questions=["P2", "P3"], criterion="Payment"))
    assert [r["id"] for r in rows] == ["P2-v2"]
    assert list(rows[0]["results"]) == ["Payment"]


@pytest.mark.parametrize("change", [
    {"questions": ["E8"]}, {"questions": []}, {"questions": ["P1", "P8"]},
    {"criterion": "Missing facts", "questions": ["P1"]}, {"version": "v3"},
    {"criterion": "tone"}, {"fail_on": "typo"},
])
def test_bad_request_cannot_silently_pass(change):
    with pytest.raises(ValueError):
        select("smoke", dict(FULL, **change))
