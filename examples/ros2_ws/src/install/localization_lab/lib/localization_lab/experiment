#!/usr/bin/env python3
import argparse
import csv
import math
from pathlib import Path
import random


def generate(folder, seed):
    folder.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    position = 0.0
    with (folder / 'samples.txt').open('w') as samples, (folder / 'truth.csv').open('w') as truth:
        truth.write('t,truth\n')
        for step in range(1, 601):
            t = step / 10
            speed = 1 + 0.4 * math.sin(t / 4)
            position += speed * 0.1
            wheel = speed + 0.08 + rng.gauss(0, 0.04)
            fix = '-'
            if step % 10 == 0 and not 20 <= t < 30:
                fix = f'{position + rng.gauss(0, 0.35):.6f}'
            samples.write(f'{t:.1f} {wheel:.6f} {fix}\n')
            truth.write(f'{t:.1f},{position:.6f}\n')


def score(folder, estimate):
    with (folder / 'truth.csv').open() as reference, estimate.open() as result:
        truth = list(csv.DictReader(reference))
        rows = list(csv.DictReader(result))
    if len(rows) != len(truth) or not rows:
        raise ValueError('Missing or extra samples')
    errors = []
    outage = []
    for ref, row in zip(truth, rows):
        t = float(row['t'])
        error = float(row['estimate']) - float(ref['truth'])
        if t != float(ref['t']) or not math.isfinite(error):
            raise ValueError('Timestamp mismatch or non-finite error')
        errors.append(error)
        if 20 <= t < 30:
            outage.append(error)
    def rmse(values):
        return math.sqrt(sum(e * e for e in values) / len(values))
    print(f'n={len(errors)} RMSE={rmse(errors):.3f} m  outage_RMSE={rmse(outage):.3f} m  final_error={errors[-1]:+.3f} m')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    modes = parser.add_subparsers(dest='mode', required=True)
    gen = modes.add_parser('generate')
    gen.add_argument('folder', type=Path)
    gen.add_argument('--seed', type=int, default=42)
    evaluate = modes.add_parser('score')
    evaluate.add_argument('folder', type=Path)
    evaluate.add_argument('estimate', type=Path)
    args = parser.parse_args()
    if args.mode == 'generate':
        generate(args.folder, args.seed)
    else:
        score(args.folder, args.estimate)
