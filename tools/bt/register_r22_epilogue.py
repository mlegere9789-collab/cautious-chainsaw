#!/usr/bin/env python3 -I
"""Register entries of DEC-R22-EPILOGUE-IMPL-1 (idempotent): applies GOVERNANCE/horde/r22-2027-01-02/eg-proposed.md.

    python3 -I tools/bt/register_r22_epilogue.py            writes the five shards register/proposed/r22-2027/r22-2027-eg-0{1..5}.md, turns them into entries through
                                                            tools/bt/register_from_proposed.py (ids continue the EG-NNNN series), and appends a dated note to the ten entries the proposal narrows
    python3 -I tools/bt/register_r22_epilogue.py --check    exit 1 when a shard, an entry or a note is not what this tool writes now

Nothing is closed: every entry the proposal narrows stays open (a note says what now stands on a non-lead source and what does not), and no tier is promoted. The ten conflict scenarios are in
GOVERNANCE/conflicts/epilogue-scenarios.json (written by tools/bt/build_epilogue_scene.py), not in conflict_register.json, which is the 47 conflicts of PDF B.2.5 (check_governance.py requires 47)."""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
SH = os.path.join(REG, 'proposed', 'r22-2027')
DATE = '2027-01-02'
MARK = '[DEC-R22-EPILOGUE-IMPL-1]'
sys.path.insert(0, os.path.dirname(__file__))
OWNER_Q = 'none to keep working; the owner may supply the sources named, or decide the defaults (Law cl. 6)'

