"""Daftar shot V4 (CSV) + tanda shot yang berubah dari V3.

  python videos/03_grape_bricks/tools/shotlist3.py  ->  reports/shotlist_v4.csv
"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(PROJ, 'blender'))
import timing, shots_v3

SETNAME = {'KIT': 'kitchen 1930', 'CEL': 'cellar', 'OFF': 'office (DOJ / Fruit Industries)', 'FRM': 'Farm Board', 'RAID': 'Vino Sano office raid',
           'CRT': 'courtroom', 'DESK': 'desk inserts', 'WARE': 'FDA warehouse', 'STR': 'street / drugstore', 'VIN': 'vineyard / co-op',
           'CAP': 'Capitol', 'CHI': 'Chicago night', 'NYC': 'Fifth Avenue exterior'}

def tc(t): return f'{int(t // 60)}:{t % 60:05.2f}'

def sig(s): return (s['set'], tuple(s['eye']), tuple(s['tgt']), s['lens'], s['mv'], repr(s['act']), repr(s['ov']))

def main(out=os.path.join(PROJ, 'reports', 'shotlist_v4.csv')):
    S, _ = timing.resolve()
    old = {}
    for s in shots_v3.SHOTS: old.setdefault(s['at'], []).append(sig(s))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    n_new = n_chg = 0
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['shot', 'in', 'out', 'dur_s', 'set', 'vo_anchor', 'camera', 'lens_mm', 'dof', 'actions', 'overlays', 'v4'])
        for s in S:
            if s['at'] not in old: flag = 'NEW'; n_new += 1
            elif sig(s) not in old[s['at']]: flag = 'CHANGED'; n_chg += 1
            else: flag = ''
            acts = '; '.join(' '.join(str(v) for v in a) for a in s['act'])
            ovs = '; '.join(' '.join(str(v) for v in (o if isinstance(o, (list, tuple)) else [o])) for o in s['ov'])
            w.writerow([s['i'], tc(s['t0']), tc(s['t1']), round(s['t1'] - s['t0'], 2), f"{s['set']} ({SETNAME.get(s['set'], '')})",
                        s['at'], s['mv'], s['lens'], s.get('dof') or '', acts, ovs, flag])
    print(f'{out}: {len(S)} shot, {n_new} baru, {n_chg} diubah, durasi {tc(S[-1]["t1"])}')

if __name__ == '__main__':
    main()
