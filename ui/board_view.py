"""Draws one solver panel: the coloured board and its live numbers.

Owner: Member A
"""

from functools import lru_cache

import pygame

from ui import theme

FLASH = {"place": theme.GREEN, "remove": theme.RED, "prune": theme.RED,
         "expand": theme.YELLOW, "solved": theme.GREEN}


@lru_cache(maxsize=None)
def _colouring(regions):
    """Give each region a colour that none of its neighbours has."""
    n = len(regions)
    touching = {}
    for r in range(n):
        for c in range(len(regions[r])):
            found = touching.setdefault(regions[r][c], set())
            for rr in range(max(0, r - 1), min(n, r + 2)):
                for cc in range(max(0, c - 1), min(len(regions[r]), c + 2)):
                    if regions[rr][cc] != regions[r][c]:
                        found.add(regions[rr][cc])
    colours = {}
    for region in sorted(touching, key=lambda k: -len(touching[k])):
        used = {colours[o] for o in touching[region] if o in colours}
        free = [i for i in range(len(theme.REGIONS)) if i not in used]
        counts = list(colours.values())
        colours[region] = min(free or range(len(theme.REGIONS)), key=counts.count)
    return colours


def draw_board(surface, board, grid, rect, highlight=None, kind=None):
    regions = board.regions
    rows, cols = len(regions), len(regions[0])
    cell = min(rect.width // cols, rect.height // rows)
    x0 = rect.centerx - cell * cols // 2
    y0 = rect.centery - cell * rows // 2
    colours = _colouring(tuple(map(tuple, regions)))

    for r in range(rows):
        for c in range(cols):
            box = pygame.Rect(x0 + c * cell, y0 + r * cell, cell, cell)
            pygame.draw.rect(surface, theme.REGIONS[colours[regions[r][c]]], box)
            pygame.draw.rect(surface, (120, 125, 150), box, 1)
            clue = board.givens[r][c]
            if clue:
                pygame.draw.circle(surface, theme.INK, box.center, int(cell * 0.34))
                theme.text(surface, clue, box.center, int(cell * 0.46),
                           (255, 255, 255), True, "center")
            elif grid[r][c]:
                theme.text(surface, grid[r][c], box.center, int(cell * 0.52),
                           theme.INK, True, "center")

    if highlight:
        r, c = highlight
        box = pygame.Rect(x0 + c * cell, y0 + r * cell, cell, cell)
        pygame.draw.rect(surface, FLASH.get(kind, theme.YELLOW), box.inflate(-4, -4), 5,
                         border_radius=8)

    # Thick lines between regions and around the grid
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * cell, y0 + r * cell
            if c + 1 < cols and regions[r][c] != regions[r][c + 1]:
                pygame.draw.line(surface, theme.INK, (x + cell, y), (x + cell, y + cell), 5)
            if r + 1 < rows and regions[r][c] != regions[r + 1][c]:
                pygame.draw.line(surface, theme.INK, (x, y + cell), (x + cell, y + cell), 5)
    pygame.draw.rect(surface, theme.INK, (x0, y0, cell * cols, cell * rows), 5)


def draw_panel(surface, runner, rect):
    theme.card(surface, rect)
    pygame.draw.rect(surface, runner.accent, (rect.x + 20, rect.y + 18, 6, 26), border_radius=3)
    theme.text(surface, runner.title, (rect.x + 36, rect.y + 16), 22, bold=True)
    theme.badge(surface, runner.status, (rect.right - 90, rect.y + 31), runner.status_colour)

    area = pygame.Rect(rect.x + 20, rect.y + 58, rect.width - 40, 352)
    draw_board(surface, runner.board, runner.grid, area, runner.cell, runner.kind)
    theme.text(surface, runner.message, (rect.centerx, rect.y + 428), 15, theme.MUTED,
               anchor="center")

    labels = (("Nodes", "nodes"), ("Pruned", "pruned"),
              ("Max depth", "max_depth"), ("Peak queue", "peak_queue"))
    width = (rect.width - 40) // 4
    for i, (label, key) in enumerate(labels):
        x = rect.x + 20 + i * width + width // 2
        theme.text(surface, f"{runner.stats.get(key, 0):,}", (x, rect.y + 465), 26,
                   runner.accent, True, "center")
        theme.text(surface, label, (x, rect.y + 494), 14, theme.MUTED, anchor="center")
