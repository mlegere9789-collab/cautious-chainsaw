# Owner decision request: tier statements that are not one of the four tiers (Q02.2, Q23.2) and tierless site data

From: workstream Q02-Q19-Q23 triage, 2026-12-04. Nothing was mapped or defaulted by Claude (PDF Law cl.4 and cl.6: no tier is invented, only the owner decides a reading).

## Free-text statements the product cannot read (Q02.2 `names no tier the product reads`, Q23.2)

| class | statement as stored | members |
|---|---|---|
| `env.ephemeris` | "computed (not measured); the clock is a project convention (...)" | 1 |
| `env.weather` | "estimates (Nese and Harding, Harrisburg observers ...)" | 1 |
| `structures.state_schedule` | "contested" | 1 |
| `kit.kit_specs` | "weak" and members with none stated | 5 (Q02.2), 8 (Q23.2) |

Question: which of documented / inferred / plausible-procedural / open gap does each statement stand for? A computed ephemeris is arguably a fourth kind (derived by a stated physical model); "contested" is a conflict, which the Law carries as selectable scenarios, not as a tier; "weak" is a source flag, not a tier.

## Classes with no tier at all (Q23.2 `none stated`, Q02.2 `no tier`)

`data.site_bookmarks` (528), `data.site_memorials` (521), `data.site_tour_stops` (16), `data.casualty_sources` (2): these are data of the main site's Monuments and walkthrough sections (which must not be broken) or of source ledgers. Question: do these classes carry tiers in the Battle Theatre at all (the monument positions and years are claims of the memorial ledgers `data.site_memorial_years`, which have claim ids), or are they navigation data that the gate census should classify as exempt (an exemption is void if a member carries a tier or source)? Either answer is the owner's; Claude changes no class registry entry for this.
