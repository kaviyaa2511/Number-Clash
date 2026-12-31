"""Drives one solver generator and remembers what to show.

Owner: Member B
"""

import time

from ui import theme

MESSAGES = {"place": "Placed {value} at row {row}, column {col}",
            "remove": "Backtracked from row {row}, column {col}",
            "prune": "Pruned {value} at row {row}, column {col}",
            "expand": "Expanding the best live node"}


class Runner:
    def __init__(self, title, owner, solve, board, accent):
        self.title, self.owner, self.solve = title, owner, solve
        self.board, self.accent = board, accent
        self.events = None  # created on the first step
        self.grid = [row[:] for row in board.givens]
        self.stats = {}
        self.cell = self.kind = None
        self.done = self.solved = False
        self.started = False
        self.elapsed = 0.0
        self.millis = None
        self.status, self.status_colour = "Ready", theme.MUTED
        self.message = "Press Play or Step"

    def advance(self, count):
        for _ in range(count):
            if self.done:
                return
            try:
                if self.events is None:
                    self.events = self.solve(self.board)
                event = next(self.events)
            except StopIteration as stop:
                self._finish(stop.value or {})
            except NotImplementedError:
                self.done = True
                self.status, self.status_colour = "Not built", theme.YELLOW
                self.message = f"Waiting for {self.owner} to finish this solver"
            else:
                self._apply(event)

    def _apply(self, event):
        self.started = True
        self.status, self.status_colour = "Running", self.accent
        self.kind, self.cell = event["type"], event.get("cell")
        value = event.get("value")
        if event.get("grid"):
            self.grid = [row[:] for row in event["grid"]]
        elif self.cell and self.kind in ("place", "remove"):
            r, c = self.cell
            self.grid[r][c] = value if self.kind == "place" else 0
        self.stats = dict(event.get("stats") or self.stats)
        row, col = (self.cell[0] + 1, self.cell[1] + 1) if self.cell else ("-", "-")
        self.message = MESSAGES.get(self.kind, self.kind).format(value=value, row=row, col=col)

    def _finish(self, result):
        self.done, self.cell = True, None
        self.solved = bool(result.get("solved"))
        self.stats = dict(result.get("stats") or self.stats)
        if result.get("grid"):
            self.grid = result["grid"]
        self.status = "Solved" if self.solved else "No solution"
        self.status_colour = theme.GREEN if self.solved else theme.RED
        self.message = "Finished"

    def tick(self, dt):
        pass  # TODO: add cell animations here in a later review

    def measure(self):
        """Time a fresh run with no drawing. Median of 3."""
        times = []
        for _ in range(3):
            start = time.perf_counter()
            for _event in self.solve(self.board):
                pass
            times.append((time.perf_counter() - start) * 1000)
        self.millis = sorted(times)[1]
