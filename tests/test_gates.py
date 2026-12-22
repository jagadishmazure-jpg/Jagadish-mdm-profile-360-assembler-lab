"""Bypass / reject / absent-path tests for consent and refs."""
import pytest
from profile360.core import (ConsentDenied, RefNotResolvable, ZeroCopyRef,
                             assemble, marketing_slice)
from profile360.data import northharvest_profile
from profile360.evals import evaluate

def test_eval_gate_passes():
    assert evaluate()["passed"]

def test_bypass_assembled_with_consent_still_gated_at_read():
    p = northharvest_profile(consent=True)     # consent later withdrawn
    with pytest.raises(ConsentDenied):
        marketing_slice(p, marketing_consent=False)

def test_absent_consent_defaults_to_denied():
    p = northharvest_profile()                  # no consent argument
    assert not any(i.marketing for i in p.timeline)

def test_unresolvable_ref_raises_not_silent_none():
    ref = ZeroCopyRef("erp", "missing", "contract")
    with pytest.raises(RefNotResolvable):
        ref.resolve(lambda s, k: None)

def test_assembly_without_golden_rejected():
    with pytest.raises(ValueError):
        assemble("K", {}, [], [], [])

def test_assembly_without_key_rejected():
    with pytest.raises(ValueError):
        assemble("", {"name": "Acme"}, [], [], [])

def test_golden_is_copied_not_aliased():
    golden = {"name": "Acme"}
    p = assemble("K", golden, [], [], [])
    golden["name"] = "Mutated"
    assert p.golden["name"] == "Acme"

def test_non_marketing_timeline_survives_no_consent():
    p = northharvest_profile(consent=False)
    assert {i.channel for i in p.timeline} == {"order", "support", "visit"}
