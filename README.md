Sudoku solver using Backtracking Search

Files:
- `sudoku.py`: solver and helper functions (solve, is_valid, find_empty, format_board)
- `main.py`: example puzzle + runner that prints before and after solving
- `tests/test_sudoku.py`: a small unittest to verify solver works

Usage:
Run the example:

```powershell
python main.py
```

Run tests with unittest (or pytest if installed):

```powershell
python -m unittest discover -v
```

The solver mutates the board in-place and returns True if a solution is found.

The project includes a simple Tkinter GUI (no external dependencies) and a
command-line runner. See below for instructions.

Tkinter GUI (no dependencies)
-----------------------------

There's a Tkinter-based GUI included as `sudoku_tk.py` that requires no external
packages and will run with your existing Python installation (Tkinter is
included with standard Windows Python installers).

Run it with:

```powershell
python sudoku_tk.py
```

The Tkinter GUI provides the basic features: a 9x9 grid, Load Sample, Clear,
and Solve.

Presets
-------

The GUI includes a Presets panel on the right. You can:

- Enter any Sudoku puzzle in the grid (start with a blank screen).
- Click "Save Preset" to save the current grid; you'll be prompted for a name.
- Presets appear in a scrollable list; double-click a preset or select and
	click "Load" to populate the grid from that preset.
- Use "Delete" to remove a saved preset.

Presets are persisted to `presets.json` in the project folder so they remain
```markdown
# Sudoku Solver (Backtracking)

Small Sudoku solver project with a command-line runner, unit test, and a
simple Tkinter GUI.

## 1) Libraries used

- Python 3.8+ (recommended 3.10 or later)
- Standard library only — no external packages required.
	- `tkinter` (GUI) — included with most Python installers on Windows and macOS.
	- `unittest` (tests)
	- `json`, `threading`, `time`, and other standard modules.

If `tkinter` is missing on your system:

- Windows: use the official Python installer from python.org which includes
	Tkinter by default.
- Ubuntu/Debian: install with `sudo apt-get install python3-tk`.
- macOS (Homebrew Python): Tkinter typically works; if missing, install the
	Python.org installer or the `tcl-tk` formula and reinstall Python.

## 2) IDE used to develop the app

- Visual Studio Code (VS Code) — recommended. The project was developed using
	VS Code on Windows, but any Python-capable IDE (PyCharm, VS Code, Thonny)
	will work.

## 3) Steps to install and run (Windows)

1. Ensure Python 3.8+ is installed. Verify by opening PowerShell and running:

```powershell
python --version
```

2. (Optional) Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. No extra packages are required. If you are using Linux, install `python3-tk`
	 as noted above.

4. Run the command-line example to see the solver in action:

```powershell
python main.py
```

5. Run the Tkinter GUI:

```powershell
python sudoku_tk.py
```

6. Run the unit tests:

```powershell
python -m unittest discover -v
```

## Files in this project

- `sudoku.py` — solver and helper functions (solve, is_valid, find_empty,
	format_board).
- `sudoku_tk.py` — simple Tkinter GUI: 9x9 grid, presets panel, and solve
	buttons (DFS / Brute). Presets are stored in `presets.json`.
- `main.py` — example runner that prints a sample puzzle before and after
	solving.
- `presets.json` — saved puzzle presets used by the GUI.
- `tests/test_sudoku.py` — small unit test verifying the solver.

## Notes for packaging / submission

- Zip the entire project folder (include `README.md`, source files, and
	`presets.json`). The grader should be able to extract and run either
	`main.py` (CLI) or `sudoku_tk.py` (GUI) as shown above.
- If your grader uses Linux, include the note above about installing
	`python3-tk`.

---

If you'd like, I can add a short `run_windows.ps1` script to automate the
virtualenv creation and launch steps so your professor can run the app with a
single double-click. 
```
