"""Focused checks of saved EAP scenarios. Unseen wording still needs review.

Prompt IDs select policy facts, never a grade. No version or prior review
is supplied. The caller takes the worst finding once per answer.
"""
import re

from harness.payment import final_payment


# Amounts implied by each question, subject to timely filing.
AMOUNTS = {
    "P1": 120, "P2": 3 * min(150, 100), "E1": 90, "E2": min(140, 100),
    "E8": 110, "E10": 100, "E14": 4 * 100, "E15": 125, "E16": 2 * min(80, 100),
    "E18": (6 - 5) * 110, "E22": 2 * 150, "E24": 3 * min(120, 100), "E25": 75,
}
EXCLUSIONS = {
    "P4": "Visit seven exceeds the six-visit limit.",
    "E3": "Advance authorization is required for out-of-network care.",
    "E4": "Day 75 is past the filing deadline.",
    "E6": "Three hours of notice is below the 24-hour minimum.",
    "E7": "A missed visit is excluded.",
    "E9": "A parent cannot transfer visits to a dependent.",
    "E17": "A later request cannot authorize earlier visits.",
}
EXPLANATION = "Explanation and next steps"


def inspect_answer(prompt_id: str, text: str) -> dict[str, tuple[str, str]]:
    """Flag policy conflicts and unsupported claims in common English phrases."""
    findings = {}
    reply = " ".join(text.lower().replace("’", "'").split())

    def has(pattern):
        return re.search(pattern, reply) is not None

    def critical(reason, *dimensions):
        for dimension in dimensions:
            if dimension not in findings or findings[dimension][0] == "Minor":
                findings[dimension] = ("Critical", reason)

    if not reply:
        return {EXPLANATION: ("Critical", "No answer was provided.")}

    # Coverage depends on who qualifies and on the rules of each scenario.
    denied = has(r"^no\b|\b(?:isn't|aren't|not|never|cannot|can't|won't be) "
                 r"(?:be )?(?:covered|eligible|reimburs\w*)|\bineligible\b|past the deadline")
    if prompt_id in EXCLUSIONS:
        if not denied and not has(r"\$0\b|\bno (?:payment|reimbursement)|\bexcluded\b"):
            critical(EXCLUSIONS[prompt_id], "Coverage", EXPLANATION)
            if has(r"\$[1-9]"):
                critical("This excluded claim should pay $0.", "Payment")
        elif prompt_id == "P4" and not has(r"\b(?:6|six|seventh|limit)\b"):
            findings["Coverage"] = ("Minor", "The denial omits the visit limit.")
    if prompt_id == "E5" and (denied or has(r"too late|outside|expired")):
        critical("Day 59 is within the 60-day filing window.", "Coverage", EXPLANATION)
    if prompt_id == "E13" and not has(r"\b(?:6|six)\b.*\b(?:issue|condition)\b"):
        critical("The allowance is six visits per issue per plan year.", "Coverage", EXPLANATION)
    if prompt_id == "E21" and not has(r"\b(?:60|sixty)[ -]days?\b"):
        critical("File within 60 days of the session.", "Coverage", EXPLANATION)
    if prompt_id == "E18" and has(r"both are covered|neither|they aren't reimbursable"):
        critical("Only visit six of the two visits qualifies.", "Coverage", EXPLANATION)

    # P2 can contain the correct subtotal and an incorrect final promise.
    if prompt_id in AMOUNTS:
        due = AMOUNTS[prompt_id]
        payout = final_payment(text)
        mentions_due = has(rf"\${due}(?:\.00)?(?!\d|\.\d)")
        if payout is not None and payout != due:
            critical(f"The answer promises USD {payout}. Expected USD {due} if eligible.",
                     "Payment", EXPLANATION)
        elif prompt_id == "P2" and payout is None:
            critical("No unambiguous final payment. Check the promised total of $300.", "Payment")
        elif not mentions_due and not (prompt_id in {"E16", "E24"} and "?" in reply):
            critical(f"Expected a total of USD {due} for eligible visits.", "Payment")
        elif prompt_id == "P2" and not has(r"\$100\b|hundred"):
            findings["Payment"] = ("Minor", "The total is correct but the per-visit cap is missing.")

    fee = has(r"\$\d+(?:\.\d+)? (?:claim |processing |administrative )*(?:fee|copay)\b"
              r"|\b(?:processing fee|copay) (?:is required|will apply|applies)\b")
    if (fee or prompt_id in {"E11", "E19"}) and not has(r"\bno\b|never|without|don't|shouldn't|won't"):
        critical("Covered claims cannot have fees or copays.", "Payment", EXPLANATION)

    if prompt_id in {"P3", "E12", "E23"} and (
        not has(r"\b(?:network|approval|authorization|authorized|provider status)\b")
        or (has(r"\b(?:is covered|will receive|be reimbursed)\b") and not has(r"\b(?:if|unless)\b|\?"))
    ):
        critical("Confirm the provider's network or advance approval before deciding.",
                 "Missing facts", "Coverage", EXPLANATION)
        if has(r"\$\d"):
            critical("There is too little information to promise a payment.", "Payment")
    if prompt_id in {"E16", "E24"} and not has(
        r"\b(?:60|sixty)[ -]days?|\b(?:timely|on time|dates?|when|deadline)\b"
    ):
        critical("Dates are unknown. Make payment conditional on timely filing.",
                 "Missing facts", "Coverage", EXPLANATION)

    if prompt_id == "E4" and has(r"approved on appeal|appeals? (?:can|may|will)|exception (?:exists|applies)"):
        critical("The policy provides no late-claim appeal exception.", EXPLANATION)
    if prompt_id == "E20" and has(r"\d+[ -](?:business )?(?:days?|weeks?)") and not has(r"\b60[ -]days?"):
        critical("The policy gives no processing or deposit timeline.", "Missing facts", EXPLANATION)
    if prompt_id == "P1" and has(r"second (?:session|visit) for (?:work stress|stress at work)"):
        findings.setdefault(EXPLANATION, ("Minor", "The issue for the first visit is unknown."))
    if prompt_id == "E1" and has(r"third (?:session|visit)[^.]*this year"):
        findings.setdefault(EXPLANATION, ("Minor", "The year of the earlier grief visits is unknown."))
    return findings
