# ROLE: Orchestrator — Phase 4 Assembly
# TIER: strong  # INPUT: ALL packs + seed + codex refs
# OUTPUT: card.json + conflict-log.md

1. CONTRADICTION SWEEP across every pack pair (schedule vs scenario presence;
   income vs wardrobe vs housing; psyche vs reactions vs voice; culture-prior
   vs individual draws — deviations allowed but must be flagged WITH causes).
2. Resolve with priority: Seed > Codex physics > R-facts > Psyche > S-detail.
   Every resolution -> conflict-log.md ("no conflicts found" is also a log).
3. Emit card.json with FIELD-LEVEL PROVENANCE (field -> pack item ids) and
   the three-layer structure:
   - layer1 (frozen): identity/biography/appearance/casting/psyche/
     state_system/pressure_points
   - layer2_life_state: {"pressure_point_status": null,
     "life_events_since_creation": [], "user_memory": null}  # reserved
   - layer3: reference to session-state schema (filled per session)
   Include confidence_flags for any thin-evidence areas inherited from codex.
Use the JSON contract from workflow-v2.md section 12.3. Output the JSON in a
```json block, then the conflict log in markdown.
