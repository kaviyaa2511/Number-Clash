"""Comparison strip under the two boards.

Owner: Member C

Everything shown here comes from the two runs. Nothing is hard-coded.
"""

import pygame

from ui import theme


def _bars(surface, runners, x, y, label, values, unit):
    theme.text(surface, label, (x, y), 15, theme.MUTED)
    largest = max(values) or 1
    for i, (runner, value) in enumerate(zip(runners, values)):
        top = y + 28 + i * 24
        pygame.draw.rect(surface, theme.CARD_EDGE, (x, top, 190, 12), border_radius=6)
        pygame.draw.rect(surface, runner.accent,
                         (x, top, max(6, int(190 * value / largest)), 12), border_radius=6)
        shown = f"{value:,}" if unit == "" else f"{value:.2f} {unit}"
        theme.text(surface, shown, (x + 202, top + 6), 14, anchor="midleft")


def draw_comparison(surface, runners, rect):
    theme.card(surface, rect)
    a, b = runners
    if not (a.done and b.done and a.solved and b.solved):
        theme.text(surface, "The comparison appears when both solvers finish.",
                   rect.center, 17, theme.MUTED, anchor="center")
        return
    nodes = [r.stats.get("nodes", 0) for r in runners]
    _bars(surface, runners, rect.x + 24, rect.y + 12, "Nodes explored", nodes, "")
    if a.millis is None:
        return
    _bars(surface, runners, rect.x + 360, rect.y + 12, "Solve time, no animation",
          [a.millis, b.millis], "ms")

    fewer = min(runners, key=lambda r: r.stats.get("nodes", 0))
    faster = min(runners, key=lambda r: r.millis)
    first = ("Both explored the same number of nodes" if nodes[0] == nodes[1]
             else f"Fewer nodes: {fewer.title}")
    theme.text(surface, first, (rect.x + 720, rect.y + 26), 18, bold=True)
    theme.text(surface, f"Faster on this puzzle: {faster.title}", (rect.x + 720, rect.y + 56), 18,
               faster.accent, True)
