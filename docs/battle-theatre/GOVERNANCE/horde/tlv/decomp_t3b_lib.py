"""T3 series, second lane (rows T3-103 to T3-171): helpers on top of decomp_t3_lib. `dup()` declares the plan's column listing of a row (the first copy of a row whose text is
printed twice, once as columns and once as running text) not claimed; the running text is cut into elements."""
import decomp_t3_lib
from decomp_lib import R, SEED

DOC, INF, X, SUP, PART, CONF, PROC = 'documented', 'inferred', 'unsupported', 'supported', 'partial', 'conflict', 'plausible-procedural'
MEM = 'Tier 3: account written years later (one witness, carried at inferred)'
EPH = 'computed with the project ephemeris, not independently checked against a table'
DUPWHY = "the plan's column listing of this row (time, place, units, action, tier, note, tags), printed again in full in the running text that the elements claim"


def _dup(self):
    txt = self.seed['text_raw']
    first = txt.split(' | ')[0].strip()
    k = txt.find(first, len(first))
    if k < 0:
        raise ValueError('%s: no second copy found' % self.id)
    chunk = txt[:k].strip()
    if chunk.endswith('|'):
        chunk = chunk[:-1].strip()
    self.notclaimed(chunk, DUPWHY)
    self.notclaimed(self.seed['tier'], "the plan's own tier mark of the running text (audited separately)")
    if len(self.nc) > 1 and self.nc[1]['why'].startswith("the plan's source tags"):
        self.notclaimed(self.nc[1]['span'], "the plan's source tags of the running text: leads the plan names, not citations")
    return self


def _from(self, marker, why):
    """Declare the seed text from `marker` to its end not claimed (the plan prints the entries of other rows after this one)."""
    txt = self.seed['text_raw']
    k = txt.find(marker)
    if k < 0:
        raise ValueError('%s: marker %r not in the seed' % (self.id, marker))
    self.notclaimed(txt[k:].strip(), why)
    return self


R.dup = _dup
R.nc_from = _from
