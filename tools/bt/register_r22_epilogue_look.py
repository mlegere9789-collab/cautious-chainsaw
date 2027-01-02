#!/usr/bin/env python3 -I
"""Register entry of DEC-R22-EPILOGUE-LOOK-1 (idempotent): the look of the epilogue crowd (hair, hands, face, bandage, ground shadows), phase D of R22.

    python3 -I tools/bt/register_r22_epilogue_look.py            writes the shard register/proposed/r22-2027d/r22-2027d-eg-01.md, turns it into an entry through tools/bt/register_from_proposed.py (the id
                                                            continues the EG-NNNN series), and appends a dated note to the entries the kit narrows
    python3 -I tools/bt/register_r22_epilogue_look.py --check    exit 1 when a shard, an entry or a note is not what this tool writes now

Nothing is closed and no tier is promoted."""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')
REG = os.path.join(G, 'register')
SH = os.path.join(REG, 'proposed', 'r22-2027d')
DATE = '2027-01-02'
MARK = '[DEC-R22-EPILOGUE-LOOK-1]'
sys.path.insert(0, os.path.dirname(__file__))
OWNER_Q = 'none to keep working; the owner may supply the sources named, or decide the defaults (Law cl. 6)'

NEW = [
    dict(id='r22-2027d-eg-01', title='Epilogue crowd figure: hair, hands, face features, head bandage and ground shadows are procedural stand-ins; the platform figures keep the grey of the kit alternatives; the WebGPU drawing is still open (method gap)', cat='method gap',
         desc='Phase D draws on every figure of the epilogue scene (ext/epilogue/gl.mjs, WebGL2): (1) hair, a shell over the crown and down the back of the head, in a shade from a spread of natural shades (greyer for the widows), cut at a hairline and behind the ears, longer for women; (2) hands, a mitten-shaped block at each sleeve end (no fingers), the colour of the glove of the person\'s dress row or of the skin; (3) a face: eyes, brows, a mouth, ears, a nose wedge and, for some men, a moustache or a beard; (4) for some of the wounded a head bandage of two crossed linen wraps, the man drawn without his hat; (5) a soft ground shadow for every person, laid away from the sun and as long as the person over the tangent of the sun\'s height (a baked blob shadow: not a shadow map, does not fall on other bodies). All of it is procedural, drawn the same way for everyone from the person\'s deterministic variation (two hash draws of the instance), and none of it is documented: no held source describes the hair, the whiskers, the complexion or the face of any person of the crowd, and no face is a likeness of anyone (Lincoln\'s included; the platform figures are the generic civilian figure). Left as it was: (6) the five platform figures read grey: their five kit manifests (EPI.CIV.GENERIC persons 0 to 4) each drew the grey alternative of the kit\'s dark-cloth set (black, grey, navy; equal weights) for the coat, and the colour source was not changed to force black; choosing other persons or other seeds to get black would be a selection the owner has not made; (7) on WebGPU the epilogue scene is still not drawn (the panel says so and names ?api=webgl2): the scene\'s shaders are GLSL written against the WebGL2 renderer\'s own prelude (frame block, height texture, shadow maps, dress texture unit), and a WebGPU drawing needs a WGSL port of both figure shaders, a bind-group layout and pipelines against the WebGPU renderer\'s frame and shadow resources, which is new work and was not tried in a WebGPU adapter in this phase.',
         why='No source describes the people of the crowd at this level (F-12); a hair or face catalogue would be invention and a photo-match needs sources the project does not hold; the WebGPU path is not a port of existing code.',
         searched='figures3d (parts catalogue, hair.mjs, head.mjs: the battle figure\'s parts are not used by the epilogue figure, whose mesh is ext/epilogue/gl.mjs), kit/epilogue_kit.json (the dark-cloth alternatives, EPK-01, EPK-03, EPK-04), palette.mjs, the scene JSON, PDF B.12, EPILOGUE-SCENE-NOTES.md, render-host.mjs and ext/vegetation (the same WebGL2-only state), structures/gpu.mjs (the one module with a WebGPU path, written against the prototype renderer\'s WGSL).',
         subst='Procedural parts in the same shader as the dress, each marked; the panel says what they are and that the hat of a bandaged man is not drawn; the catalogue of figures3d parts and its exported hashes are not touched.',
         recon='Every person has a head with features, hair of a natural shade, hands, and a shadow on the ground; the variation is deterministic (same layout, same figure).',
         tier='plausible-procedural', competing='-', marking='The panel block "what the figure shows" (data-epi-look) says RECONSTRUCTED, not documented; the shadow note says blob shadow.',
         impact='The look of every person of the crowd and the platform.', rec='Owner or a later lane: a sourced physiognomy or dress-plate study would replace the spread of shades; a WGSL port of the two figure shaders when a WebGPU adapter is available to test it; casting the crowd into the shadow maps when a frame budget on a real GPU is measured; fingers; a cloth simulation for the bandage.'),
]

UPDATES = {
    'EG-1000': 'Phase D: the points of this entry that said the figure has no hair, hands or face features and that gloves draw as the colour of the sleeve end are narrowed: hair, hands (a glove of the dress row or skin), a face, a head bandage for some of the wounded and a ground shadow for everyone are drawn as procedural parts (DEC-R22-EPILOGUE-LOOK-1; the new entry of the phase lists what stays a stand-in). The five platform figures still read grey: their manifests drew the grey alternative of the dark-cloth set. Nothing is closed.',
    'EG-0999': 'Phase D: hair, hands and face features exist on every figure as procedural parts (DEC-R22-EPILOGUE-LOOK-1); the arms of the soldiers (no rifle or pose) are not changed. Nothing is closed.',
    'EG-0996': 'Phase D: the platform figures have the same procedural head, hair and hands as the crowd (generic, no likeness of Lincoln or of anyone); their dark frock coat and trousers are still the kit\'s alternatives, which drew grey for all five, and were not changed to black. Nothing is closed.',
}


def shard(e):
    rows = [('ID', e['id']), ('Requirement IDs', 'R22, R14'), ('Category', e['cat']), ('Description', e['desc']), ('Why literal 100% is not possible or blocked', e['why']), ('Evidence searched', e['searched']),
            ('Autonomous substitute applied', e['subst']), ('Strongest evidence-based reconstruction', e['recon']), ('Confidence tier', e['tier']), ('Competing values', e['competing']),
            ('Product marking', e['marking']), ('Visual and audio impact', e['impact']), ('Review status', 'internal review only (DEC-006: no public review label)'),
            ('Owner decision requested', OWNER_Q), ('Agent recommendation', e['rec']), ('Status', 'open'), ('Owner decision and date', '(filled only from the Decision Log)')]
    return '# %s: %s\n\n| Field | Content |\n|---|---|\n' % (e['id'], e['title']) + ''.join('| %s | %s |\n' % r for r in rows)


def note(eid, text):
    return '\n### %s: R22 epilogue look, phase D (decision: applied-narrowed) %s\n\nThe table above is unchanged and remains the entry text of record before this note. Evidence ids EPK-nn are those of kit/epilogue_kit.json. Nothing is closed by this note.\n\n- %s\n' % (DATE, MARK, text)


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
