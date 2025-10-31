"""Simple benchmark runner to compare recursive brute-force (enumerator)
and DFS/backtracking on puzzles from presets.json.

Outputs a CSV with metrics: puzzle name, algorithm, solved, time_s,
recursive_calls, assignments, backtracks, is_valid_calls
"""
import json
import csv
import copy
import time
import os
from typing import Dict
from multiprocessing import Process, Queue

from sudoku import solve_brute, solve_dfs, Stats

PRESETS = os.path.join(os.path.dirname(__file__), 'presets.json')

ALGOS = [
    ('enum', False),  # pure recursive enumerator: prune=False
    ('dfs', True),    # backtracking DFS: prune=True
]

# timeouts (seconds) per algorithm to avoid extremely long runs
DEFAULT_TIMEOUTS = {
    'enum': 30,  # enumerator can blow up; default 30s per puzzle
    'dfs': 5,
}


def _worker(board, algo_prune: bool, q: Queue):
    """Worker run in a separate process: runs solver and puts result dict on queue."""
    bcopy = [row.copy() for row in board]
    stats = Stats()
    try:
        solved = solve_brute(bcopy, stop_event=None, prune=algo_prune, stats=stats)
    except Exception:
        solved = False
    if stats.end_time == 0.0:
        stats.end_time = time.perf_counter()
    out = stats.to_dict()
    out.update({'solved': bool(solved)})
    q.put(out)


def run_one(board, algo_prune: bool, timeout: float) -> Dict:
    """Run solver in separate process with timeout. Returns result dict.

    If the process times out it will be terminated and a dict with
    `solved=False` and `time_s=timeout` will be returned (other counters None).
    """
    q: Queue = Queue()
    p = Process(target=_worker, args=(board, algo_prune, q))
    p.start()
    p.join(timeout)
    if p.is_alive():
        p.terminate()
        p.join()
        return {
            'solved': False,
            'time_s': float(timeout),
            'calls': None,
            'assignments': None,
            'backtracks': None,
            'is_valid_calls': None,
        }
    # process finished; try to get result
    try:
        out = q.get_nowait()
    except Exception:
        return {
            'solved': False,
            'time_s': 0.0,
            'calls': None,
            'assignments': None,
            'backtracks': None,
            'is_valid_calls': None,
        }
    # ensure time_s present
    if 'time_s' not in out or out['time_s'] == 0.0:
        out['time_s'] = out.get('time_s', 0.0)
    return out


def load_presets():
    with open(PRESETS, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    presets = load_presets()
    rows = []
    for p in presets:
        name = p.get('name', '(untitled)')
        board = p.get('board')
        if board is None:
            continue
        empties = sum(1 for r in board for c in r if c == 0)
        for algo_name, prune in ALGOS:
            print(f"Running {algo_name} on {name} (empties={empties})...")
            # copy to avoid mutation across runs
            board_copy = [r.copy() for r in board]
            timeout = DEFAULT_TIMEOUTS.get(algo_name, 30)
            res = run_one(board_copy, prune, timeout)
            row = {
                'puzzle': name,
                'empties': empties,
                'algorithm': algo_name,
                'solved': res['solved'],
                'time_s': res['time_s'],
                'calls': res['calls'],
                'assignments': res['assignments'],
                'backtracks': res['backtracks'],
                'is_valid_calls': res['is_valid_calls'],
            }
            rows.append(row)
            print('  ->', {k: row[k] for k in ('algorithm','time_s','calls','assignments','backtracks','is_valid_calls','solved')})

    out_csv = os.path.join(os.path.dirname(__file__), 'bench_results.csv')
    with open(out_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['puzzle','empties','algorithm','solved','time_s','calls','assignments','backtracks','is_valid_calls'])
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    print('\nWrote results to', out_csv)


if __name__ == '__main__':
    main()
