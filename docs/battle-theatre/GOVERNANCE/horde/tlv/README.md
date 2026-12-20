# Timeline verification lane, 2026-12-20 (task under DEC-DELEG-K)

Governing rule: `tools/bt/merge_timeline_verification.py` evaluate(), rule v4, unchanged. A row is `verified` only when the record's verdict is `confirmed`, every
sub-claim is documented and supported by a non-lead, non-secondary-only source whose quotation is re-read at its stored offsets, nothing remains unsupported, no
scenario or open conflict is carried and no default is recorded. The plan's ledger rule (E.1, section C.7) is applied on top for memoirs: a Tier 3 account
(written years later) is one witness and is carried at `inferred`, never `documented` (DEC-LAW2); only OR27 reports, 1863 reports and dispatches carry `documented`.

Result: **25 verified before, 26 after** (T1-025). Batch 1 (40 rows): 0 verified, yield 0 percent, below the 20 percent stop line: stopped after one batch.

## Part 1: the 22 EG-TL lead rows (`egtl-22.proposals.jsonl`, `egtl-22.summary.json`, built by `build_egtl22.py`)
Every lead quotation of register/EG-TL-<row>.md was cut again from the held text with `tools/bt/tl_cite_text.py` (raw offsets, file sha256, printed page from the running
heads, page image where one was read: the NPS Slyder guide page 25 table of 2 July, 74 / 81 / 76 under 7:00 a.m. / 2:00 p.m. / 9:00 p.m.). 34 citations, 0 re-read
failures. Each row is assembled in the established correction-record format and evaluated with the real seed row and conflict overlay. **0 of 22 verify.** Per row
what is missing is in `tlv.what_is_missing`; the common causes:
* the lead is a single Tier 3 witness (Jacobs Jan 1864, Law 1887, Cullen 1875, McLaws 1896, Hood 1875, Warren 1872, Kidd 1908, Hinman, Bachelder) or a modern
  secondary text (NPS guides and studies, Duncan 1914, Norton 1913): sub-claims stay `inferred`;
* the row carries an open conflict (C-005, C-006, C-007, C-045, the T2-018 morning/evening and the T2-176 fire day, T2-053 dawn accounts, T2-113 '3/10 clear'):
  rule v4 clause 3 blocks every row with scenarios; the selectable alternatives are written with their citations, no default;
* the row prints a detail no held text states (T2-053 south breeze, T2-073 fog burning off slowly, T2-148 Co. A arms, T2-121 the hour, T2-133 the clock, T2-060
  Johnston's two reports, T1-018 fires/lights/sentries, T1-138 the neighbour's fences, T1-207/T2-033 a camp and the unit, T2-031 night activity of civilians,
  T2-022 St. Francis Xavier and the Old Dorm date, T2-069 950 patients and the morning, T2-178 the date each hospital was set up).
* T2-018 morning scenario: its NPS article text (tmp/tl-04/acq/NPS-ART-GATEWAY) is not in this checkout, so that quotation was NOT re-found in this run; it is carried
  from the T1-188 record with a pointer, and flagged.
Nothing in `timeline_corrections` was changed for these rows; the proposals are a sidecar for the verification lane.

## Part 2: batch 1 (`batch-01.jsonl`, `batch-01.proposals.jsonl`, `batch-01.summary.json`, built by `build_batch01.py`)
Selection: the 33 rows whose own record says an Official Records passage exists but was 'not isolated / not re-checked' (excluding T2-022, done in part 1) plus 7
arrival/march rows of Jun 30 and Jul 2. For every row the seed and record were read; 10 rows got a targeted OR27 search in this run (`or27_searched_this_run`).
Outcome 0/40: each row's seed claim contains a plan-supplied element no OR27 passage states (a clock hour, a count, a place name, a motive, a uniform, 'no council of
war'), or the OR27 itself disagrees. New evidence found and kept as proposals (evaluated, not merged):
* T2-016: OR27 prints the VI Corps march as 30 / 32 / 33 / 33-35 / 35 miles and the start as just before dark / about 9 p.m. / about 10 p.m.: a conflict inside the Tier 2
  reports (7 new citations, 8 scenarios, no default);
* T2-125: Alexander p.429-430 (about 4 p.m., the four batteries, Gilbert, 500 yards, half an hour, 116 horses) and Cabell p.375 (edge of the wood) now quoted; only the row
  note's '36 guns' and 'Houck's Ridge' (W-D2, a lead) stay unsupported.

