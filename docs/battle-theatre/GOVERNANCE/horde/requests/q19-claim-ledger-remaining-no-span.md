# Q19.7 claim ledger: what remains (built by tools/bt/build_claim_ledger.py)

GOVERNANCE/claim_ledger.json: 13,498 claims (kit evidence, timeline sub-claims, conflict support, position ledgers), 11,607 with a re-found span, 1,891 `no-span` (counted in `meta.no_span_by_reason`, never dropped).

Owed from other workstreams (not invented here):
- 982 timeline sub-claims cite no citation (unsupported in the correction record): quote and source owed from the timeline shards.
- 151 conflict supports name source ids that are in no registry (chapter-level ids such as JCCW-1865-C012, FREEMAN-RELEE-V3-C005): registry/manifest entries owed (kit/evidence/sources.json is a QC-read file, not edited).
- 135 conflict quotes are not re-found verbatim in the stored text (possible OCR variants): re-read owed; no quote_mode is declared so no OCR alignment was applied.
- 132 kit evidence lines and 134 position claims record no quote.
- 581 kit spans are `ocr_aligned` (quote_mode ocr_corrected): the span is the stored OCR text, the corrected reading is carried as `corrected_quote`.
- Not yet read as inputs: register entries, rosters, troop maps, day positions, vegetation and memorial claims, evidence_corrections. The 586 claims without a span in Q19.7 `claims-have-spans` belong to these classes (e.g. `$.approach[n]`) and are unchanged.
- `independence_group` is a source-id grouping, not a finding of independence (Q19.3 needs the Source Manifest relation).
