#!/usr/bin/env python3
"""Measure a rendered group against the boundaries you chose for its composition.

Pass a JSON file or stdin. Example:
{"field": {"y": [156, 732]}, "ink": [[124, 190, 946, 552]]}

Ink rectangles use [left, top, right, bottom] in a shared coordinate system,
with y increasing downwards. Supply x, y, or both in field. Set scale to the
viewing width divided by the source width for results in viewing-size units.
A negative clearance means the group crosses a boundary. A positive centre
offset means rightward or downward displacement from the field's midpoint.
Exit code: 0 measured, 2 the input could not be read. Self-test: --selftest.
"""

import argparse
import json
import math
import sys


def coordinates(value, count, label):
    if not isinstance(value, list) or len(value) != count:
        raise ValueError(f'{label} requires {count} coordinates')
    if any(type(n) not in (int, float) or not math.isfinite(n) for n in value):
        raise ValueError(f'{label} requires finite numbers')
    return value


def measure(data):
    if not isinstance(data, dict):
        raise ValueError('expected a JSON object')
    field = data.get('field')
    if not isinstance(field, dict) or not field or set(field) - {'x', 'y'}:
        raise ValueError('field requires x, y, or both')
    ink = data.get('ink')
    if not isinstance(ink, list) or not ink:
        raise ValueError('ink requires one or more visible rectangles')
    for box in ink:
        left, top, right, bottom = coordinates(box, 4, 'ink rectangle')
        if right < left or bottom < top:
            raise ValueError('ink rectangle edges are reversed')
    scale = data.get('scale', 1)
    if type(scale) not in (int, float) or not math.isfinite(scale) or scale <= 0:
        raise ValueError('scale must be a finite positive number')

    result = {}
    for axis, index, start, end in [('x', 0, 'left', 'right'), ('y', 1, 'top', 'bottom')]:
        if axis not in field:
            continue
        low, high = coordinates(field[axis], 2, f'field.{axis}')
        if high <= low:
            raise ValueError(f'field.{axis} must span a positive distance')
        before = (min(box[index] for box in ink) - low) * scale
        after = (high - max(box[index + 2] for box in ink)) * scale
        result[axis] = {start: before, end: after, 'center_offset': (before - after) / 2}
    return result


def selftest():
    r = measure({'field': {'y': [156, 732]}, 'ink': [[124, 190, 946, 552]]})
    assert r == {'y': {'top': 34, 'bottom': 180, 'center_offset': -73.0}}, r
    r = measure({'field': {'x': [0, 100], 'y': [0, 100]}, 'ink': [[10, 20, 30, 40], [50, 60, 80, 90]], 'scale': 0.5})
    assert r == {'x': {'left': 5.0, 'right': 10.0, 'center_offset': -2.5}, 'y': {'top': 10.0, 'bottom': 5.0, 'center_offset': 2.5}}, r
    for bad in ({'field': {'z': [0, 1]}, 'ink': [[0, 0, 1, 1]]}, {'field': {'y': [5, 1]}, 'ink': [[0, 0, 1, 1]]},
                {'field': {'y': [0, 9]}, 'ink': [[3, 0, 1, 1]]}, {'field': {'y': [0, 9]}, 'ink': []}):
        try:
            measure(bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    print('selftest ok')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    if sys.argv[1:] == ['--selftest']:
        selftest()
        sys.exit(0)
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('input', nargs='?', type=argparse.FileType('r', encoding='utf-8'), default=sys.stdin)
    args = parser.parse_args()
    try:
        print(json.dumps(measure(json.load(args.input)), ensure_ascii=False, allow_nan=False, indent=2))
    except (ValueError, OverflowError, OSError) as exc:
        parser.error(str(exc))