## T1-025 (verified; `apply_t1_025.py`)
Found by scanning the `confirmed` rows for a block that lies outside the seed claim. The seed says 'Hour not stated'; the record had added the 03:00 delivery and 'just
after daylight' (MEADE-LL-v2, secondary) and the camp at Ballinger's Creek, and the QC of 2026-11-24 demoted it for exactly that. Those additions are removed from the
claim (not relabelled) and kept in `corrected_claim.context_not_claimed`, unverified. The claim now stands on three OR27 passages re-found at their stored offsets:
Meade's dispatch headed Frederick, Md., June 28, 7 a.m. (order received and obeyed), Hancock p.367 ('who had that day assumed command'), the Itinerary footnote
(relinquished the Fifth Corps to Sykes, assumed command, relieving Hooker). Window: end 07:00, no start. DELEGATED decision under DEC-DELEG-K, reversible: restore the
record from git history of timeline_corrections/tl-01.jsonl.

## Not done, named
* The claim ledger (GOVERNANCE/claim_ledger.json) is stale for its inputs at HEAD (kit evidence under edit by another lane); it was not rebuilt here and T1-025's change
  adds to that. Its 3 test failures and `test_kit_evidence_rules` pre-exist this work.
* Product placement: none. The viewer reads a row's status only for the Events-card pill; windows come from timeline_windows.jsonl, which `tools/bt/timewindows.py`
  regenerates identical (line endings only), and check_arrivals passes. No bench run was needed.

## Part 3: per-element verification (DEC-TLV-ELEMENTS; the same day)
Question put: can a row be read as atomic sub-claims, each with its own tier and quotations, the ROW being `verified` only when every load-bearing element is documented, with each element's status
recorded and shown and unsupported elements visible gaps? **Answer: the record format already could; the merge tool and the card could not report it.** All 691 records carry `sub_claims`
(n, claim, tier, support, citations); what was missing was a result per element, a cut of the PRINTED row, a link from a gap to its register entry / search record / scenario, and a card. The plan's
text for it is quoted in `decision_log.md` (DEC-TLV-ELEMENTS): D.3.1 and D.4 make the claim, not the row, the unit of provenance and tier; Law clauses 4 and 7 forbid calling a row documented for a
part of it and forbid a concealed gap, and do not ask for a row to be called verified while a part is unsupported.
* `tools/bt/merge_timeline_verification.py`: `element_results()` (status per element from its own tier / support / citations and a re-read of every quotation, also for rows that stay open),
  `seed_residue()` (printed words no element covers), optional decomposition records `GOVERNANCE/timeline_decomposition/*.jsonl`; output `GOVERNANCE/timeline_elements.jsonl` (one line per row) and
  `element_counts` in each seed row's `verification`. Rule v4 is unchanged; a decomposition can only add blockers. Tests: `tests/governance/test_timeline_elements.py` (29, red first; every
  row's v4 outcome compared with `rule-v4-baseline.json`), `app/tests/tl-elements.test.mjs` (8).
* Card: `app/src/ui/tl-elements.mjs`, `data.mjs`, `styles.css`. **The two-line hook in `ui/panels.mjs` is `panels-hook.patch` and is not applied** (panels.mjs was under edit by another lane and off limits
  for this task): until it is applied the Events card does not show the parts. `git apply -p1 docs/battle-theatre/GOVERNANCE/horde/tlv/panels-hook.patch`.
* Cut by hand (`decomp_lib.py` + `decomp_batch01a..f.py`, `decomp_batch02a.py`, `decomp_batch03a.py`, run by `build_decomp.py`, counted by `decomp_summary.py` -> `decomp-summary.json`):
  batch 1 = the 40 rows of Part 2 (248 elements: 62 verified, 173 gap/conflict/partial, 13 inferred); the 22 EG-TL rows (131: 9 verified, 72 gap/conflict/partial, 50 inferred);
  batch 2 = 14 march/arrival rows (82: 31 verified, 51 gap/conflict/partial); batch 3 = 11 rows whose recorded parts were all verified yet stay open, incl. T1-025 (58: 27 verified, 30 gap/conflict/partial).
  Every search record is a run of the held text (pattern, number of hits, what was read); a pattern with hits cannot be recorded unread. **0 further rows verified (26 before and after):**
  each of the 87 rows still has a part no held text states, or a carried conflict.
