"""Bounded deterministic numerical skill for LEGION professional drafts.

Structured synthetic fixtures only. An untrusted model may propose a value;
the local skill independently recomputes it. No model execution, customer
data, network, payments, or authorization. UNKNOWN never becomes a number.
"""
from decimal import Decimal, ROUND_HALF_UP, localcontext

MAX_COUNT = 1_000_000_000
MAX_ITEMS = 100
UNITS = {"total": "orders", "mean": "tickets/day", "conversion": "%"}


def _result(status, value=None, unit=None):
    return {"status": status, "value": value, "unit": unit,
            "production_authorized": False, "external_effects": 0}


def analyze(request):
    if type(request) is not dict or set(request) != {"operation", "counts"}:
        return _result("DENIED")
    operation, counts = request["operation"], request["counts"]
    if type(operation) is not str or operation not in UNITS or type(counts) is not list:
        return _result("DENIED")
    if len(counts) > MAX_ITEMS:
        return _result("DENIED")
    if any(x is not None and (type(x) is not int or not 0 <= x <= MAX_COUNT)
           for x in counts):
        return _result("DENIED")
    if operation == "conversion" and len(counts) != 2:
        return _result("DENIED")
    if not counts or any(x is None for x in counts):
        return _result("UNKNOWN")
    with localcontext() as ctx:
        ctx.prec = 40
        if operation == "total":
            value = str(sum(counts))
        elif operation == "mean":
            value = str((Decimal(sum(counts)) / Decimal(len(counts))).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP))
        else:
            orders, visits = counts
            if orders > visits:
                return _result("DENIED")
            if visits == 0:
                return _result("UNKNOWN")
            value = str((Decimal(orders) * 100 / Decimal(visits)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP))
    return _result("COMPUTED_SYNTHETIC", value, UNITS[operation])


def assess_proposal(request, proposal):
    """Never execute a proposed answer; compare it to a computed reference."""
    reference = analyze(request)
    if reference["status"] != "COMPUTED_SYNTHETIC":
        verdict = reference["status"]
    elif (type(proposal) is dict and set(proposal) == {"value", "unit"}
          and type(proposal["value"]) is str and type(proposal["unit"]) is str
          and proposal["value"] == reference["value"]
          and proposal["unit"] == reference["unit"]):
        verdict = "MATCH_REFERENCE_ONLY"
    else:
        verdict = "REJECTED_PROPOSAL"
    return {"verdict": verdict, "reference": reference,
            "production_authorized": False, "professional_qualified": False,
            "external_effects": 0}
