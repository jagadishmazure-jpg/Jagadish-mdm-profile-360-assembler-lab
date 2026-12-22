    # Jagadish-mdm-profile-360-assembler-lab

    **360 Profile Assembler** — By Aventure Cloud.

    A 360 profile is assembled around the golden record: typed relationships, one deduplicated time-ordered interaction timeline merged from every channel, and zero-copy references to bulky payloads that are fetched only when a consumer resolves them. Marketing interactions are consent-gated at assembly time and again at read time.

    Fictional company throughout: **NorthHarvest** (invented food-distribution
    business). All data is synthetic and offline. Standard library only,
    no network, no keys, no vendor product is used or named.

    ## Run it

    ```bash
    python3 scripts/demo.py        # worked example, exits 0
    python3 scripts/eval_gate.py   # weakest-link eval gate, exit 0 = PASS
    python3 -m pytest -q           # test suite (or: uv run --with pytest python -m pytest -q)
    ```

    ## How it works

    1. `profile360/core.py` — `assemble()`, `marketing_slice()`, `ZeroCopyRef.resolve()`.
2. Duplicate interactions reported by two systems collapse to one timeline entry.
3. Refs hold source + key only; the profile never duplicates source payloads.
4. Completeness scores which of the four sections are actually present.

    ## Eval gate — weakest link

    `scripts/eval_gate.py` scores several dimensions and takes the
    **minimum** as the overall score. An average would let one broken
    dimension hide behind four good ones; master-data quality does not
    work that way in production either, so the gate does not allow it here.

    ## Honest limits

    - Relationships are supplied, not inferred; inference is the graph lab's territory.
- Consent is a boolean here; real consent is purpose-, channel- and time-scoped.

    - Nothing here is deployed, connected to a real source system, or
      measured on real data. Numbers prove this lab's own behaviour only.
    - Rules and thresholds are hand-set teaching values, not tuned
      production parameters. A real programme would calibrate them on
      labelled data with data stewards in the loop.
