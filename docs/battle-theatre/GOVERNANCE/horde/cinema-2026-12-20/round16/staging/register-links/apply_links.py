#!/usr/bin/env python3
"""R16-2 (gate Q23.8 `open-gaps-no-usable-register-entry`): the register link of every open-gap datum, as ONE staged bundle (KEYED: run it only in the coordinator's frozen commit, through freeze_apply.py step 6b).

    python3 -I apply_links.py [--root DIR]            DRY RUN (default): says what each part would write; nothing is written
    python3 -I apply_links.py [--root DIR] --apply    writes it; stops at the first part that fails

Parts, in this order (each is idempotent: a second run says ALREADY / current):
  1 code.diff        the builders and the history layer write the link, the gate adapter passes it through (a unified diff, applied with `patch`; a diff already in place is detected by a dry run of the reverse):
                       app/src/history/{real,strength,kit}.mjs (strength, guns and kit-item blocks carry `register`), tools/bt/gates/q02_layer.mjs (the adapter copies `register` of strength, guns and kit items),
                       tools/bt/build_conflict_defaults.mjs (CONFLICT_REGISTER), tools/bt/{build_kit_data,kit_register}.py (new), tools/bt/build_weather_timeline.py, tools/bt/build_structures.py,
                       tools/bt/structures_data_other.py, tools/bt/vegetation/build_vegetation.py, app/tools/build-structures3d.mjs, and the new tool tools/bt/register_data16.py
  2 register         tools/bt/register_data16.py: register/EG-D16-*.md, EG-VEG-G01..G25.md, register_index.json (+47 records), register/search_logs/EG-D16-04.json
  3 data in place    files whose generator no longer reproduces them (the freeze edits them, or the committed file differs from the generator's text in one string): each is read, edited and written back in its own
                     form, after a check that it serialises back to itself byte for byte:
                       environment/weather_timeline.json (3 members), structures/structures.json (4), structures/hospitals.json (2), app/data/vegetation.json (`ws-world-veg-Gnn` -> `EG-VEG-Gnn`, 25),
                       history/positions/positions_{A,B,C,D}.jsonl (63 rows)
  4 generated        app/data/conflict-defaults.json (build_conflict_defaults.mjs), kit/kit_specs.json (build_kit_data.py)
After it, freeze_apply.py step 7 rebuilds the derived files (build-claim-placement.mjs rewrites the hashes of the ledgers; build-structures3d.mjs the points with their `register`).
Exit 0 when every part is applicable or already applied."""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LINK = {'A': 'EG-D16-05', 'B': 'EG-D16-06', 'C': 'EG-D16-07', 'D': 'EG-D16-08'}
WEATHER = {('cloud_readings', 2): ['EG-0257'], ('conflicts_carried_as_ranges', 'CF-WIND-SPEED'): ['EG-FX-G09', 'EG-0257'], ('conflicts_carried_as_ranges', 'CF-JUL2-CLOUD-2PM'): ['EG-0257']}
STRUCT = {'E-17': ['EG-0078'], 'E-18': ['EG-0079'], 'bld-henry-culp-farm': ['EG-D16-11'], 'bld-poorhouse-christ-lutheran-wills': ['EG-D16-11']}
HOSP_ROLE = {'Stretcher-bearer methods, bandsmen, blankets as litters, wheelbarrows, hospital stewards, 1863 training': ['EG-ANIM-11']}
HOSP_BEH = {'Burial details bury dead; horse carcasses burned with kerosene': ['EG-D16-10']}


def p(root, *a):
    return os.path.join(root, *a)


def detect(raw):
    """The form of a JSON text: (indent, ensure_ascii, newline, final newline) that serialises the parsed value back to the same bytes, or None."""
    doc = json.loads(raw)
    for ind in (1, 2):
        for ea in (False, True):
            for nl in ('\r\n', '\n'):
                for fin in (False, True):
                    s = json.dumps(doc, indent=ind, ensure_ascii=ea).replace('\n', nl) + (nl if fin else '')
                    if s == raw:
                        return (ind, ea, nl, fin)
    return None


def dump(doc, form):
    ind, ea, nl, fin = form
    return json.dumps(doc, indent=ind, ensure_ascii=ea).replace('\n', nl) + (nl if fin else '')