NEW = [
    dict(id='r22-2027-eg-01', title='Crowd and civilian dress of 19 November 1863 (evidence missing)', cat='evidence missing',
         desc='No held text describes what the crowd, the widows or the boys wore (F-12 of the evidence ledger); no count of the crowd exists, only estimates (F-11); the composition by kind is not given. The plan names soldiers, civilians, widows, boys, six governors and reporters (B.12.3 S-087), all from leads.',
         why='No dated fashion plates or museum catalogue of 1863 is held; the only dress text of 19 November in the library is the prescribed dress of the marshals (EV-30).',
         searched='evidence.json F-11 and F-12 (regular expressions over the eight held texts, per-file hits in the ledger); the marshals circular (EV-30) is the one hit.',
         subst='Period-correct dress classes (frock or sack coat, bonnet and shawl, black for widows, a jacket and cap for boys, a dark blue coat for soldiers), named in the product; the composition of the unnamed remainder by procedural shares (52, 22, 10, 6 and 10 per cent) that are parameters of the drawing, not counts; named groups (50 wounded, 120 cavalry, 250 and 100 Odd Fellows) by their own documented figures.',
         recon='Every group carries its class and the marker "RECONSTRUCTED, not documented"; the crowd is drawn one figure to a person up to the chosen figure (15,000, 20,000 or 40,000), never capped.',
         tier='plausible-procedural', competing='crowd figure: 15,000 (NPS Handbook 9, photograph) / at least 20,000 at the stand and 20,000 to 40,000 in the town (1863 Adams Sentinel)',
         marking='Each group card and the panel of the scene say RECONSTRUCTED, not documented, with the class and this entry.', impact='The whole epilogue crowd.', rec='Acquire dated fashion plates or a museum catalogue; replace the classes and the shares when a held source gives them.'),
    dict(id='r22-2027-eg-02', title='Photographs of the dedication are not held as pixels (evidence missing)', cat='evidence missing',
         desc='Gate Q28 requires a photo-match against the 1863 photographs. NPS Handbook 9 names the Bachrach close-up of the rostrum (EV-12); no image of it, of the procession photographs or of the portraits of Lincoln of November 1863 is in the library.',
         why='Acquisition is a permission and licence question that belongs to the owner (Law cl. 2); the library status records the web hosts as not restorable.',
         searched='library/status.json and the held texts (EV-12 is the only statement that the photograph exists).',
         subst='The platform, the crowd and the figure of Lincoln are drawn as reconstructions and say so; no photo-match is claimed.',
         recon='The platform is a raised deck of procedural size; the audience is drawn one figure to a person.',
         tier='plausible-procedural', competing='-', marking='The panel states that no photograph is held and that Q28 photo-match is not run.', impact='Q28 photo-match; the look of the platform and of Lincoln.', rec='Owner: supply or approve a route to the photographs; then compare.'),
    dict(id='r22-2027-eg-03', title="Lincoln's likeness, height, gait, clothing and voice (evidence missing)", cat='evidence missing',
         desc="No held text states what Lincoln wore on 19 November (F-02), his height, gait or voice (F-08), where he sat or who sat beside him (F-10); the photographs are not held (r22-2027-eg-02). The programme and the printings of the remarks document that he spoke.",
         why='The plan names the 1863 photographs as the likeness reference under the commander rule (B.4/B.5); none is held. A synthesized voice, labeled as such, is an owner act on the voice source.',
         searched='evidence.json F-02, F-08, F-10 (per-file hits: only the marshals circular and clothier advertisements).',
         subst='A stand-in figure of the generic civilian class (dark coat, trousers, plain hat) marked "Lincoln\'s clothing not established"; the commonly cited costume is not used until two sources are read; no voice is produced.',
         recon='Lincoln appears on the platform at the time of the remarks, as a marked plausible-procedural figure; the words shown are the printing the viewer chooses.',
         tier='plausible-procedural', competing='-', marking='The figure and the card say that likeness, height, gait, clothing and voice are not established.', impact='The central figure of the epilogue.', rec='Owner: the voice source and the likeness source (photographs and licences).'),
    dict(id='r22-2027-eg-04', title='Reporter texts of 19 November (Hale, Associated Press, Philadelphia Press) are not held (evidence missing)', cat='evidence missing',
         desc='The plan names Hale, the Associated Press and the Philadelphia Press as primary targets (F-03). The 1863 Adams Sentinel and Gettysburg Compiler, which print the remarks and the scene, are held (EV-21, EV-32).',
         why='The pages are not restorable here (library status); no bot-block circumvention.',
         searched='evidence.json F-03.',
         subst='The three printings of the official text (Everett 1864, Bartlett 1874, NPS 1962) are selectable; the 1863 Sentinel printing is registered and becomes selectable when its page image is transcribed.',
         recon='The PDF recommendation (the text reporters printed on the day) stays PENDING OWNER.',
         tier='documented', competing='address wording: Everett 1864 = Bartlett 1874; NPS 1962 differs in 17 word-level places (the ledger counts 18)', marking='The selector lists every printing with its source and page; none is chosen.', impact='The wording shown.', rec='Owner: supply or approve a route to the reporters texts.'),
    dict(id='r22-2027-eg-05', title='Page-image read of the 1863 newspapers and of the Saunders plate (method gap)', cat='method gap',
         desc='The text layers of the 1863 Adams Sentinel and Gettysburg Compiler interleave columns and garble digits (EV-09, EV-11, EV-29); numbers and names taken from them (120 cavalry, 250 and 100 Odd Fellows, the marching list, the table of interments, the governors present) need the leaf read before they enter data as more than OCR-noisy. The Saunders plan is a printed plate.',
         why='A text layer is not a page image (Law cl. 4; the same step owed in DEC-SOURCES-4).',
         searched='evidence.json: ocr_quality noisy on EV-09 to EV-11, EV-13, EV-14, EV-16, EV-21 to EV-24, EV-28, EV-29, EV-32, EV-34. Page-image reads of 2027-01-02 (GOVERNANCE/horde/r22-2027-01-02/page-image-reads.json, PR-01 to PR-34, crops in page-reads/): the four scans (archive.org items adams-sentinel-1863-11-17, adams-sentinel-1863-11-24, gettysburg-compiler-1863-11-16, gettysburg-compiler-1863-11-23) came by the /cors/ route of DEC-ACQUIRE-CORS-1 without a refusal; Bartlett was already held.',
         subst='Read on the page images (DEC-R22-EPILOGUE-PAGEREAD-1), leaf, box and 300 dpi crop per use: 120 (20th Pennsylvania Cavalry), 250 and 100 (Odd Fellows), about fifty wounded, at least twenty thousand, from twenty to forty thousand, the weather, the stand, the cordon, the applause marks, Stockton\'s office, the hymn\'s author ("B. B.", the text layer\'s "C. B." is a misreading), the reburial pace, the kit advertisements and the marshals\' circular are confirmed or corrected. Still owed, carried with image_checked false or as a gap: the governors present, the church sequence (EV-22), the serenades (EV-23, EV-24), the dirge order (EV-15), the third quotation of EV-30 and the fourth of EV-32, the State lines of the interments table (the printed lines and the printed subtotal disagree), the whole text of the Sentinel\'s remarks, the Saunders plate (S-082, not drawn).',
         recon='-', tier='inferred', competing='-', marking='A group whose figure was read says "page image read, PR-nn"; what is still owed says so (image_checked false, or the gap named).', impact='The counts of the named groups; the layout of the plots.', rec='A reader looks at the remaining leaves (governors present, church sequence, serenades, dirge order, the Sentinel\'s remarks) and at the Saunders plate; the owner decides whether the withdrawn "C. B. French" option is removed.'),
]

