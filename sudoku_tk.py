"""sudoku_tk.py

Simple Tkinter GUI for the Sudoku solver in `sudoku.py`.

Usage:
    python sudoku_tk.py

Features:
- 9x9 grid of Entry widgets (digits 1-9)
- Load Sample, Clear, Solve buttons
"""
import tkinter as tk
from tkinter import messagebox, simpledialog
from typing import List
import json
import os
import threading
import time

try:
    from sudoku import solve
except Exception:
    solve = None

PRESETS_FILE = os.path.join(os.path.dirname(__file__), 'presets.json')


def load_presets():
    if os.path.exists(PRESETS_FILE):
        try:
            with open(PRESETS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_presets(presets):
    try:
        with open(PRESETS_FILE, 'w', encoding='utf-8') as f:
            json.dump(presets, f, indent=2)
    except Exception as e:
        print('Failed to save presets:', e)


def ensure_default_presets():
    """If no presets file exists, create it with two locked default presets."""
    if os.path.exists(PRESETS_FILE):
        return
    default1 = {
        'name': 'Default: Easy',
        'board': [
            [5, 3, 0, 0, 7, 0, 0, 0, 0],
            [6, 0, 0, 1, 9, 5, 0, 0, 0],
            [0, 9, 8, 0, 0, 0, 0, 6, 0],
            [8, 0, 0, 0, 6, 0, 0, 0, 3],
            [4, 0, 0, 8, 0, 3, 0, 0, 1],
            [7, 0, 0, 0, 2, 0, 0, 0, 6],
            [0, 6, 0, 0, 0, 0, 2, 8, 0],
            [0, 0, 0, 4, 1, 9, 0, 0, 5],
            [0, 0, 0, 0, 8, 0, 0, 7, 9],
        ],
        'locked': True,
    }
    default2 = {
        'name': 'Default: Medium',
        'board': [
            [0,0,0,2,6,0,7,0,1],
            [6,8,0,0,7,0,0,9,0],
            [1,9,0,0,0,4,5,0,0],
            [8,2,0,1,0,0,0,4,0],
            [0,0,4,6,0,2,9,0,0],
            [0,5,0,0,0,3,0,2,8],
            [0,0,9,3,0,0,0,7,4],
            [0,4,0,0,5,0,0,3,6],
            [7,0,3,0,1,8,0,0,0],
        ],
        'locked': True,
    }
    save_presets([default1, default2])


class SudokuTk:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title('Sudoku Solver (Tkinter)')
        self.entries: List[tk.Entry] = []

        main_frame = tk.Frame(root, padx=8, pady=8)
        main_frame.pack()

        grid_frame = tk.Frame(main_frame)
        grid_frame.grid(row=0, column=0, sticky='nw')

        presets_frame = tk.Frame(main_frame)
        presets_frame.grid(row=0, column=1, sticky='ne', padx=(12, 0))

        for r in range(9):
            for c in range(9):
                e = tk.Entry(grid_frame, width=2, justify='center', font=('Arial', 18))
                e.grid(row=r, column=c, ipadx=6, ipady=6, padx=(0 if c % 3 else 2), pady=(0 if r % 3 else 2))
                vcmd = (root.register(self._validate), '%P')
                e.config(validate='key', validatecommand=vcmd)
                self.entries.append(e)

        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=1, column=0, pady=(8, 0), sticky='ew')
        btn_save = tk.Button(btn_frame, text='Save Preset', width=12, command=self.save_preset)
        btn_clear = tk.Button(btn_frame, text='Clear', width=12, command=self.clear_grid)
        btn_solve_dfs = tk.Button(btn_frame, text='Solve (DFS)', width=12, command=self.solve_dfs_ui)
        btn_solve_brute = tk.Button(btn_frame, text='Solve (Brute)', width=12, command=self.solve_brute_ui)
        btn_solve_both = tk.Button(btn_frame, text='Solve (Both)', width=12, command=self.solve_both_ui)
        btn_cancel = tk.Button(btn_frame, text='Cancel', width=10, command=self.cancel_solve)
        btn_cancel.config(state='disabled')
        btn_save.pack(side='left')
        btn_clear.pack(side='left', padx=6)
        btn_solve_dfs.pack(side='left', padx=6)
        btn_solve_brute.pack(side='left', padx=6)
        btn_solve_both.pack(side='left')
        btn_cancel.pack(side='left', padx=6)

        self._btn_save = btn_save
        self._btn_clear = btn_clear
        self._btn_solve_dfs = btn_solve_dfs
        self._btn_solve_brute = btn_solve_brute
        self._btn_solve_both = btn_solve_both
        self._btn_cancel = btn_cancel

        presets_label = tk.Label(presets_frame, text='Presets')
        presets_label.grid(row=0, column=0, columnspan=2, sticky='w')
        self.preset_listbox = tk.Listbox(presets_frame, height=15, width=28)
        self.preset_listbox.grid(row=1, column=0, sticky='nsew')
        presets_scroll = tk.Scrollbar(presets_frame, orient='vertical', command=self.preset_listbox.yview)
        presets_scroll.grid(row=1, column=1, sticky='ns')
        self.preset_listbox.config(yscrollcommand=presets_scroll.set)
        self.preset_listbox.bind('<Double-Button-1>', lambda e: self.load_selected_preset())
        self.preset_listbox.bind('<<ListboxSelect>>', lambda e: self._on_preset_select())

        btn_load_preset = tk.Button(presets_frame, text='Load', width=12, command=self.load_selected_preset)
        btn_delete_preset = tk.Button(presets_frame, text='Delete', width=12, command=self.delete_selected_preset)
        btn_edit_preset = tk.Button(presets_frame, text='Edit', width=12, command=self.edit_selected_preset)
        self._btn_load = btn_load_preset
        btn_load_preset.grid(row=2, column=0, pady=(6, 0), sticky='ew')
        btn_delete_preset.grid(row=3, column=0, pady=(4, 0), sticky='ew')
        btn_edit_preset.grid(row=4, column=0, pady=(4, 0), sticky='ew')

        ensure_default_presets()
        self.refresh_presets_list()
        self._btn_delete = btn_delete_preset
        self._btn_edit = btn_edit_preset
        self._on_preset_select()
        self._cancel_event = threading.Event()

    def _validate(self, proposed: str) -> bool:
        if proposed == '':
            return True
        if len(proposed) > 1:
            return False
        return proposed.isdigit() and proposed != '0'

    def get_board(self):
        board = []
        for r in range(9):
            row = []
            for c in range(9):
                text = self.entries[r*9 + c].get().strip()
                if text == '':
                    row.append(0)
                else:
                    try:
                        v = int(text)
                    except ValueError:
                        return None
                    if not (1 <= v <= 9):
                        return None
                    row.append(v)
            board.append(row)
        return board

    def set_board(self, board: List[List[int]]):
        for r in range(9):
            for c in range(9):
                v = board[r][c]
                e = self.entries[r*9 + c]
                # Ensure we can update the Entry even if it is currently disabled
                try:
                    prev_state = e.cget('state')
                except Exception:
                    prev_state = 'normal'
                try:
                    e.config(state='normal')
                    e.delete(0, tk.END)
                    if v != 0:
                        e.insert(0, str(v))
                finally:
                    # Restore previous state (safe-guard any config errors)
                    try:
                        e.config(state=prev_state)
                    except Exception:
                        pass

    def clear_grid(self):
        for e in self.entries:
            e.delete(0, tk.END)

    def load_sample(self):
        presets = load_presets()
        if presets:
            board = presets[0]['board']
            self.set_board(board)

    def solve_board(self):
        if solve is None:
            messagebox.showerror('Error', 'Could not import solver (sudoku.py).')
            return
        board = self.get_board()
        if board is None:
            messagebox.showerror('Invalid input', 'Cells must be empty or digits 1-9.')
            return
        solved = solve(board)
        if solved:
            self.set_board(board)
            messagebox.showinfo('Solved', 'Puzzle solved successfully.')
        else:
            messagebox.showinfo('No solution', 'Solver could not find a solution.')

    def _disable_buttons(self):
        widgets = []
        for name in ('_btn_save', '_btn_clear', '_btn_solve_dfs', '_btn_solve_brute', '_btn_solve_both', '_btn_load', '_btn_delete', '_btn_edit'):
            w = getattr(self, name, None)
            if w is not None:
                widgets.append(w)
        widgets.extend(self.entries)
        for w in widgets:
            try:
                w.config(state='disabled')
            except Exception:
                pass
        try:
            if getattr(self, '_btn_cancel', None) is not None:
                self._btn_cancel.config(state='normal')
        except Exception:
            pass

    def _enable_buttons(self):
        widgets = []
        for name in ('_btn_save', '_btn_clear', '_btn_solve_dfs', '_btn_solve_brute', '_btn_solve_both', '_btn_load', '_btn_delete', '_btn_edit'):
            w = getattr(self, name, None)
            if w is not None:
                widgets.append(w)
        widgets.extend(self.entries)
        for w in widgets:
            try:
                w.config(state='normal')
            except Exception:
                pass
        try:
            if getattr(self, '_btn_cancel', None) is not None:
                self._btn_cancel.config(state='disabled')
        except Exception:
            pass

    def cancel_solve(self):
        """Signal cancellation to any running brute-force solver."""
        try:
            if getattr(self, '_cancel_event', None) is not None:
                self._cancel_event.set()
            if getattr(self, '_btn_cancel', None) is not None:
                self._btn_cancel.config(state='disabled')
        except Exception:
            pass

    def solve_dfs_ui(self):
        board = self.get_board()
        if board is None:
            messagebox.showerror('Invalid input', 'Cells must be empty or digits 1-9.')
            return
        bcopy = [row.copy() for row in board]
        def worker():
            start = time.perf_counter()
            from sudoku import solve_dfs
            solved = solve_dfs(bcopy)
            elapsed = time.perf_counter() - start
            def on_done():
                if solved:
                    self.set_board(bcopy)
                    messagebox.showinfo('Solved (DFS)', f'Solved in {elapsed:.4f} seconds (DFS).')
                else:
                    messagebox.showinfo('No solution', f'DFS solver found no solution (took {elapsed:.4f}s).')
                self._enable_buttons()
            self.root.after(0, on_done)
        self._disable_buttons()
        threading.Thread(target=worker, daemon=True).start()

    def solve_brute_ui(self):
        board = self.get_board()
        if board is None:
            messagebox.showerror('Invalid input', 'Cells must be empty or digits 1-9.')
            return
        bcopy = [row.copy() for row in board]
        def worker():
            start = time.perf_counter()
            from sudoku import solve_brute
            # Use the pruned brute-force (backtracking) variant for much better performance
            self._cancel_event = threading.Event()
            solved = solve_brute(bcopy, stop_event=self._cancel_event, prune=True)
            elapsed = time.perf_counter() - start
            def on_done():
                if solved:
                    self.set_board(bcopy)
                    messagebox.showinfo('Solved (Brute)', f'Solved in {elapsed:.4f} seconds (Brute).')
                else:
                    messagebox.showinfo('No solution', f'Brute-force solver found no solution (took {elapsed:.4f}s).')
                self._enable_buttons()
            self.root.after(0, on_done)
        self._disable_buttons()
        threading.Thread(target=worker, daemon=True).start()

    def solve_both_ui(self):
        board = self.get_board()
        if board is None:
            messagebox.showerror('Invalid input', 'Cells must be empty or digits 1-9.')
            return
        bcopy1 = [row.copy() for row in board]
        bcopy2 = [row.copy() for row in board]

        results = {}

        def worker(func, bcopy, key, stop_event=None):
            start = time.perf_counter()
            if stop_event is not None:
                res = func(bcopy, stop_event=stop_event)
            else:
                res = func(bcopy)
            elapsed = time.perf_counter() - start
            results[key] = (res, bcopy, elapsed)

        def supervisor():
            from sudoku import solve_dfs, solve_brute
            self._cancel_event = threading.Event()
            t1 = threading.Thread(target=worker, args=(solve_dfs, bcopy1, 'dfs'))
            # run brute with pruning enabled to avoid the extremely large search space
            t2 = threading.Thread(
                target=worker,
                args=(lambda board, stop_event=None: solve_brute(board, stop_event=stop_event, prune=True), bcopy2, 'brute', self._cancel_event)
            )
            t1.start(); t2.start()
            t1.join(); t2.join()

            def on_done():
                dfs_res, dfs_board, dfs_time = results.get('dfs', (False, None, None))
                brute_res, brute_board, brute_time = results.get('brute', (False, None, None))
                if dfs_res:
                    self.set_board(dfs_board)
                elif brute_res:
                    self.set_board(brute_board)
                msg = (
                    f"DFS: {'solved' if dfs_res else 'no solution'} in {dfs_time:.4f}s\n"
                    f"Brute: {'solved' if brute_res else 'no solution'} in {brute_time:.4f}s"
                )
                messagebox.showinfo('Both solvers finished', msg)
                self._enable_buttons()

            self.root.after(0, on_done)

        self._disable_buttons()
        threading.Thread(target=supervisor, daemon=True).start()

    def refresh_presets_list(self):
        self.preset_listbox.delete(0, tk.END)
        self._presets = load_presets() or []
        for p in self._presets:
            name = p.get('name') or '(untitled)'
            if p.get('locked'):
                name = f"{name} (default)"
            self.preset_listbox.insert(tk.END, name)

    def _on_preset_select(self):
        idx = self.get_selected_index()
        if idx is None:
            self._btn_delete.config(state='disabled')
            self._btn_edit.config(state='disabled')
            return
        presets = load_presets() or []
        if idx < 0 or idx >= len(presets):
            self._btn_delete.config(state='disabled')
            self._btn_edit.config(state='disabled')
            return
        locked = presets[idx].get('locked', False)
        state = 'disabled' if locked else 'normal'
        self._btn_delete.config(state=state)
        self._btn_edit.config(state=state)

    def save_preset(self):
        board = self.get_board()
        if board is None:
            messagebox.showerror('Invalid input', 'Cells must be empty or digits 1-9.')
            return
        name = simpledialog.askstring('Preset name', 'Enter a name for this preset:')
        if not name:
            return
        presets = load_presets() or []
        for p in presets:
            if p.get('name') == name:
                if not messagebox.askyesno('Overwrite?', f'A preset named "{name}" exists. Overwrite?'):
                    return
                p['board'] = board
                save_presets(presets)
                self.refresh_presets_list()
                return
        presets.append({'name': name, 'board': board})
        save_presets(presets)
        self.refresh_presets_list()

    def get_selected_index(self):
        sel = self.preset_listbox.curselection()
        if not sel:
            return None
        return sel[0]

    def load_selected_preset(self):
        idx = self.get_selected_index()
        if idx is None:
            messagebox.showinfo('Select preset', 'Please select a preset to load.')
            return
        presets = load_presets() or []
        if idx < 0 or idx >= len(presets):
            return
        board = presets[idx]['board']
        self.set_board(board)

    def delete_selected_preset(self):
        idx = self.get_selected_index()
        if idx is None:
            messagebox.showinfo('Select preset', 'Please select a preset to delete.')
            return
        presets = load_presets() or []
        if idx < 0 or idx >= len(presets):
            return
        if presets[idx].get('locked'):
            messagebox.showinfo('Protected', 'This preset is protected and cannot be deleted.')
            return
        name = presets[idx].get('name')
        if not messagebox.askyesno('Delete preset', f'Delete preset "{name}"?'):
            return
        presets.pop(idx)
        save_presets(presets)
        self.refresh_presets_list()

    def edit_selected_preset(self):
        idx = self.get_selected_index()
        if idx is None:
            messagebox.showinfo('Select preset', 'Please select a preset to edit.')
            return
        presets = load_presets() or []
        if idx < 0 or idx >= len(presets):
            return
        if presets[idx].get('locked'):
            messagebox.showinfo('Protected', 'This preset is protected and cannot be edited.')
            return
        current = presets[idx]
        new_name = simpledialog.askstring('Edit preset name', 'Enter a new name for the preset:', initialvalue=current.get('name'))
        if new_name is None:
            return
        # ask whether to update board from current grid
        if messagebox.askyesno('Update board?', 'Replace preset board with current grid contents?'):
            board = self.get_board()
            if board is None:
                messagebox.showerror('Invalid input', 'Cells must be empty or digits 1-9.')
                return
            current['board'] = board
        # check duplicate names
        for i, p in enumerate(presets):
            if i != idx and p.get('name') == new_name:
                messagebox.showerror('Name conflict', 'Another preset already has that name.')
                return
        current['name'] = new_name
        save_presets(presets)
        self.refresh_presets_list()


def main():
    root = tk.Tk()
    app = SudokuTk(root)
    root.mainloop()


if __name__ == '__main__':
    main()
