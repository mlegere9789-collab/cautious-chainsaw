# Source search of 2027-01-02 (lane src): new non-lead sources for the table-gap strengths and other gaps

Route: DEC-ACQUIRE-CORS-1 only (plain GET of archive.org `/cors/<id>/<id>_djvu.txt`, UA `library-research-client/1.0`, >= 2.3 s apart; catalogue `advancedsearch.php` 4 s apart). No 403, 429, challenge or captcha; no data host, mirror or proxy. Nothing under `app/src`, `app/data`, `kit/`, `history/`, `render/` was changed. Texts are under `tmp/src-new2/` (not committed; hashes in `acquired_2027-01-02.json`).

## Obtained
78 text layers (130 MB): 25 regimental and Gettysburg works (121st NY, 49th NY, 49th PA, 7th MA, 33rd MA, 2nd RI, 8th NY Cav, 3rd GA reunion 1875, 16th MS sketch 1866, Pennsylvania at Gettysburg vol. II 1904 edition, Pennsylvania 1913 report, Vanderslice x3, Mosby's Stuart's Cavalry 1908, Gregg 1907, Rawle 1884, Virginia memorial 1917, Illinois monuments 1892, 17th CT, 17th ME, 72nd PA, Beale roster fragment, Mulholland 1911, a Fox extract), 28 Southern Historical Society Papers volumes (archive ids in the manifest; volume or year read on the title leaf text where legible), 25 volumes of Confederate Veteran (1893-1923). Failed lookups: `01494987.3402.emory.edu` (Nichols, 61st Georgia: 302 to the 404 page, not followed, final), `confederateveter05conf` (404). Not downloaded because already held: Clark NC regiments (all five volumes), Harrison, Fox 1889, Maine/Michigan/Vermont/NJ/NY state volumes. Confederate Military History volumes not already held were not fetched (no per-regiment strengths expected; not searched for). Copyright works (Busey and Martin, Freeman) were not requested (DEC-SOURCES-1, -2).

## Search
Scripted, no network: `src_search.py` (designation hits + Gettysburg passages, 29 new texts), `src_search2.py` (233 table-gap units: 191 numbered regiments/battalions in figures AND words, and 42 Union batteries by ordinal + state + battery letter; 259 texts = held state/regimental volumes + all new), `src_search_wide.py` (700-character window, Gettysburg required; 53 Confederate Veteran and SHSP volumes), `brig_search.py` (36 gap brigades, 259 texts). Every hit was read. 213 + 47 + 33 hits: all but the entries below are another regiment of the same number, another campaign, a division or brigade figure, a roll or enrolment figure, or (Fox/Confederate Veteran) the 26th North Carolina's "over 800 men" printed under the wrong number.

## Hits (staged in `staged_proposals.json`, every quote re-found in its text layer)
| unit | gap | figure | source | proposed tier |
|---|---|---|---|---|
| PA E (Knap's Independent Battery E PA Light Artillery, us-12c-art-pae) | strength | 4 officers and 135 men (effective strength, AG letter 26 Jun 1888; "Strength at Gettysburg", AG letter 28 Jan 1890; monument text) | Pennsylvania at Gettysburg vol. II, 1914 ed. pp. 1061-62, 1049, about 1158 (HELD since earlier lanes, missed by the regiment-only searches) and 1904 ed. (NEW) pp. 945-46, 1151-52 | documented (official compilation; enter-lane may take inferred) |
| 11th MS (cs-3c-heth-davis-11ms) | strength | ten companies had 350 "in battle", besides field officers (2 present), 3 July | Confederate Veteran XXXI (1923), B. M'Farland, about pp. 258-260 (NEW) | inferred |
| 14th VA Cav (cs-cav-jenkins-14va) | strength | "about 1,100 men" in May 1863 (recollection, at formation; high) | Confederate Veteran XXXI p. 409 (NEW) | inferred, as a marked alternative |
| 14th VA Cav | arms | pistols, sabers, a short Enfield rifle per man (one company, June 1863) | same | inferred |
| 35th VA Cav Bn (not a table gap; field inferred at 200) | alternative | "My Command numbered 850" (E. V. White, 1906; scope includes part of French's command) | Mosby 1908 p. 156 (NEW) | inferred alternative |

So at most **3 of 359 table-gap strengths** (PA E, 11th MS, 14th VA Cav) can close, none above tier inferred except PA E. The ~195 Q01 table-gap strengths otherwise stay open and marked. The PA E line needs the page-image read of the 1914/1904 leaves (page numbers here come from the OCR running heads).

## Negative, recorded (read in full or by scripted search)
- 84th PA: the 1914 volume prints "Strength at Gettysburg. (The regiment was employed in guarding trains and was not engaged)"; 61st PA: no Gettysburg figure. 49th PA history: "Effective men engaged" is Spotsylvania 1864. 121st NY, 49th NY, 7th MA, 33rd MA, 2nd RI, 8th NY Cav, 17th CT, 3rd GA reunion, 16th MS sketch: no strength at Gettysburg (33rd MA "about 500 able for duty" is 1864-65). Vanderslice x3: only "55th North Carolina, a large regiment". Mosby 1908, all 28 SHSP volumes, the other 24 Confederate Veteran volumes: nothing for a gap regiment at Gettysburg.
- 42 Union batteries: the state volumes give no strength except PA E.
- Brigades (36): only collective figures (Jenkins 3,200 (Schuricht, SHSP 24 p. 339-340, already a conflict unit), 6,000 for four cavalry brigades, Davis's brigade losses); no brigade strength for a gap brigade.
- Arms and dress: the new regimental histories give no arms or dress for a gap unit at the date (121st NY and 2nd RI mention Spencer rifles of 1864; 8th NY Cav "sabers and old condemned Hall's carbines" are late 1861).
- 17th ME "350 rifles, 20 officers" and 72nd PA "360 engaged" are printed but those units are not gaps.

## Not done
Batteries of the Confederates (names by captain, no designation to search), OR-style regimental strengths not in print, copyright works (Busey and Martin), scanned images of every hit (the hits are text-layer; page-image reading by the ledger reader is the next step before an evidence line is entered).