UPDATES = {
    'EG-0022': 'Wording now has three non-lead printings (Everett 1864 p. 84 = Bartlett 1874 p. 59 word for word; NPS Handbook 9, 1962, pp. 41-42, differs in 17 word-level places) and the 1863 Adams Sentinel with [Applause] marks (EV-18 to EV-21); weather: "an unclouded sky" at dawn and hills "dimly seen through the November mists" (EV-14, EV-32); platform "in the centre" of the grounds (EV-13, OCR). Clothing, voice, seat, height, gait: searched, not found (F-02, F-08, F-10). Status stays open; Lincoln\'s clothing stays "not established" with the generic civilian fallback; the conflicts are scenarios in conflicts/epilogue-scenarios.json (EC-01 to EC-12), none chosen as default.',
    'EG-0120': 'The ten conflicts of the proposal (arrival, lodging, start, dirge order, platform, weather, reaction, crowd, address wording, hymn initials and Stockton\'s office) are carried as scenario sets, with a count of twelve because the reburial count is a set of its own and the last proposal is two independent choices (conflicts/epilogue-scenarios.json EC-01 to EC-12, app/data/epilogue-scene.json). They are kept beside conflict_register.json (the 47 of PDF B.2.5; check_governance.py requires 47) and not inside it. Every option has default false; the PDF defaults stay PENDING OWNER. Status stays open until the owner logs defaults.',
    'EG-0127': 'Narrowed: E-005 (EV-06, a plan: the military form in line to salute the President), E-008 (EV-02, EV-07, EV-32) and E-014 (EV-22) now have a non-lead source. Still open: E-002 (Harper house, 23:00; F-05), the hour of E-001 (F-01: "afternoon" in the official statement, "dusk" in NPS Handbook 9), McDougall, and the wording of Seward\'s remarks are printed in Everett 1864 (pp. 20-22) and Bartlett.',
    'EG-0900': 'Narrowed to the word count: "nearly 2 hours" (EV-05, NPS Handbook 9) and Lamon introducing Everett (EV-15, the 1863 Compiler) are supported; "13,607 words" is printed in no held source (F-04); the held printing measures 14,426 alphabetic tokens with running heads and notes, an upper bound, not a count of the oration.',
    'EG-0901': 'Narrowed to the duration, the reporters and the list of governors: applause marks (EV-21) and the printings (EV-18 to EV-20) are held; "under two minutes" is in no held source (F-04); the Sentinel list of governors is OCR-garbled (names partly legible: Seymour, Tod, Morton, Bradford, Curtin) and needs the page image (r22-2027-eg-05).',
    'EG-0917': 'Acres (about seventeen), price per acre (225, 200, 150, 135), the total ($2,475.87) and "until August" are in the Governor\'s message printed in the 1865 Indiana volume (EV-26): close for price and acres once the page image is checked; "late July" is the proposal, the purchase is August.',
    'EG-0918': 'Narrowed to the count on 19 November and the start date: 3,512 is the final total (EV-27, not the count of the day); "about sixty bodies daily" (Compiler of 16 November, EV-28); the Sentinel table of interments exists and its digits are garbled (EV-29). "1,258 by 19 November" is in no held source (F-06): in the scene it is the scenario "1,258" (lead only) and "none drawn".',
    'EG-0919': 'The range of estimates (15,000: EV-12; "at least twenty thousand" at the stand and "from twenty to forty thousand" in the town: EV-11) and the named groups (about fifty wounded from the York Hospital: EV-17; Odd Fellows of Gettysburg 250: EV-10 and Hanover 100: EV-09; the 20th Pennsylvania Cavalry 120: EV-09) are held. The crowd is drawn one figure to a person at the chosen figure, 15,000 to 40,000, never capped; the composition and dress stay plausible-procedural (r22-2027-eg-01).',
    'EG-0920': 'Unchanged: torchlight on the evening of 18 November is in no held text (F-13); not drawn.',
    'EG-0953': 'Narrowed: the marshals\' prescribed dress exists (EV-30, circular of 10 November); nothing held for the crowd or for Lincoln. The dress classes are in the product as plausible-procedural classes (r22-2027-eg-01, r22-2027-eg-03); the kit has no unit of November 1863 (see DEC-R22-EPILOGUE-IMPL-1 for the presence-status dependency).',
}


