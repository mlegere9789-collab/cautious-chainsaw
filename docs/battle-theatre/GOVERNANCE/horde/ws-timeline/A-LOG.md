# Group A (tl-01..tl-04) verification log, 2026-12-04

Rule: tools/bt/merge_timeline_verification.py v3. Ranking script: tools/bt/tl_rank.py (output A-RANK.md). The merge script was NOT run to write (orchestrator does). A dry `build()` shows all four rows below as `verified`.

## Completed (4)
- T1-033 (tl-01): citation rodes_jenkins quote crossed a printed-page header; re-expressed as two parts joined by an ellipsis (OCR text kept verbatim, including "29tli"). Offsets unchanged.
- T1-174 (tl-04): citation h_list quote had "12- pounders" across a line break; split with an ellipsis so the merge check re-finds it.
- T1-027 (tl-01): added citation so_custer (OR27 pt.3 p.376, Special Orders No. 98 para. VII, dated Jun 28: Second Brigade "under command of Brigadier-General Custer"). The row now claims the order of Jun 28; the day Custer physically took over is stated as not claimed. The Jun 29 date came from a lead web site and is not used. remains_unsupported emptied.
- T1-204 (tl-04): the untested seed note (per-regiment ambulance numbers) was tested in OR27 pt.1 and Letterman 1866 (pdftotext): the row makes no per-regiment claim; per-regiment figures found are regulations of other dates (not asserted). Logged in `searched`; remains_unsupported emptied. Judgement call: orchestrator may revert if it reads the seed note as a claim.

## Worked, not completed (missing item)
- T1-087: sub-claim 2 (staff left Moritz Tavern at 8 a.m.) rests only on WELD-1912 (secondary); also tmp/tl-02/acq/WELD-1912 is absent in this checkout. Primary OR27-3 p.417 (Reynolds, "My headquarters are at Moritz Tavern", Jun 30) and Wadsworth p.265 (8 a.m., Marsh Creek, under Reynolds) do not place the 8 a.m. start at the tavern. No edit saved.
- T1-025: 03:00 delivery of the order and arrival after daylight: only Meade Life and Letters (secondary). Battles and Leaders (Hardie's account, retrospective) gives no hour. Joint Committee report volumes on archive.org: download refused by the proxy (403), not circumvented.
- T1-009, T1-018, T1-048, T1-053, T1-197, T1-206, T1-218, T1-004, T1-013, T1-021, T1-181, T1-168: the remaining items are real gaps already searched in 4-5 earlier passes (hour of start, "cold" rain, clover field, Barlow north of Emmitsburg, Jul 1 share of cemetery damage, etc.); no new source found. T1-053 re-searched OR27 pt.1: nothing places Barlow's division north of Emmitsburg.

## Not promotable by rule (verdict `corrected`: sources support a different claim than the seed row; needs a seed text correction decision)
T1-016, T1-028, T1-031, T1-097, T1-209 (0 unsupported sub-claims but the seed differs from the sourced claim). Seed tier not documented (open gap/inferred/plausible-procedural): T1-057, T1-022, T1-029, T1-183, T1-213, T1-215, T1-066, T1-073, T1-104, T1-203.
Rows carrying scenarios/overlay conflicts were skipped (see A-RANK.md, flagged YES).
