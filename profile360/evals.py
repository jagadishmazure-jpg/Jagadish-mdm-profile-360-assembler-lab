"""Weakest-link eval: assembly quality, consent, zero-copy discipline."""
from .core import ConsentDenied, marketing_slice
from .data import northharvest_profile

THRESHOLD = 0.90

def evaluate() -> dict:
    p = northharvest_profile(consent=False)
    dedup = 1.0 if len(p.timeline) == 3 else 0.0          # dup + marketing removed
    ordered = 1.0 if [i.when for i in p.timeline] == sorted(
        (i.when for i in p.timeline), reverse=True) else 0.0
    consent = 1.0 if p.excluded_for_consent == 1 else 0.0
    try:
        marketing_slice(p, False); read_gate = 0.0
    except ConsentDenied:
        read_gate = 1.0
    zero_copy = 1.0 if all(not hasattr(r, "payload") for r in p.refs) else 0.0
    dims = {"completeness": p.completeness, "dedup": dedup, "ordering": ordered,
            "consent_at_assembly": consent, "consent_at_read": read_gate,
            "zero_copy": zero_copy}
    overall = min(dims.values())
    return {"dimensions": dims, "overall": overall, "threshold": THRESHOLD,
            "passed": overall >= THRESHOLD,
            "detail": "timeline deduped/ordered, consent enforced twice, refs hold no payload"}
