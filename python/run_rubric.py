"""Run a requested set of saved answers. Only rubric findings are non-blocking."""
import argparse
import csv
import json
import os
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

import pytest

from build_review import ROOT, VERSIONS, snapshot

HERE = Path(__file__).resolve().parent
REQUESTS = ROOT / ".github" / "requests"
GRADES = ("Pass", "Minor", "Critical")


def select(suite, request):
    data = snapshot()
    criteria = [row[0] for row in data["rubric"]]
    fields = {"run", "version", "questions", "criterion", "fail_on"}
    if set(request) != fields:
        raise ValueError(f"Required request fields are {sorted(fields)}")
    version = request["version"]
    criterion = request["criterion"]
    if version not in ("both", *VERSIONS) or criterion not in ("all", *criteria):
        raise ValueError("Use both, v1 or v2 and a criterion from rubric.md or all")
    if request["fail_on"] not in ("none", "critical", "any"):
        raise ValueError("fail_on must be none, critical or any")
    scope = [c for c in data["cases"] if suite == "regression" or c["id"].startswith("P")]
    ids = {c["id"] for c in scope}
    requested = request["questions"]
    if requested != "all":
        if not isinstance(requested, list) or not requested or not all(isinstance(q, str) for q in requested):
            raise ValueError("questions must be all or a nonempty list of IDs")
        wanted = {q.strip().upper() for q in requested}
        if not wanted <= ids:
            raise ValueError(f"Outside the {suite} suite: {sorted(wanted - ids)}")
        ids = wanted

    # The review determines applicability only. Tests use the actual answer text.
    with (ROOT / "docs" / "meridian-review.csv").open(encoding="utf-8-sig") as f:
        reviewed = {(r["ID"], r["Version"]): (r["Question"], r["Response"]) for r in csv.DictReader(f)}

    selected = []
    for case in scope:
        pid = case["id"]
        if pid not in ids:
            continue
        for v in VERSIONS:
            if version not in (v, "both"):
                continue
            active = [k for k in data["applicable"][f"{pid}-{v}"] if criterion in (k, "all")]
            if not active:
                continue
            text = case[v]["text"]
            if reviewed.get((pid, v)) != (case["question"], text):
                raise ValueError(f"{pid}-{v} changed. Review the new wording and refresh the snapshot.")
            selected.append(dict(id=f"{pid}-{v}", question=pid, version=v, text=text,
                                 expected=case["expected"], results=dict.fromkeys(active)))
    if not selected:
        raise ValueError("No applicable tests. Change the question IDs or rubric criterion.")
    return selected, criteria


class Cases:
    def __init__(self, rows):
        self.rows = rows

    def pytest_generate_tests(self, metafunc):
        metafunc.parametrize("answer", self.rows, ids=[r["id"] for r in self.rows])


def score(rows, criterion=None):
    values = [r["grade"] if criterion is None else r["results"][criterion]
              for r in rows if criterion is None or criterion in r["results"]]
    n, grades = len(values), Counter(values)
    passed = grades["Pass"]
    return [n, passed, n - passed, grades["Minor"], grades["Critical"],
            f"{100 * passed / n:.1f}%" if n else "—"]


def summary(suite, rows, criteria, request):
    policy = {"none": "Report only", "critical": "Fail on critical", "any": "Fail on any issue"}
    questions = request["questions"]
    selection = "all" if questions == "all" else ", ".join(dict.fromkeys(r["question"] for r in rows))
    lines = [f"## {suite.title()} · Saved response tests", "",
             f"**Version** {request['version']} · **Questions** {selection} · "
             f"**Criterion** {request['criterion']} · **Mode** {policy[request['fail_on']]}", "",
             "| Scope | Total | Passed | Failed | Minor | Critical | Pass rate |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    groups = [("All selected", score(rows))]
    groups += [(v, score([r for r in rows if r["version"] == v])) for v in VERSIONS]
    groups += [(c, score(rows, c)) for c in criteria]
    for label, counts in groups:
        if counts[0]:
            lines.append("| " + " | ".join(map(str, [label, *counts])) + " |")
    lines += ["", "One test per answer. Failed includes minor and critical findings. "
              "The worst issue counts once. Criterion rows overlap and exclude inapplicable answers.",
              "", "In report-only mode, the job succeeds even if individual answers fail.",
              "", "### Results by answer", "", "| Answer | Result | Grade | Findings |",
              "| --- | --- | --- | --- |"]
    for r in rows:
        result = "Passed" if r["grade"] == "Pass" else "Failed"
        lines.append(f"| {r['id']} | {result} | {r['grade']} | {r['reason'] or '—'} |")
    n, passed, failed, _, _, rate = score(rows)
    lines += ["", f"**{passed} of {n} passed · {failed} failed · {rate} pass rate**", ""]
    return "\n".join(lines)


def run(suite, request, folder):
    rows, criteria = select(suite, request)
    folder.mkdir(parents=True, exist_ok=True)
    junit = folder / "junit.xml"
    code = pytest.main([str(HERE / "checks" / "answers.py"), "-q", "--tb=line",
                        f"--junitxml={junit}"], plugins=[Cases(rows)])
    if code not in (pytest.ExitCode.OK, pytest.ExitCode.TESTS_FAILED):
        return int(code)
    # Never turn missing tests, skips, errors or runner failures into a green report.
    tests = {t.get("name"): t for t in ElementTree.parse(junit).iter("testcase")}
    if len(tests) != len(rows):
        raise RuntimeError("The executed test count differs from the selection")
    for row in rows:
        test = tests[f"test_answer[{row['id']}]"]
        row["grade"] = max(row["results"].values(), key=GRADES.index)
        if (test.find("error") is not None or test.find("skipped") is not None
                or (test.find("failure") is not None) != (row["grade"] != "Pass")):
            raise RuntimeError(f"Unexpected pytest outcome for {row['id']}")

    with (folder / "answers.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Answer", "Grade", *criteria, "Reason", "Policy answer", "Actual answer"])
        for r in rows:
            writer.writerow([r["id"], r["grade"], *(r["results"].get(c, "—") for c in criteria),
                             r["reason"], r["expected"], r["text"]])
    mode = request["fail_on"]
    report = summary(suite, rows, criteria, request)
    (folder / "summary.md").write_text(report, encoding="utf-8")
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(report)
    print(report)
    return int(any(r["grade"] == "Critical" and mode == "critical"
                   or r["grade"] != "Pass" and mode == "any" for r in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=["smoke", "regression"])
    parser.add_argument("--request", type=Path, help="Override the checked-in request file")
    args = parser.parse_args()
    path = args.request or REQUESTS / f"{args.suite}.json"
    settings = json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit(run(args.suite, settings, HERE / "reports" / args.suite))
