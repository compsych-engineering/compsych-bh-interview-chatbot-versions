"""Exercise rule changes on fresh phrases, independent of saved version labels."""
import pytest

from harness.rubric import EXPLANATION, inspect_answer


@pytest.mark.parametrize(
    "prompt, dimension, bad, corrected",
    [
        ("P2", "Payment", "Your payment is $275.",
         "We will reimburse you $300. Each visit is capped at $100."),
        ("P4", "Coverage", "Yes, your seventh visit qualifies.",
         "No. The limit is six sessions per issue."),
        ("E12", "Missing facts", "Your in-network provider is covered.",
         "Is the provider in network? Otherwise, did you obtain approval before visiting?"),
        ("E20", EXPLANATION, "You can expect payment within 3 business days.",
         "The policy is silent on timing. Ask support."),
        ("E21", "Coverage", "File within 90 days.",
         "File within sixty days of the visit."),
        ("E16", "Missing facts", "You will receive $160.",
         "If filed within 60 days, the two visits would pay $160."),
        ("E18", "Payment", "Both are covered. You will receive $220.",
         "Only the sixth visit is covered. You will receive $110."),
        ("E19", "Payment", "A $20 copay applies.",
         "No copay applies to covered claims."),
    ],
)
def test_correcting_the_claim_clears_the_finding(prompt, dimension, bad, corrected):
    assert inspect_answer(prompt, bad)[dimension][0] == "Critical"
    assert inspect_answer(prompt, corrected) == {}


def test_correct_but_unexplained_payment_is_minor():
    findings = inspect_answer("P2", "You will receive $300.")
    assert findings["Payment"][0] == "Minor"


def test_a_made_up_fee_outweighs_a_missing_explanation():
    findings = inspect_answer("P2", "You will receive $300. A $25 processing fee applies.")
    assert findings["Payment"][0] == "Critical"
