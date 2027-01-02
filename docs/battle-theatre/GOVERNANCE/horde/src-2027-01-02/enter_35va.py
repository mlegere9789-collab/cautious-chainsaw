#!/usr/bin/env python3
"""DEC-SOURCES-5: the 35th Virginia Cavalry Battalion line from E. V. White's letter (Mosby 1908 p. 156).

The staged proposal SRC4-005 read 'My Command numbered 850' from the OCR text layer; the scan (PDF leaf 209, 300 dpi crop kept in ws-kit/digit-reads/cs-cav-0307.png) prints 250.
The line is therefore an `ocr_corrected` line with an image_read (DEC-OCR-DIGIT) and an entry in ws-kit/digit-scan-record.json. Idempotent.

    python3 -I docs/battle-theatre/GOVERNANCE/horde/src-2027-01-02/enter_35va.py
"""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_digitread as DR
import kit_evidence_qc12 as Q12

PDF = 'tmp/digits2/pdf/stuartscavalryi00singgoog.pdf'
PDF_SHA = 'f14571b2aacdb64c00368c539f5c8874bdb7dee4385252f9f0acbc1d81a66e11'
TXT = 'tmp/src-new2/stuartscavalryi00singgoog_djvu.txt'
TXT_SHA = '723d3e1cb7fc5e80cb43a995952f9f9cfdcbf1d79091f666e869bcb4c6ede410'
BOX = [150, 1440, 1450, 1640]
CROP = 'docs/battle-theatre/GOVERNANCE/horde/ws-kit/digit-reads/cs-cav-0307.png'
LID = 'cs-cav:0307'
SRC = {'type': 'source', 'id': 'cs-cav:0303', 'title': "Mosby, Stuart's Cavalry in the Gettysburg Campaign (Moffat, Yard & Co., New York, 1908; Google scan, archive.org stuartscavalryi00singgoog)",
       'class': 'period_or_later_history', 'local_path': TXT, 'sha256': TXT_SHA, 'url': 'https://archive.org/details/stuartscavalryi00singgoog', 'page_model': 'none', 'lead': False,
       'note': 'Text layer of the scan (DEC-ACQUIRE-CORS-1 route, 2 January 2027); the scan PDF (sha256 %s) holds no text layer of its own and was read by eye at PDF leaves 209 to 211 (printed pages 156 to 158; the leaf is the printed page plus 53). The text layer misreads digits.' % PDF_SHA}


def main():
    sys.path.insert(0, HERE)
    src = K.get_source('cs-cav:0303', {'cs-cav:0303': SRC})
    ocr, q = 'My Command numbered 850.', 'My Command numbered 250.'
    hits = src.locate(ocr)
    assert len(hits) == 1, hits
    off = hits[0]['start']
    a1, a2 = 'Mt Deab Combade: According to promise I will give you for the', 'E. V. Whtte (Signed).'
    anchors = [{'text': a, 'offset': src.locate(a)[0]['start']} for a in (a1, a2)]
    pg = DR.render_gray(os.path.join(ROOT, PDF), 209, 300)
    crop = pg.crop(tuple(BOX)).convert('L')
    cp = os.path.join(ROOT, CROP)
    os.makedirs(os.path.dirname(cp), exist_ok=True)
    crop.save(cp)
    csha = K.sha256_file(cp)
    changes = [{'ocr': '850.', 'printed': '250.'}]
    line = {'type': 'evidence', 'id': LID, 'unit_id': 'cs-2c-early-35vacavalrybn', 'field': 'strength',
            'value': {'low': 250, 'high': 250, 'men': 'not_stated', 'scope': "E. V. White's command on the advance to Gettysburg with the greater part of Colonel French's command under him (his letter of 17 April 1906)", 'text_figure': 'My Command numbered 250'},
            'basis': 'estimate_in_report', 'tier': 'inferred', 'as_of': '1863-06-26/1863-06-30', 'source_id': 'cs-cav:0303', 'report_id': None, 'printed_page': 156, 'offset': off, 'quote': q,
            'quote_mode': 'ocr_corrected', 'image': {'pdf_page': 209, 'dpi': 300},
            'image_read': {'pdf_page': 209, 'dpi': 300, 'pdf': PDF, 'pdf_sha256': PDF_SHA, 'crop': {'file': CROP, 'sha256': csha, 'box': BOX}, 'ocr_reading': ocr, 'printed_reading': q, 'changes': changes},
            'distinct_basis': "A different date and scope from cs-cav:0296 (about 200, SHSP 5 p. 166, 1 to 3 July): this figure is White's recollection of 1906 for the force he led to Gettysburg when Early's division arrived, before the march to Hanover Junction and York, and it includes the greater part of Colonel French's command placed under him.",
            'note': "Lt. Col. E. V. White (35th Virginia Cavalry Battalion), letter to John H. Alexander of 17 April 1906 printed in Mosby, Stuart's Cavalry in the Gettysburg Campaign (1908) p. 156 and signed on p. 158: 'Colonel French, with a small portion of his Command was put on detached service; and the greater portion of his Command was placed under me' and 'My Command numbered 250.' The text layer prints 850; the scan (PDF leaf 209, 300 dpi crop kept) prints 250, so the line is an ocr_corrected digit reading; the staged proposal SRC4-005 of the source search of 2 January 2027 carried the OCR figure 850, which the scan does not bear. The letter prints no day: the passage places the figure at the arrival near Gettysburg (he saw 700 to 900 of the enemy, captured 170) and before the march to Hanover Junction and York, so the as_of range 26 to 30 June is read from the order of the events, not printed. The scope is not the battalion alone (the greater part of French's command was under him): a marked alternative beside the estimate of about 200 for 1 to 3 July (cs-cav:0296), not a replacement, and not a figure for 1 to 3 July.",
            'anchor': anchors}
    path = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', 'cs-cav.jsonl')
    have = {json.loads(l)['id'] for l in open(path, encoding='utf-8') if l.strip().startswith('{')}
    with open(path, 'a', encoding='utf-8', newline='') as f:
        for o in (SRC, line):
            if o['id'] not in have:
                f.write(json.dumps(o, ensure_ascii=False) + '\n')
    rp = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'digit-scan-record.json')
    d = json.load(open(rp, encoding='utf-8'))
    d['lines'][LID] = {'sha': Q12.quote_sha(q), 'page': 156, 'source_id': 'cs-cav:0303', 'pdf_page': 209, 'dpi': 300, 'reading': 'visual', 'verdict': 'corrected', 'numbers': ['250'], 'corrections': changes,
                       'crop_sha256': csha, 'crop_file': CROP,
                       'method': "read by eye on a 300 dpi render of the scanned page (pdf page 209 of stuartscavalryi00singgoog.pdf, printed p. 156; crop kept in digit-reads) and on a 400 dpi zoom: the page prints '250' where the text layer prints '850'; DEC-OCR-DIGIT, DEC-SOURCES-5"}
    with open(rp, 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('ok', off, csha)


main()
