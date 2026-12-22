"""Fictional NorthHarvest 360 profile fixture."""
from .core import (Interaction, Relationship, ZeroCopyRef, assemble,
                   marketing_slice, relationship_summary)

def northharvest_profile(consent=False):
    golden = {"name": "Harvest Lane Foods", "city": "Grand Rapids",
              "status": "active", "email": "ops@harvestlane.example"}
    rels = [Relationship("account", "ACC-9", "Harvest Lane main account", "2019-03-04"),
            Relationship("site", "SITE-2", "Orchard Avenue warehouse"),
            Relationship("contact", "PER-31", "Marta Ellison (buyer)"),
            Relationship("account", "ACC-9", "Harvest Lane main account", "2019-03-04")]
    ixs = [Interaction("2026-11-02", "order", "Ordered 40 cases orchard mix", "erp"),
           Interaction("2026-11-02", "order", "Ordered 40 cases orchard mix", "crm"),
           Interaction("2026-11-20", "support", "Delivery window complaint", "support"),
           Interaction("2026-12-01", "email", "Winter catalogue campaign", "crm", marketing=True),
           Interaction("2026-10-15", "visit", "Quarterly business review", "crm")]
    refs = [ZeroCopyRef("doc-store", "contract-0042", "contract"),
            ZeroCopyRef("erp", "orders-0042", "order-history")]
    return assemble("NH-CUST-0042", golden, rels, ixs, refs,
                    marketing_consent=consent)

def demo() -> str:
    p = northharvest_profile(consent=False)
    lines = [f"360 profile {p.entity_key}: {p.golden['name']} "
             f"(completeness {p.completeness})", "=" * 46,
             f"Relationships: {relationship_summary(p)}", "Timeline:"]
    for i in p.timeline:
        lines.append(f"  {i.when} [{i.channel}] {i.summary}")
    lines.append(f"Excluded for consent: {p.excluded_for_consent}")
    lines.append(f"Zero-copy refs (not copied): "
                 f"{[(r.source, r.key) for r in p.refs]}")
    store = {("erp", "orders-0042"): ["ORD-1", "ORD-2"]}
    lines.append(f"Resolved on demand: {p.refs[1].resolve(lambda s, k: store.get((s, k)))}")
    try:
        marketing_slice(p, marketing_consent=False)
    except Exception as exc:
        lines.append(f"Marketing slice refused: {exc}")
    return "\n".join(lines)
