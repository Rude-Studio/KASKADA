"""Independent re-analysis of Astra's Intel Xeon timing CSV (KASKADA v3 review).

Written for v3.1 by the Rude Studio team. Standard library only; it does not
import Astra's statistics_review.py nor any publication module. It recomputes
every quantity quoted in the paper from astra/results/intel.csv and compares
the point statistics with Astra's own astra/results/reanalysis.json.

Usage:  python3 -B reanalyze_intel.py [DIR] [--out PATH]
DIR defaults to this folder. Without --out nothing is written: the result is
compared byte-for-byte with DIR/reanalysis_v31.json. With --out PATH the
result is written to PATH. Exit 0 only if every structural check, every
comparison with Astra's recorded values and (in check mode) the byte
comparison pass.
"""
import csv
import json
import sys
from pathlib import Path
from statistics import median

DATASETS = ('rand32 rand48 rand64 prime32 prime48 prime64 '
            'semi31x32 no_factor_le_313').split()
METHODS = ('F', 'D', 'L')            # L = FLINT 3.6.0 n_is_prime (bench_three.c)
SERIES = range(8)
N_PER_BATCH = 100_000                # enum N in bench_three.c
TOL = 1e-12

def fail(msg):
    print('FAIL:', msg)
    sys.exit(1)

def main(base, out_path=None):
    if not (base / 'astra/results/intel.csv').is_file():
        fail("missing Astra's timing data: astra/results/intel.csv (see README.md here)")
    rows = list(csv.DictReader((base / 'astra/results/intel.csv').open(newline='')))
    checks = {}
    # Structure: 8 series x 8 datasets x 3 methods, one batch each.
    keys = {(int(r['series']), r['dataset'], r['method']) for r in rows}
    checks['rows'] = len(rows)
    if len(rows) != 192 or len(keys) != 192:
        fail(f'expected 192 unique batches, got {len(rows)} rows / {len(keys)} keys')
    if keys != {(s, d, m) for s in SERIES for d in DATASETS for m in METHODS}:
        fail('batch grid is not the full 8x8x3 product')
    checks['cpus'] = sorted({r['cpu'] for r in rows})
    checks['mismatches_total'] = sum(int(r['mismatches']) for r in rows)
    if checks['mismatches_total']:
        fail('non-zero mismatches')
    checks['classifications'] = len(rows) * N_PER_BATCH
    # Within every (series, dataset) the three methods occupy positions 0,1,2.
    orders = {}
    for s in SERIES:
        for d in DATASETS:
            blk = sorted((int(r['position']), r['method']) for r in rows
                         if int(r['series']) == s and r['dataset'] == d)
            if [p for p, _ in blk] != [0, 1, 2]:
                fail(f'positions in series {s} {d}: {blk}')
            orders[s, d] = ''.join(m for _, m in blk)
    checks['distinct_orders'] = sorted(set(orders.values()))
    checks['flint_first_batches'] = sum(o[0] == 'L' for o in orders.values())

    t = {(int(r['series']), r['dataset'], r['method']): r for r in rows}
    out = {}
    for d in DATASETS:
        out[d] = {}
        for mode in 'FD':
            res = {}
            for clock in ('wall_ns', 'cpu_ns'):
                v = [int(t[s, d, 'L'][clock]) / int(t[s, d, mode][clock]) for s in SERIES]
                res[clock] = dict(ratios=v, median=median(v), minimum=min(v),
                                  maximum=max(v), flint_faster=sum(x < 1 for x in v))
            # Median ns per classification (unpaired; informative only).
            res['median_ns_per_number'] = {
                m: median(int(t[s, d, m]['wall_ns']) for s in SERIES) / N_PER_BATCH
                for m in ('L', mode)}
            out[d][mode] = res

    # Comparison with Astra's recorded reanalysis (wall clock, paired ratios).
    ref = json.loads((base / 'astra/results/reanalysis.json').read_text())['Intel']
    diffs = []
    for d in DATASETS:
        for mode in 'FD':
            mine, hers = out[d][mode]['wall_ns'], ref[d][mode]
            for k_m, k_h in (('median', 'median'), ('minimum', 'minimum'),
                             ('maximum', 'maximum'), ('flint_faster', 'below1')):
                if abs(mine[k_m] - hers[k_h]) > TOL:
                    diffs.append((d, mode, k_m, mine[k_m], hers[k_h]))
    checks['differences_vs_astra'] = diffs
    if diffs:
        fail(f'{len(diffs)} differences vs reanalysis.json: {diffs[:3]}')

    med = {m: [out[d][m]['wall_ns']['median'] for d in DATASETS] for m in 'FD'}
    summary = {
        'median_ratio_range_FLINT_over_F': [min(med['F']), max(med['F'])],
        'median_ratio_range_FLINT_over_D': [min(med['D']), max(med['D'])],
        'datasets_flint_faster_by_median': {m: sum(x < 1 for x in med[m]) for m in 'FD'},
        'series_wins_by_dataset': {d: {m: out[d][m]['wall_ns']['flint_faster'] for m in 'FD'}
                                   for d in DATASETS},
        'cpu_clock_agrees_in_direction': all(
            (out[d][m]['wall_ns']['median'] < 1) == (out[d][m]['cpu_ns']['median'] < 1)
            for d in DATASETS for m in 'FD'),
    }
    result = dict(source='astra/results/intel.csv', checks=checks,
                  summary=summary, datasets=out,
                  note=('Ratios are FLINT 3.6.0 n_is_prime time / KASKADA mode time per '
                        'series (paired, same corpus and process); <1 favours FLINT. '
                        'Bootstrap intervals are Astra\'s (reanalysis.json) and are not '
                        'recomputed here.'))
    text = json.dumps(result, indent=1) + '\n'
    if out_path:
        Path(out_path).write_text(text)
    elif (base / 'reanalysis_v31.json').read_text() != text:
        fail('recomputed result differs from the recorded reanalysis_v31.json')
    print(f"PASS rows={checks['rows']} classifications={checks['classifications']} "
          f"mismatches={checks['mismatches_total']} orders={len(checks['distinct_orders'])}")
    for m in 'FD':
        lo, hi = summary[f'median_ratio_range_FLINT_over_{m}']
        print(f'FLINT/{m}: median range {lo:.4f}-{hi:.4f}, '
              f"datasets favouring FLINT {summary['datasets_flint_faster_by_median'][m]}/8")
    for d in DATASETS:
        print(d, *(f"{m}:{out[d][m]['wall_ns']['median']:.4f}"
                   f"({out[d][m]['wall_ns']['flint_faster']}/8)" for m in 'FD'))
    print('cpu_ns agrees in direction:', summary['cpu_clock_agrees_in_direction'])
    print("written to", out_path) if out_path else print('identical to recorded reanalysis_v31.json')

if __name__ == '__main__':
    args, out = sys.argv[1:], None
    if '--out' in args:
        i = args.index('--out'); out = args[i + 1]; del args[i:i + 2]
    main(Path(args[0]) if args else Path(__file__).resolve().parent, out)
