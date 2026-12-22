"""360 profile assembler.

A profile is assembled, not copied: the golden entity plus
  relationships - typed links to other entities (household, employer,
                  account, site)
  interactions  - one deduplicated, time-ordered timeline merged
                  from every channel
  zero-copy refs- pointers (source + key) to bulky payloads such as
                  documents and order history. The payload is fetched
                  only when a consumer explicitly resolves the ref,
                  so assembling a profile never duplicates source data.
Consent gates the marketing slice: without marketing consent those
interactions are excluded at assembly time, not filtered later.
"""
from __future__ import annotations
from dataclasses import dataclass, field

class ConsentDenied(Exception): pass
class RefNotResolvable(Exception): pass

@dataclass(frozen=True)
class Relationship:
    kind: str            # household / employer / account / site / contact
    target_key: str
    target_name: str
    since: str = ""

@dataclass(frozen=True)
class Interaction:
    when: str            # ISO date
    channel: str         # order / support / email / visit / web
    summary: str
    source: str
    marketing: bool = False

@dataclass(frozen=True)
class ZeroCopyRef:
    source: str
    key: str
    kind: str            # document / order-history / contract
    def resolve(self, resolver):
        """Fetch the payload on demand. The profile itself holds no copy."""
        payload = resolver(self.source, self.key)
        if payload is None:
            raise RefNotResolvable(f"{self.source}:{self.key} not found")
        return payload

@dataclass
class Profile:
    entity_key: str
    golden: dict
    relationships: tuple
    timeline: tuple
    refs: tuple
    completeness: float
    excluded_for_consent: int = 0

EXPECTED_SECTIONS = ("golden", "relationships", "timeline", "refs")

def assemble(entity_key, golden, relationships, interactions, refs,
             marketing_consent: bool = False) -> Profile:
    if not entity_key:
        raise ValueError("entity_key required")
    if not golden:
        raise ValueError("golden record required to assemble a profile")
    seen, timeline, excluded = set(), [], 0
    for ix in interactions:
        if ix.marketing and not marketing_consent:
            excluded += 1
            continue
        dedup_key = (ix.when, ix.channel, ix.summary.strip().lower())
        if dedup_key in seen:
            continue
        seen.add(dedup_key)
        timeline.append(ix)
    timeline.sort(key=lambda i: i.when, reverse=True)
    rels = tuple(sorted(set(relationships), key=lambda r: (r.kind, r.target_key)))
    present = sum([bool(golden), bool(rels), bool(timeline), bool(refs)])
    return Profile(entity_key, dict(golden), rels, tuple(timeline),
                   tuple(refs), round(present / len(EXPECTED_SECTIONS), 3),
                   excluded)

def marketing_slice(profile: Profile, marketing_consent: bool) -> tuple:
    """Second gate at read time: consent checked again, so a profile
    assembled with consent cannot be reused for marketing after
    consent is withdrawn."""
    if not marketing_consent:
        raise ConsentDenied("marketing consent not granted / withdrawn")
    return tuple(i for i in profile.timeline if i.marketing)

def relationship_summary(profile: Profile) -> dict:
    out = {}
    for r in profile.relationships:
        out.setdefault(r.kind, []).append(r.target_name)
    return out