def shard(e):
    rows = [('ID', e['id']), ('Requirement IDs', 'R22, R14'), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']), ('Evidence searched', e['searched']),
            ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']), ('Competing values', e['competing']),
            ('Product marking', e['marking']), ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'),
            ('Owner decision requested', OWNER_Q), ('Agent recommendation', e['rec']), ('Status', 'open'), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % r for r in rows)


def note(eid, text):
    return '\n### %s: R22 epilogue implementation (decision: applied-narrowed) %s\n\nThe table above is unchanged and remains the entry text of record before this note. Evidence ids are those of horde/r22-2027-01-02/evidence.json (each quote re-found in its held text by verify_evidence.py). Nothing is closed by this note.\n\n- %s\n' % (DATE, MARK, text)


def main():
    check = '--check' in sys.argv; bad = []
    os.makedirs(SH, exist_ok=True)
    for e in NEW:
        p = os.path.join(SH, e['id'] + '.md'); s = shard(e)
        if check:
            if not os.path.exists(p) or open(p, encoding='utf-8').read() != s: bad.append(p)
        else: open(p, 'w', encoding='utf-8').write(s)
    for eid, text in UPDATES.items():
        p = os.path.join(REG, eid + '.md')
        if not os.path.exists(p): bad.append('missing ' + p); continue
        t = open(p, encoding='utf-8').read(); n = note(eid, text)
        if MARK in t:
            if check and n not in t: bad.append('note differs: ' + eid)
            continue
        if check: bad.append('note missing: ' + eid); continue
        if '\n## History' not in t: n = '\n## History\n' + n
        open(p, 'w', encoding='utf-8').write(t.rstrip('\n') + '\n' + n)
    if check:
        idx = json.load(open(os.path.join(G, 'register_index.json'), encoding='utf-8'))
        have = {e.get('proposed_id') for e in idx}
        for e in NEW:
            if e['id'] not in have: bad.append('no entry for ' + e['id'])
        print('check:', 'ok' if not bad else bad); sys.exit(1 if bad else 0)
    import glob as _glob, types, register_from_proposed as R
    # only this lane's shards: other lanes' pending proposals are integrated by their own tools (their ids would otherwise be assigned here and collide at merge)
    R.glob = types.SimpleNamespace(glob=lambda pat, recursive=False: sorted(_glob.glob(os.path.join(SH, '*.md'))))
    R.main()


if __name__ == '__main__':
    main()
