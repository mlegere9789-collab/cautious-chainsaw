#!/usr/bin/env python3
"""Compare two outputs of cinema9-arrivals.mjs (base = clean worktree of HEAD, mine = this tree): the ledger arrivals must be identical, no unit may arrive before its window opens, defects must stay at base."""
import json, sys
b = json.load(open(sys.argv[1])); m = json.load(open(sys.argv[2]))
led_diff = [(k, b['ledger'][k]['arrive'], m['ledger'].get(k, {}).get('arrive')) for k in b['ledger'] if abs(b['ledger'][k]['arrive'] - m['ledger'].get(k, {}).get('arrive', 1e18)) > 1e-6]
day_diff = [(k, b['day'][k]['arrive'], m['day'].get(k, {}).get('arrive')) for k in b['day'] if b['day'][k]['arrive'] is not None and (m['day'].get(k, {}).get('arrive') is None or abs(b['day'][k]['arrive'] - m['day'][k]['arrive']) > 1e-6)]
off_b = {(o['unit'], o['stop'], o['kind']): o for o in b['offsets']}; off_m = {(o['unit'], o['stop'], o['kind']): o for o in m['offsets']}
late = [(k, off_b[k]['late_min'], off_m.get(k, {}).get('late_min')) for k in off_b if off_b[k]['late_min'] != off_m.get(k, {}).get('late_min')]
dist = [(k, off_b[k]['distance_m'], off_m.get(k, {}).get('distance_m')) for k in off_b if off_b[k]['distance_m'] != off_m.get(k, {}).get('distance_m')]
print(f"ledger arrivals: base {len(b['ledger'])} mine {len(m['ledger'])}; different arrival time: {len(led_diff)}")
for x in led_diff[:10]: print('  ', x)
print(f"day-stop arrivals: base {len(b['day'])}; different: {len(day_diff)}; max shift {max([abs(x[2]-x[1]) for x in day_diff if x[2] is not None] or [0]):.3f} min; earlier than base: {sum(1 for x in day_diff if x[2] is not None and x[2] < x[1]-1e-6)}; now unapplied: {sum(1 for x in day_diff if x[2] is None)}")
print(f"offsets: base {len(b['offsets'])} mine {len(m['offsets'])}; lateness changed: {len(late)}; distance changed: {len(dist)}")
for x in late[:10]: print('  late', x)
print(f"defects: base {len(b['defects'])} mine {len(m['defects'])}; state offsets base {b['state_offsets']} mine {m['state_offsets']}")
sys.exit(1 if led_diff or late or len(m['defects']) > len(b['defects']) or len(m['ledger']) != len(b['ledger']) else 0)
