"""
Play screen: the user solves the puzzle.
Click a cell, then type a number. N notes, Backspace erase, U undo,
H hint, R restart, [ and ] change puzzle.
"""

import pygame

from core import rules
from solvers.backtracking import get_solution
from ui import theme
from ui.board_view import draw_board

BOARD_AREA = pygame.Rect(52, 170, 600, 560)
PANEL = pygame.Rect(704, 150, 544, 634)


class PlayScreen:
    def __init__(self, puzzles, index=0):
        self.puzzles = puzzles
        self.mouse = (0, 0)
        self.buttons = {}  # name -> rect, rebuilt on every draw
        self.load(index)

    # ---------- state ----------

    def load(self, index):
        self.index = index % len(self.puzzles)
        self.board = self.puzzles[self.index]
        self.values = [row[:] for row in self.board.givens]
        self.notes = [[set() for _ in row] for row in self.values]
        self.history = []
        self.selected = None
        self.note_mode = False
        self.seconds = 0.0
        self.solved = False
        self.hints = 0
        self.message = "Click an empty cell to start."

    def largest_region(self):
        flat = [region for row in self.board.regions for region in row]
        return max(flat.count(region) for region in set(flat))

    def region_size(self, r, c):
        return len(self.board.region_cells(self.board.regions[r][c]))

    def conflicts(self):
        """Cells that currently break a rule."""
        return rules.conflicts(self.board, self.values)

    def _editable(self):
        if not self.selected or self.solved:
            return False
        r, c = self.selected
        return not self.board.givens[r][c]

    def _remember(self, r, c):
        self.history.append((r, c, self.values[r][c], set(self.notes[r][c])))

    def enter(self, number):
        if not self._editable():
            return
        r, c = self.selected
        size = self.region_size(r, c)
        if not 1 <= number <= size:
            self.message = f"This region only takes 1 to {size}."
            return
        if self.note_mode:
            if not self.values[r][c]:
                self._remember(r, c)
                self.notes[r][c] ^= {number}
            return
        if self.values[r][c] == number:
            return
        self._remember(r, c)
        self.values[r][c] = number
        self.notes[r][c] = set()
        self._after_move()

    def erase(self):
        if not self._editable():
            return
        r, c = self.selected
        if self.values[r][c] or self.notes[r][c]:
            self._remember(r, c)
            self.values[r][c] = 0
            self.notes[r][c] = set()
            self._after_move()

    def undo(self):
        if self.history and not self.solved:
            r, c, value, notes = self.history.pop()
            self.values[r][c], self.notes[r][c] = value, notes
            self.selected = (r, c)
            self._after_move()

    def hint(self):
        """Fill one empty or wrong cell, preferring the selected one."""
        if self.solved:
            return
        solution = get_solution(self.board)
        if solution is None:
            self.message = "This puzzle has no solution."
            return
        cells = [(r, c) for r, row in enumerate(solution)
                 for c, value in enumerate(row) if self.values[r][c] != value]
        if not cells:
            return
        r, c = self.selected if self.selected in cells else cells[0]
        self._remember(r, c)
        self.values[r][c] = solution[r][c]
        self.notes[r][c] = set()
        self.selected = (r, c)
        self.hints += 1
        self._after_move()

    def _after_move(self):
        if rules.is_solved(self.board, self.values):
            self.solved = True
            self.selected = None
            used = f" Hints used: {self.hints}." if self.hints else ""
            self.message = f"You solved it in {self._clock()}!{used}"
        elif self.conflicts():
            self.message = "Red cells break a rule."
        else:
            self.message = "Keep going."

    def update(self, dt):
        if not self.solved:
            self.seconds += dt

    # ---------- input ----------

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            name = next((n for n, rect in self.buttons.items()
                         if rect.collidepoint(self.mouse)), None)
            if name:
                self._press(name)
            else:
                self._click_board()
        elif event.type == pygame.KEYDOWN:
            self._key(event)

    def _press(self, name):
        if isinstance(name, int):
            self.enter(name)
        elif name in ("previous", "next"):
            self.load(self.index + (1 if name == "next" else -1))
        elif name == "restart":
            self.load(self.index)
        elif name == "notes":
            self.note_mode = not self.note_mode
        elif name == "erase":
            self.erase()
        elif name == "undo":
            self.undo()
        elif name == "hint":
            self.hint()

    def _key(self, event):
        keys = {pygame.K_n: "notes", pygame.K_BACKSPACE: "erase", pygame.K_DELETE: "erase",
                pygame.K_u: "undo", pygame.K_r: "restart", pygame.K_h: "hint",
                pygame.K_LEFTBRACKET: "previous", pygame.K_RIGHTBRACKET: "next"}
        moves = {pygame.K_UP: (-1, 0), pygame.K_DOWN: (1, 0),
                 pygame.K_LEFT: (0, -1), pygame.K_RIGHT: (0, 1)}
        if event.key in keys:
            self._press(keys[event.key])
        elif event.key in moves:
            r, c = self.selected or (0, 0)
            dr, dc = moves[event.key] if self.selected else (0, 0)
            self.selected = (min(max(r + dr, 0), len(self.values) - 1),
                             min(max(c + dc, 0), len(self.values[0]) - 1))
        elif event.unicode and event.unicode in "123456789":
            self.enter(int(event.unicode))

    def _grid_shape(self):
        rows, cols = len(self.values), len(self.values[0])
        size = min(BOARD_AREA.width // cols, BOARD_AREA.height // rows)
        x0 = BOARD_AREA.centerx - size * cols // 2
        y0 = BOARD_AREA.centery - size * rows // 2
        return rows, cols, size, x0, y0

    def _click_board(self):
        rows, cols, size, x0, y0 = self._grid_shape()
        c, r = int((self.mouse[0] - x0) // size), int((self.mouse[1] - y0) // size)
        if 0 <= r < rows and 0 <= c < cols:
            self.selected = (r, c)

    # ---------- drawing ----------

    def _clock(self):
        minutes, seconds = divmod(int(self.seconds), 60)
        return f"{minutes:02}:{seconds:02}"

    def _button(self, surface, name, label, rect, active=False, colour=theme.BLUE):
        hover = rect.collidepoint(self.mouse)
        fill = colour if active else theme.CARD_EDGE if hover else theme.CARD
        pygame.draw.rect(surface, fill, rect, border_radius=10)
        pygame.draw.rect(surface, theme.CARD_EDGE, rect, 1, border_radius=10)
        theme.text(surface, label, rect.center, 18,
                   theme.INK if active else theme.TEXT, True, "center")
        self.buttons[name] = rect

    def draw(self, surface):
        self.buttons = {}
        self._button(surface, "previous", "<", pygame.Rect(32, 96, 40, 40))
        theme.text(surface, f"{self.board.name}  ({self.index + 1}/{len(self.puzzles)})",
                   (186, 116), 16, anchor="center")
        self._button(surface, "next", ">", pygame.Rect(300, 96, 40, 40))
        theme.card(surface, pygame.Rect(32, 150, 640, 634))
        self._draw_grid(surface)
        theme.text(surface, "No repeats in a region. Equal numbers never touch, even diagonally.",
                   (352, 756), 15, theme.MUTED, anchor="center")
        self._draw_panel(surface)

    def _draw_grid(self, surface):
        # The shared painter draws regions and clues; numbers are added here.
        draw_board(surface, self.board, self.board.givens, BOARD_AREA)
        rows, cols, size, x0, y0 = self._grid_shape()
        bad = self.conflicts()
        for r in range(rows):
            for c in range(cols):
                box = pygame.Rect(x0 + c * size, y0 + r * size, size, size)
                inner = box.inflate(-10, -10)
                value, clue = self.values[r][c], self.board.givens[r][c]
                if value and not clue:
                    theme.text(surface, value, box.center, int(size * 0.52),
                               theme.INK, True, "center")
                for note in self.notes[r][c]:
                    spot = (inner.x + ((note - 1) % 3 * 2 + 1) * inner.width // 6,
                            inner.y + ((note - 1) // 3 * 2 + 1) * inner.height // 6)
                    theme.text(surface, note, spot, max(12, int(size * 0.2)),
                               theme.INK, anchor="center")
                if (r, c) in bad:
                    pygame.draw.rect(surface, theme.RED, box.inflate(-4, -4), 5,
                                     border_radius=8)
                if (r, c) == self.selected:
                    pygame.draw.rect(surface, theme.INK, box.inflate(-14, -14), 3,
                                     border_radius=8)

    def _draw_panel(self, surface):
        theme.card(surface, PANEL)
        x = PANEL.x + 32
        theme.text(surface, "Time", (x, 172), 15, theme.MUTED)
        theme.text(surface, self._clock(), (x, 194), 34, bold=True)

        colour = (theme.GREEN if self.solved
                  else theme.RED if self.conflicts() else theme.TEXT)
        theme.text(surface, self.message, (PANEL.centerx, 266), 17, colour, self.solved,
                   "center")

        for n in range(1, self.largest_region() + 1):
            rect = pygame.Rect(x + (n - 1) % 5 * 98, 298 + (n - 1) // 5 * 66, 88, 56)
            self._button(surface, n, str(n), rect)

        self._button(surface, "notes", "Notes: on" if self.note_mode else "Notes: off",
                     pygame.Rect(x, 442, 150, 46), self.note_mode, theme.YELLOW)
        self._button(surface, "erase", "Erase", pygame.Rect(x + 165, 442, 150, 46))
        self._button(surface, "undo", "Undo", pygame.Rect(x + 330, 442, 150, 46))
        self._button(surface, "hint", "Hint", pygame.Rect(x, 504, 480, 46))
        self._button(surface, "restart", "Restart puzzle", pygame.Rect(x, 690, 480, 46))
        theme.text(surface, "Keys: numbers, arrows, Backspace, N, U, H, R, [ ], Tab",
                   (PANEL.centerx, 760), 14, theme.MUTED, anchor="center")