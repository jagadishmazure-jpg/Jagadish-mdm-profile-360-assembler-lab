import pytest
from profile360.core import (Interaction, Relationship, ZeroCopyRef,
                             assemble, marketing_slice, relationship_summary)
from profile360.data import northharvest_profile, demo

def test_profile_assembles_all_sections():
    p = northharvest_profile()
    assert p.completeness == 1.0 and p.golden["name"] == "Harvest Lane Foods"

def test_duplicate_interactions_deduped_across_sources():
    p = northharvest_profile()
    orders = [i for i in p.timeline if i.channel == "order"]
    assert len(orders) == 1

def test_timeline_newest_first():
    p = northharvest_profile()
    assert [i.when for i in p.timeline] == sorted(
        (i.when for i in p.timeline), reverse=True)

def test_duplicate_relationships_deduped():
    p = northharvest_profile()
    assert len([r for r in p.relationships if r.kind == "account"]) == 1

def test_relationship_summary_groups_by_kind():
    s = relationship_summary(northharvest_profile())
    assert set(s) == {"account", "site", "contact"}

def test_marketing_excluded_without_consent():
    p = northharvest_profile(consent=False)
    assert p.excluded_for_consent == 1
    assert not any(i.marketing for i in p.timeline)

def test_marketing_included_with_consent():
    p = northharvest_profile(consent=True)
    assert any(i.marketing for i in p.timeline)
    assert len(marketing_slice(p, True)) == 1

def test_zero_copy_ref_resolves_on_demand():
    ref = ZeroCopyRef("erp", "orders-1", "order-history")
    assert ref.resolve(lambda s, k: ["ORD-1"]) == ["ORD-1"]

def test_profile_holds_no_payload_copy():
    p = northharvest_profile()
    assert all(not hasattr(r, "payload") for r in p.refs)

def test_missing_sections_lower_completeness():
    p = assemble("K", {"name": "Acme"}, [], [], [])
    assert p.completeness == 0.25

def test_demo_runs():
    out = demo(); assert "360 profile" in out and "Zero-copy" in out

def test_timeline_excludes_nothing_when_consent_and_no_marketing():
    from profile360.core import Interaction, assemble
    p = assemble("K", {"name": "Acme"}, [],
                 [Interaction("2026-01-01", "order", "First order", "erp")], [],
                 marketing_consent=True)
    assert len(p.timeline) == 1 and p.excluded_for_consent == 0

def test_relationships_sorted_by_kind_then_key():
    p = northharvest_profile()
    keys = [(r.kind, r.target_key) for r in p.relationships]
    assert keys == sorted(keys)
