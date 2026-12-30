# EG-RX-07: Use windows of five field hospital sites with no printed time are bounds set by a rule

| Field | Content |
|---|---|
| ID | EG-RX-07 |
| Requirement IDs | R03, R12 |
| Category | evidence missing (hospital use window) |
| Description | H-12 (Hummelbaugh), H-16 (Leister), H-18 (other minor sites), H-19 (Daniel Lady) and H-21 (Rose, Slyder, Bushman barns) have no setup or closing window (or none of one end). Rule RX-HOSPITAL: A site whose setup or closing the plan does not print gets the envelope of the windows the plan does print: setup between the earliest setup start (30 June 1863, H-01) and the latest setup end of the field sites (4 July 1863, H-14 and H-22) unless the site has its own printed day; closing no earlier than the end of its setup window and no later than the closing of the general hospital at Camp Letterman (20 November 1863, H-23, where the plan prints "Closed Nov 20"); a corps site takes the closing of its corps record where the plan prints one (II Corps: 7 July, H-11). The window is a bound, not a time: the engine draws a use phase "within the window". |
| Why literal 100% is not possible or blocked | The medical sources held (Letterman 1866, the Medical and Surgical History, Chisolm) give no closing time for any single field site. |
| Evidence searched | Searched on 2026-12-30 (register/search_logs/EG-RX-07.json): the held Letterman text and the Medical and Surgical History for the closing of the Gettysburg field hospitals ("hospitals were broken up" is stated for other fields; for Gettysburg only that houses, barns and woods were used as hospitals after 5-6 July). |
| Autonomous substitute applied | Windows written into structures/hospitals.json with a `reconstruction` block (rule, tier plausible-procedural, basis); the sites draw a use phase within the window. |
| Strongest evidence-based reconstruction | The envelope rule. |
| Confidence tier | plausible-procedural |
| Competing values | - |
| Product marking | The `reconstruction` block on each window; the card says the phase is "within the window". |
| Visual and audio impact | The closing of these sites is bounded by months, not dated. |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | None; work continues. The rule is a delegated, reversible reading (DEC-RECON-EXISTENCE-1); the owner may replace it by a dated source or strike it. |
| Agent recommendation | - |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