* New held-text support found (all quotations cut at raw offsets and re-read): Ward p.494 (Ellis and Cromwell of the 124th NY), Rice p.617 and p.620 (16th Michigan broken; Vincent died July 7 1863),
  Barnes p.603, Cormer (44th NY) p.630, Harrow p.419, Crawford p.654, Longstreet p.359, Early p.~471, Steuart p.511, Coons p.459, Garrard p.651, Hunt (Winslow's battery), Bane p.411, Birney p.483
  (Barnes withdrew about 300 yards), the Jerome dispatch headers (11.45 and 11.55 a.m.), Lee p.320 (Semmes died).
* Not done, named: batches 4 to 8; the 13 rows listed in the DEC (recorded parts all verified, row open); the `panels.mjs` hook; 17 `quote_failed` and 52 `unchecked` elements of old records (listed by
  `timeline_elements.jsonl`, not repaired); the copy-audit words in the shipped data (see the DEC). A mechanical cut by rule (clauses split at sentence marks and matched by word overlap) was
  prototyped and rejected: it split on abbreviations ("OR vol. 27") and could not tell place from unit, so it would have printed misleading parts.
* T1-025: see DEC-TLV-T1025 (neutral description, flagged for reviewer confirmation; its printed row is now cut into five verified parts with the trailing table text declared not claimed).

## Part 4: the T2 series (2026-12-20, same task family)
180 of the 248 T2 rows (the rest were cut in parts 1 to 3) are cut into atomic elements, in seven files `GOVERNANCE/timeline_decomposition/tlv-t2-1..7.jsonl`, written by hand from the tables
`decomp_t2_01a.py` to `decomp_t2_07d.py` and `build_t2.py` (which writes the lane name into each record, refuses record text that carries the legacy process words, and prints the merge rule's result per row).
Counts are in `decomp-summary-t2.json` (`decomp_summary_t2.py`): **180 rows cut, 1,031 elements: 209 verified, 313 partial, 280 gap, 137 conflict, 84 plausible-procedural (computed or design values), 8 contradicted;
the printed seed of all 180 rows is fully covered; 0 newly verified rows (26 verified before and after: T2-066, T2-112, T2-164, T2-206, T2-236 and T2-237 were verified before the cut and every one of their elements is verified).**
* Every element's quotation is cut from the held text at raw offsets (`tl_group_edit.cite` / `tl_cite_text.cite_text`) and re-read by the merge rule; every search record states what was read among its hits
  (a pattern with a hit cannot be recorded unread; a first pass of each table was run with the hits printed before the reading was written down).
* Rows that carry a source conflict carry it as selectable scenarios (ids of the correction record, none chosen). Where the cut found a value the record's scenario list does not hold, the element says so (T2-039: Howard's 'about 3 a.m.'
  at the cemetery gate is a fourth value; T2-056: Sykes p. 592 'about 8 a.m.' against Slocum's 5 a.m.; T2-071: Slocum p. 766 puts Lockwood's brigade with him early on Jul 2, against the printed 'July 3' of Lockwood's own report).
* New held-text support found and quoted: Buford p. 927 (the night of Jul 1 on the left, pickets almost to Fairfield; relieved by Sickles' corps on Jul 2), the Itinerary (Reserve, cavalry), Butterfield 12.50 and 12.55 p.m. and Pleasonton 1.45 p.m. on Buford's withdrawal,
  Howard p. 705 ('too late to leave it'), the Minutes of the council of Jul 2 (OR27-1 p. 73-74), Hancock p. 372 and Gillett (night ammunition), Greene p. 855-856 (works of logs, cord-wood, stones and earth; Kane, the 137th), Slocum p. 766 (Lockwood unassigned),
  Berdan p. 515-516 (two detachments), Stuart p. 697 ('just in time' at Hunterstown), Hampton (Cobb Legion, Phillips Legion, 2nd SC), Hart p. 887, McGilvery p. 881-882 (Bigelow ordered to hold at all hazards; four guns left), Milton p. 886, Chamberlain p. 622-626 (386 men, 358 guns, 400 and 25 prisoners, 15th and 47th Alabama),
  Hunt p. 236-238 (Wiedrich's and Ricketts's batteries, 1 a.m. and 4.30 a.m.), Geary and Slocum on the XII Corps night return, Maffett p. 372-373, Fisher p. 658.
* Two earlier-part statements were corrected on reading the text again: T2-095 had said Stuart's 'just in time' is not in his report (it is, p. 697), and T2-169 had no support for Bigelow's order to hold (McGilvery and Milton state it).
* Repair of the old locator-only citations: T2-004 (the quotation that failed at its stored offsets is re-cut with its two pieces), T2-241 to T2-244 (the four 'unchecked' elements: locator offsets only, no quotation) now rest on quotations re-cut at raw offsets
  (Hall p. 437, Curtis p. 450, Tyler p. 873, Hunt p. 237, Geary p. 828, Kane p. 847, Candy p. 836, Greene p. 857, Ewell p. 447, Rodes p. 556, Johnson p. 504, Lee p. 320, Ruger p. 780, Colgrove p. 813). The other 17 `quote_failed` and 48 `unchecked` elements belong to rows of the T1 and T3 series and are not touched here.
* Not done, named: the 13 rows of the earlier list whose recorded parts are all verified (T2-019, T2-038, T2-041, T2-136, T2-245 are cut here; the others are T1 and T3 rows); T2-235 has every element verified but its record is `partially_supported` with two scenarios (about midnight; the 22:00 ascent),
  so rule v4 keeps it open: it is a candidate for the reviewer (the two readings may be two events), no record was edited.
