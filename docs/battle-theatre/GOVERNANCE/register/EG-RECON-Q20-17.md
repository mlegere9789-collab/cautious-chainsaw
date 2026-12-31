# EG-RECON-Q20-17: Strengths of three headquarters companies that have no figure of any ancestor: the Oneida Cavalry (one held return row), the 6th Pennsylvania Cos E and I and the Regular detachments (reconstructed from that row)

| Field | Content |
|---|---|
| ID | EG-RECON-Q20-17 |
| Requirement IDs | R01, R04 |
| Category | evidence missing (strength of a headquarters company) |
| Description | The organization table prints the Oneida Cavalry under the heading "Guards and orderlies" of the general headquarters; the Abstract from returns of the Army of the Potomac for 30 June (OR27-1-R008 p. 151) prints a row "Guards and orderlies (Ingalls)": 2 officers and 47 men present for duty, 57 present in all (read from the scan, pdf page 175, at 300 and 500 dpi). The general headquarters is not a figured formation of the layer, so the three companies of the headquarters and of the provost-marshal-general's command had no strength to draw. |
| Why literal 100% is not possible or blocked | No return prints the 6th Pennsylvania companies or the Regular detachments: the provost-guard row (84 officers, 1,445 men, 1,787 present) is the total of a command that holds units the roster does not draw. |
| Evidence searched | OR27-1-R008 p. 151 on the scan (the rows of the block of 30 June); tools/bt/or27_find.py for the three designations (no row of a return names them); the kit evidence lines of army-hq (army-hq:0231 to 0235 hold the provost-guard and Signal Corps rows only). |
| Autonomous substitute applied | A reconstructed strength each (app/data/reconstructions.json `strengths`, adopted by app/src/history/real.mjs in the branch of a reconstructed range): the Oneida Cavalry 49 to 57 (the row; the identification of the row with the unit rests on the heading and is inferred, which is why the figure is marked a reconstruction); the 6th Pennsylvania Cos E and I 98 to 114 (the row twice, the table prints two companies); the Regular detachments 4 to 228 (one man per regiment named as a floor, the row once for each of the four regiments as the ceiling). The layer draws the top of each range. Each stays below the 1,787 of the provost-guard row. The row is not yet a line of the kit evidence or of the verified table: adding it there needs tools/bt/kit_verified.py build, which this lane was not allowed to run; when it is added the figure of the Oneida Cavalry moves from this file to the table and this entry is updated. |
| Strongest evidence-based reconstruction | The one held return of a headquarters guard company of cavalry stands for the companies of the same kind; the number of companies and detachments is the table's own. For the detachments, that a detachment is not larger than the one held company is the builder's assumption, marked. |
| Confidence tier | plausible-procedural |
| Competing values | The four companies parented by figured corps (Randolph's, 1st Indiana, 17th Pennsylvania, 1st Ohio Co C) keep the procedural share of the corps figure (244 to 280 men each, the same method as the escort companies that were already drawn); the one held return of a company of the kind (57 present) is far below those shares. Applying the row to all ten escort companies would change the figure of the three already drawn peers and is not done here. |
| Product marking | The card says RECONSTRUCTED, not documented, names the row and the arithmetic, and states the tier. |
| Visual and audio impact | Three units gain a drawn figure (57, 114 and 228 figures). |
| Review status | internal review only (DEC-006: no public review label) |
| Owner decision requested | none (work continues); the owner may veto a reconstruction or supply a text that replaces it |
| Agent recommendation | Add the row of the abstract to the kit evidence and the verified table at the next kit_verified build; then consider applying it to the escort companies whose figure is a corps share. |
| Status | open |
| Owner decision and date | (filled only from the Decision Log) |
