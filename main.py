"""Starts the simulation.

Owner: Member A

Run:  python main.py          (your own solvers)
      python main.py --demo   (fake events, only to preview the screen)
"""

import sys
from pathlib import Path

import pygame

from core.board import load_puzzles
from solvers import backtracking, branch_and_bound
from ui import demo, theme
from ui.compare import draw_comparison
from ui.controls import Controls
from ui.board_view import draw_panel
from ui.runner import Runner

PUZZLES = Path(__file__).parent / "puzzles" / "puzzles.json"


class App:
    def __init__(self, demo_mode=False):
        self.demo_mode = demo_mode
        self.puzzles = load_puzzles(PUZZLES)
        self.index = 0
        self.controls = Controls()
        self.load()

    def load(self):
        board = self.puzzles[self.index]
        first = demo.solve if self.demo_mode else backtracking.solve
        second = demo.solve if self.demo_mode else branch_and_bound.solve
        self.runners = [
            Runner("Backtracking", "Member B", first, board, theme.BLUE),
            Runner("Branch and Bound", "Member C", second, board, theme.PURPLE),
        ]
        self.controls.reset()

    def act(self, action):
        if action == "restart":
            self.load()
        elif action in ("previous", "next"):
            self.index = (self.index + (1 if action == "next" else -1)) % len(self.puzzles)
            self.load()
        elif action == "step":
            for runner in self.runners:
                runner.advance(1)

    def update(self, dt):
        if self.controls.finishing:
            for runner in self.runners:
                runner.advance(3000)  # in chunks, so the window stays responsive
        else:
            count = self.controls.due_events(dt)
            for runner in self.runners:
                runner.advance(count)
        for runner in self.runners:
            runner.tick(dt)
            if runner.done and runner.solved and runner.millis is None and not self.demo_mode:
                runner.measure()
        if all(runner.done for runner in self.runners):
            self.controls.stop()

    def draw(self, surface):
        surface.fill(theme.BG)
        board = self.puzzles[self.index]
        theme.text(surface, "Number Clash", (32, 20), 30, bold=True)
        theme.text(surface, "Tectonic puzzle: Backtracking vs Branch and Bound", (32, 60), 16, theme.MUTED)
        self.controls.draw(surface, f"{board.name}  ({self.index + 1}/{len(self.puzzles)})")
        for runner, x in zip(self.runners, (32, 656)):
            draw_panel(surface, runner, pygame.Rect(x, 150, 592, 520))
        draw_comparison(surface, self.runners, pygame.Rect(32, 686, 1216, 98))
        if self.demo_mode:
            theme.badge(surface, "DEMO: fake events, not a real solver", (640, 34), theme.RED)


def main():
    pygame.init()
    pygame.display.set_caption("Number Clash")
    window = pygame.display.set_mode((1280, 800), pygame.RESIZABLE)
    canvas = pygame.Surface(theme.SIZE)
    app = App("--demo" in sys.argv)
    clock = pygame.time.Clock()
    while True:
        dt = clock.tick(60) / 1000
        # The fixed-size canvas is scaled to the window, keeping its shape.
        width, height = window.get_size()
        scale = min(width / theme.SIZE[0], height / theme.SIZE[1])
        size = (int(theme.SIZE[0] * scale), int(theme.SIZE[1] * scale))
        offset = ((width - size[0]) // 2, (height - size[1]) // 2)
        mouse = pygame.mouse.get_pos()
        app.controls.mouse = ((mouse[0] - offset[0]) / scale, (mouse[1] - offset[1]) / scale)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            app.act(app.controls.handle(event))
        app.update(dt)
        app.draw(canvas)
        window.fill(theme.BG)
        window.blit(pygame.transform.smoothscale(canvas, size), offset)
        pygame.display.flip()


if __name__ == "__main__":
    main()