class Run:
    def __init__(self, root, apply):
        self.root, self.apply, self.bad = root, apply, []

    def say(self, s):
        print('   ' + s)

    def fail(self, s):
        self.bad.append(s)
        print('   FAILED: ' + s)

    # ------------------------------------------------------------------------------------------------------------------------------------ 1 code
    def code(self):
        diff = os.path.join(HERE, 'code.diff')
        base = ['patch', '-p1', '-N', '-s', '--no-backup-if-mismatch', '-r', os.devnull, '-d', self.root, '-i', diff]
        fwd = subprocess.run(base + ['--dry-run'], capture_output=True, text=True)
        if fwd.returncode == 0:
            if self.apply:
                r = subprocess.run(base, capture_output=True, text=True)
                if r.returncode:
                    return self.fail('patch: ' + (r.stdout + r.stderr)[-300:])
                self.say('APPLIED code.diff')
            else:
                self.say('would apply code.diff')
            return
        rev = subprocess.run(['patch', '-p1', '-R', '-s', '--dry-run', '-d', self.root, '-i', diff], capture_output=True, text=True)
        if rev.returncode == 0:
            return self.say('ALREADY code.diff')
        self.fail('code.diff neither applies nor is in place: ' + (fwd.stdout + fwd.stderr)[-300:])

    # ------------------------------------------------------------------------------------------------------------------------------------ 2 register
    def register(self):
        tool = p(self.root, 'tools', 'bt', 'register_data16.py')
        if not os.path.exists(tool):
            if self.apply:
                return self.fail('tools/bt/register_data16.py is not there (part 1 first)')
            return self.say('would run tools/bt/register_data16.py (after part 1 has put it in place)')
        r = subprocess.run([sys.executable, '-I', tool, '--root', self.root] + ([] if self.apply else ['--check']), capture_output=True, text=True)
        self.say((r.stdout + r.stderr).strip()[:300] if r.returncode in (0, 1) else 'FAILED ' + (r.stdout + r.stderr)[-300:])
        if r.returncode not in (0, 1):
            self.bad.append('register_data16')

    # ------------------------------------------------------------------------------------------------------------------------------------ 3 data in place
    def _json_edit(self, rel, edit, label):
        path = p(self.root, *rel.split('/'))
        raw = open(path, 'rb').read().decode('utf-8')
        form = detect(raw)
        if form is None:
            return self.fail('%s does not serialise back to itself (indent 1 or 2, CRLF or LF): the script would rewrite other lines' % rel)
        doc = json.loads(raw)
        n_new, n_all = edit(doc)
        out = dump(doc, form)
        if out == raw:
            return self.say('ALREADY %s: %s (%d)' % (rel, label, n_all))
        if self.apply:
            open(path, 'wb').write(out.encode('utf-8'))
        self.say('%s %s: %s (%d new of %d)' % ('WROTE' if self.apply else 'would write', rel, label, n_new, n_all))

    def data(self):
        def weather(doc):
            new = n = 0
            for (k, key), reg in WEATHER.items():
                row = doc[k][key] if isinstance(key, int) else [x for x in doc[k] if x.get('id') == key][0]
                if not str(row.get('tier', '')).startswith('open gap'):
                    raise SystemExit('weather %s %s is not an open gap' % (k, key))
                n += 1
                if row.get('register') != reg:
                    row['register'] = reg
                    new += 1
            return new, n
        self._json_edit('docs/battle-theatre/environment/weather_timeline.json', weather, 'register on the open-gap cloud reading and the two conflicts')

        def structs(doc):
            new = n = 0
            for s in doc['structures']:
                if s.get('tier') == 'open_gap':
                    if s['id'] not in STRUCT:
                        raise SystemExit('open-gap record %s has no entry in STRUCT' % s['id'])
                    n += 1
                    if s.get('register') != STRUCT[s['id']]:
                        s['register'] = STRUCT[s['id']]
                        new += 1
            return new, n
        self._json_edit('docs/battle-theatre/structures/structures.json', structs, 'register on the open-gap records')

        def hosp(doc):
            new = n = 0
            for key, tbl, name in (('letterman_roles', HOSP_ROLE, 'role'), ('casualty_behaviours', HOSP_BEH, 'behaviour')):
                for r in doc[key]:
                    if str(r.get('tier', '')).startswith('open gap') or 'open gap' in str(r.get('tier', '')):
                        if r[name] not in tbl:
                            raise SystemExit('open-gap row %r of %s has no entry' % (r[name], key))
                        n += 1
                        if r.get('register') != tbl[r[name]]:
                            r['register'] = tbl[r[name]]
                            new += 1
            return new, n
        self._json_edit('docs/battle-theatre/structures/hospitals.json', hosp, 'register on the two open-gap rows')

        # vegetation.json is one line of compact JSON: a text substitution of the 25 ids is exactly the change
        path = p(self.root, 'docs', 'battle-theatre', 'app', 'data', 'vegetation.json')
        t = open(path, 'rb').read().decode('utf-8')
        n_old = len(re.findall(r'"register":"ws-world-veg-G\d\d"', t))
        n_new = len(re.findall(r'"register":"EG-VEG-G\d\d"', t))
        if n_old:
            if self.apply:
                open(path, 'wb').write(re.sub(r'"register":"ws-world-veg-(G\d\d)"', r'"register":"EG-VEG-\1"', t).encode('utf-8'))
            self.say('%s app/data/vegetation.json: %d gap register ids ws-world-veg-Gnn -> EG-VEG-Gnn' % ('WROTE' if self.apply else 'would write', n_old))
        else:
            self.say('ALREADY app/data/vegetation.json: %d ids EG-VEG-Gnn' % n_new)

        # the position ledgers: one JSON object per line, written as json.dumps(ensure_ascii=False); the open-gap rows get `register` last
        for k, reg in LINK.items():
            path = p(self.root, 'docs', 'battle-theatre', 'history', 'positions', 'positions_%s.jsonl' % k)
            raw = open(path, 'rb').read().decode('utf-8')
            lines = raw.split('\n')
            out, new, n = [], 0, 0
            for line in lines:
                if not line.strip():
                    out.append(line)
                    continue
                d = json.loads(line)
                if json.dumps(d, ensure_ascii=False) != line:
                    return self.fail('positions_%s.jsonl: a line does not serialise back to itself' % k)
                if d.get('tier') == 'open gap':
                    n += 1
                    if d.get('register') != [reg]:
                        d['register'] = [reg]
                        new += 1
                        line = json.dumps(d, ensure_ascii=False)
                out.append(line)
            if new:
                if self.apply:
                    open(path, 'wb').write('\n'.join(out).encode('utf-8'))
                self.say('%s positions_%s.jsonl: %d open-gap rows -> %s (%d new)' % ('WROTE' if self.apply else 'would write', k, n, reg, new))
            else:
                self.say('ALREADY positions_%s.jsonl: %d open-gap rows -> %s' % (k, n, reg))

    # ------------------------------------------------------------------------------------------------------------------------------------ 4 generated
    def generated(self):
        for label, cmd in (('conflict-defaults.json', ['node', p(self.root, 'tools', 'bt', 'build_conflict_defaults.mjs')]), ('kit tables', [sys.executable, '-I', p(self.root, 'tools', 'bt', 'build_kit_data.py')])):
            if not os.path.exists(cmd[-1]) or ('CONFLICT_REGISTER' not in open(cmd[-1], encoding='utf-8').read() and 'build_kit_data' not in cmd[-1]) or ('build_kit_data' in cmd[-1] and not os.path.exists(p(self.root, 'tools', 'bt', 'kit_register.py'))):
                self.say('would rebuild %s (once part 1 has put the builder in place)' % label)
                continue
            chk = subprocess.run(cmd + ['--check'], capture_output=True, text=True, cwd=self.root)
            if chk.returncode == 0:
                self.say('ALREADY %s' % label)
            elif self.apply:
                r = subprocess.run(cmd, capture_output=True, text=True, cwd=self.root)
                if r.returncode:
                    self.fail('%s: %s' % (label, (r.stdout + r.stderr)[-300:]))
                else:
                    self.say('REBUILT %s' % label)
            else:
                self.say('would rebuild %s' % label)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=None)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    root = os.path.abspath(a.root or os.path.join(HERE, *(['..'] * 8)))
    run = Run(root, a.apply)
    for name, fn in (('1 code', run.code), ('2 register entries', run.register), ('3 data in place', run.data), ('4 generated', run.generated)):
        print('== ' + name)
        fn()
        if run.bad:
            print('STOPPED: ' + '; '.join(run.bad))
            return 1
    print('done (%s)' % ('applied' if a.apply else 'dry run'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
