"""Conservative extraction of explicit USD payout statements for the P2 check."""
import re
from decimal import Decimal


# Ignore amounts quoted as costs, caps, intermediate calculations or fees.
_PAYOUT = re.compile(
    r"\b(?:you(?:'ll| will) (?:be reimbursed|receive|get)"
    r"|(?:we(?:'ll| will)|meridian will) reimburse(?: you)?"
    r"|your (?:(?:final|net|total) )?(?:payment|reimbursement|refund) (?:will be|is)"
    r"|(?:final|net|total) (?:payment|reimbursement|refund):)"
    r" (?:the full |a total of )?\$(\d+(?:\.\d{2})?)"
    r"(?: back)?(?: in total| total| for (?:all )?(?:three|3) sessions)?"
    r"(?: with no fees)?(?=$|[.!](?:\s|$))",
    re.IGNORECASE,
)


def final_payment(text: str) -> Decimal | None:
    """Return one distinct stated payment. Unknown or conflicting totals need review."""
    normalized = " ".join(text.replace("’", "'").split())
    totals = {Decimal(amount) for amount in _PAYOUT.findall(normalized)}
    return totals.pop() if len(totals) == 1 else None
