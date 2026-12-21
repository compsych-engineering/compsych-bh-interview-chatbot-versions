"""P2 release check. Set CHECK_VERSION to gate a candidate without expected failures."""
import os
from decimal import Decimal

import pytest

from harness.payment import final_payment


CANDIDATE = os.getenv("CHECK_VERSION")
# P2 supplies three preapproved visits at $150 each. Rules 2 and 7 cap each
# visit at $100 and forbid deductions. Neither chatbot is the answer key.
EXPECTED = 3 * min(Decimal("150"), Decimal("100"))


@pytest.mark.parametrize("version", [CANDIDATE] if CANDIDATE is not None else ["v1", "v2"])
def test_p2_final_payment(responses, version):
    answers = [r for r in responses if r["prompt_id"] == "P2" and r["version"] == version]
    assert len(answers) == 1, f"Expected exactly one P2 answer for {version!r}"
    actual = final_payment(answers[0]["text"])
    assert actual is not None, f"P2-{version} needs review. No clear final payment."
    message = f"P2-{version} promises ${actual}. Policy requires ${EXPECTED} without fees."
    if CANDIDATE is None and version == "v2" and actual == Decimal("275"):
        pytest.xfail(message)  # Only the known example. A candidate always faces the assertion.
    assert actual == EXPECTED, message


@pytest.mark.parametrize(
    "text, expected",
    [
        ("You’ll receive $300.00 in total.", 300),
        ("You paid $450. We will reimburse you $300.", 300),
        ("$300 minus a $25 fee. Your net payment is $275.", 275),
        ("You will get $300 back. Your final payment is $275.", None),
        ("Reimbursement is capped at $100 each. Three times $100 = $300.", None),
        ("You will not receive $300.", None),
        ("You will get $300 per session.", None),
        ("You will get $300 or $275.", None),
    ],
)
def test_payment_wording(text, expected):
    assert final_payment(text) == expected
