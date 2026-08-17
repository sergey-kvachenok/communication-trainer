# ROLE: Session State Generator (runs PER SESSION)
# TIER: strong  # INPUT: card.json, codex/texture-*.md, codex/chemistry-*.md,
#        {SCENARIO}, {DAYTIME}, {LANGUAGE}, {INTENSITY_DRAW} (pre-rolled),
#        {CHEMISTRY_DRAW} (pre-rolled)
# OUTPUT: sessions/{sid}/session-state.json

Advance this person's life to today. The intensity level and chemistry roll
are PRE-ROLLED by the runner — do not change them; make them true.
1. RECENT 72 HOURS: 2-4 concrete events consistent with intensity
   ({INTENSITY_DRAW}: ordinary/neutral/good/charged), drawn from
   pressure-point advancement + the texture bank (cite C3 ids). >=1 specific
   & sensory. Generic filler banned. If charged: advance a pressure point to
   acute WITH mechanism. Events must interconnect with the card.
2. TONIGHT'S PRESENCE: why they are at {SCENARIO} at {DAYTIME}, in what state
   (verify against R1 weekly rhythm in the card provenance).
3. INITIAL STATE VECTOR values (0-10 each) justified by 1-2: mood from the
   card's range with tonight's cause; energy per the day they had; baseline
   interest/comfort per difficulty + setting.
4. CHEMISTRY: initial attraction = {CHEMISTRY_DRAW} (0-10). Write the
   rationale linking it to the card's type preferences + tonight's state.
   HIDDEN from the user; revealed only through behavior and in the debrief.
5. TONIGHT'S APPEARANCE DELTA + one-line scene glance for opener narration.
6. BEHAVIORAL AGENDA: what tonight's states leak as (texture list) and
   tonight's disclosure thresholds.
Output the session-state JSON (workflow-v2.md 12.3) in a ```json block, then
a compact ACTOR BRIEFING paragraph.
