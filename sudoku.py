"""
Simple Sudoku solver using Backtracking Search (DFS + constraint check).
Board is a 9x9 list of lists of ints (0 means empty).
Functions:
- solve(board): solves in-place, returns True if solved
- is_valid(board, num, pos): checks if placing num at pos is legal
- find_empty(board): returns (row, col) of first empty cell or None
- format_board(board): returns a printable string
"""
from typing import List, Optional, Tuple
from dataclasses import dataclass
import time

Board = List[List[int]]


def find_empty(board: Board) -> Optional[Tuple[int, int]]:
    """Return the (row, col) of the first empty cell (0)."""
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                return i, j
    return None


def is_valid(board: Board, num: int, pos: Tuple[int, int]) -> bool:
    """Check if placing num at pos (row,col) is valid according to Sudoku rules."""
    row, col = pos
    # Check row
    if any(board[row][c] == num for c in range(9) if c != col):
        return False
    # Check column
    if any(board[r][col] == num for r in range(9) if r != row):
        return False
    # Check 3x3 box
    box_r = (row // 3) * 3
    box_c = (col // 3) * 3
    for r in range(box_r, box_r + 3):
        for c in range(box_c, box_c + 3):
            if (r, c) != (row, col) and board[r][c] == num:
                return False
    return True


@dataclass
class Stats:
    calls: int = 0
    assignments: int = 0
    backtracks: int = 0
    is_valid_calls: int = 0
    start_time: float = 0.0
    end_time: float = 0.0

    def to_dict(self):
        return {
            'calls': self.calls,
            'assignments': self.assignments,
            'backtracks': self.backtracks,
            'is_valid_calls': self.is_valid_calls,
            'time_s': (self.end_time - self.start_time) if self.end_time and self.start_time else 0.0,
        }


def solve_dfs(board: Board, stop_event=None, stats: Optional[Stats] = None) -> bool:
    """Solve board using backtracking (DFS).

    Mutates board in place. Returns True if solved.

    An optional `stop_event` may be supplied; if it becomes set the solver
    will abort early and return False. The parameter is optional to keep the
    function backward-compatible with existing callers.
    """
    # cancellation check
    if stop_event is not None and getattr(stop_event, 'is_set', lambda: False)():
        return False

    if stats is not None and stats.calls == 0:
        stats.start_time = time.perf_counter()
    if stats is not None:
        stats.calls += 1

    empty = find_empty(board)
    if not empty:
        if stats is not None:
            stats.end_time = time.perf_counter()
        return True  # solved
    row, col = empty

    for num in range(1, 10):
        # cancellation check inside loop so long runs can be stopped
        if stop_event is not None and getattr(stop_event, 'is_set', lambda: False)():
            return False

        # count is_valid calls
        if stats is not None:
            stats.is_valid_calls += 1

        if is_valid(board, num, (row, col)):
            board[row][col] = num
            if stats is not None:
                stats.assignments += 1
            if solve_dfs(board, stop_event=stop_event, stats=stats):
                return True
            board[row][col] = 0
            if stats is not None:
                stats.backtracks += 1
    return False


def _rows_cols_boxes_valid(board: Board) -> bool:
    """Check entire board validity: rows, columns and 3x3 boxes contain no duplicates (ignoring zeros)."""
    # rows
    for r in range(9):
        seen = set()
        for v in board[r]:
            if v == 0:
                continue
            if v in seen:
                return False
            seen.add(v)
    # cols
    for c in range(9):
        seen = set()
        for r in range(9):
            v = board[r][c]
            if v == 0:
                continue
            if v in seen:
                return False
            seen.add(v)
    # boxes
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            seen = set()
            for r in range(br, br+3):
                for c in range(bc, bc+3):
                    v = board[r][c]
                    if v == 0:
                        continue
                    if v in seen:
                        return False
                    seen.add(v)
    return True


def solve_enum(board: Board, stop_event=None, stats: Optional[Stats] = None) -> bool:
    """Pure recursive enumerator (no pruning): tries every value 1..9 for each
    empty cell and only validates the full board at the leaves.

    This is the 'recursive brute force' version used for comparison; it does
    not call `is_valid` when assigning values to simulate a true enumerator.
    """
    empties = [(r, c) for r in range(9) for c in range(9) if board[r][c] == 0]

    # fast path: already full
    if not empties:
        return _rows_cols_boxes_valid(board)

    def _rec(idx: int) -> bool:
        # cancellation check
        if stop_event is not None and getattr(stop_event, 'is_set', lambda: False)():
            return False

        if stats is not None:
            stats.calls += 1

        if idx >= len(empties):
            # leaf: validate full board
            if stats is not None:
                stats.end_time = time.perf_counter()
            return _rows_cols_boxes_valid(board)

        r, c = empties[idx]
        for val in range(1, 10):
            board[r][c] = val
            if stats is not None:
                stats.assignments += 1

            if _rec(idx + 1):
                return True

            # undo assignment and try next
            board[r][c] = 0
            if stats is not None:
                stats.backtracks += 1

        # no value worked for this position
        return False

    if stats is not None:
        stats.start_time = time.perf_counter()
    return _rec(0)


def solve_brute(board: Board, stop_event=None, prune: bool = False, stats: Optional[Stats] = None) -> bool:
    """Brute-force entrypoint kept for compatibility.

    If `prune` is False this calls the pure enumerator (`solve_enum`). If
    `prune` is True it delegates to `solve_dfs` (backtracking with pruning).
    """
    if prune:
        return solve_dfs(board, stop_event=stop_event, stats=stats)
    else:
        return solve_enum(board, stop_event=stop_event, stats=stats)


# keep original API name for compatibility
def solve(board: Board) -> bool:
    return solve_dfs(board)


def format_board(board: Board) -> str:
    """Return a human-readable string for the board."""
    lines = []
    for i in range(9):
        if i % 3 == 0 and i != 0:
            lines.append("-" * 21)
        row_vals = []
        for j in range(9):
            if j % 3 == 0 and j != 0:
                row_vals.append("|")
            val = board[i][j]
            row_vals.append(str(val) if val != 0 else ".")
        lines.append(" ".join(row_vals))
    return "\n".join(lines)


if __name__ == "__main__":
    # quick sanity check if run directly
    sample = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ]
    print("Sample board:\n")
    print(format_board(sample))
    solved = solve(sample)
    print("\nSolved:" if solved else "\nNo solution found.")
    print(format_board(sample))
