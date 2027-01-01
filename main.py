"""Starts the simulation.

Owner: Member A

Run:  python main.py          (solvers; press Tab to play)
      python main.py --demo   (fake events, only to preview the screen)
"""

import sys

import pygame

from core.generator import generate
from solvers import backtracking, branch_and_bound
from ui import demo, theme
from ui.compare import draw_comparison
from ui.controls import Controls
from ui.board_view import draw_panel
from ui.play import PlayScreen
from ui.runner import Runner

SIZES = (4, 5, 6, 7)
MODE_BUTTON = pygame.Rect(1048, 24, 200, 42)  # switches between the two screens
NEW_BUTTON = pygame.Rect(868, 24, 165, 42)


class App:
    def __init__(self, demo_mode=False):
        self.demo_mode = demo_mode
        self.puzzles = [generate(n) for n in SIZES]  # new on every start
        self.index = 0
        self.controls = Controls()
        self.load()
        self.play = PlayScreen(self.puzzles)
        self.playing_mode = False

    def load(self):
        board = self.puzzles[self.index]
        first = demo.solve if self.demo_mode else backtracking.solve
        second = demo.solve if self.demo_mode else branch_and_bound.solve
        self.runners = [
            Runner("Backtracking", "Member B", first, board, theme.BLUE),
            Runner("Branch and Bound", "Member C", second, board, theme.PURPLE),
        ]
        self.controls.reset()

    def new_puzzle(self):
        """Replace the puzzle on screen with a new one of the same size."""
        index = self.play.index if self.playing_mode else self.index
        self.puzzles[index] = generate(SIZES[index])  # the play screen shares this list
        if index == self.index:
            self.load()
        if index == self.play.index:
            self.play.load(index)

    def toggle_mode(self):
        """Switch screens, staying on the same puzzle."""
        self.controls.stop()
        self.controls.dragging = False
        if self.playing_mode:
            if self.play.index != self.index:
                self.index = self.play.index
                self.load()
        elif self.play.index != self.index:
            self.play.load(self.index)  # same puzzle keeps the player's progress
        self.playing_mode = not self.playing_mode

    def handle(self, event):
        clicked = (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                   and MODE_BUTTON.collidepoint(self.controls.mouse))
        new = (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
               and NEW_BUTTON.collidepoint(self.controls.mouse))
        if clicked or (event.type == pygame.KEYDOWN and event.key == pygame.K_TAB):
            self.toggle_mode()
        elif new or (event.type == pygame.KEYDOWN and event.key == pygame.K_g):
            self.new_puzzle()
        elif self.playing_mode:
            self.play.mouse = self.controls.mouse
            self.play.handle(event)
        else:
            self.act(self.controls.handle(event))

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
        if self.playing_mode:
            self.play.update(dt)
            return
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
        theme.text(surface, "Number Clash", (32, 20), 30, bold=True)
        subtitle = ("Play the puzzle yourself" if self.playing_mode
                    else "Tectonic puzzle: Backtracking vs Branch and Bound")
        theme.text(surface, subtitle, (32, 60), 16, theme.MUTED)
        hover = MODE_BUTTON.collidepoint(self.controls.mouse)
        pygame.draw.rect(surface, theme.CARD_EDGE if hover else theme.CARD, MODE_BUTTON, border_radius=10)
        pygame.draw.rect(surface, theme.CARD_EDGE, MODE_BUTTON, 1, border_radius=10)
        label = "Watch solvers (Tab)" if self.playing_mode else "Play it yourself (Tab)"
        theme.text(surface, label, MODE_BUTTON.center, 16, theme.TEXT, True, "center")
        hover = NEW_BUTTON.collidepoint(self.controls.mouse)
        pygame.draw.rect(surface, theme.CARD_EDGE if hover else theme.CARD, NEW_BUTTON, border_radius=10)
        pygame.draw.rect(surface, theme.CARD_EDGE, NEW_BUTTON, 1, border_radius=10)
        theme.text(surface, "New puzzle (G)", NEW_BUTTON.center, 16, theme.TEXT, True, "center")
        if self.playing_mode:
            self.play.mouse = self.controls.mouse
            self.play.draw(surface)
            return
        board = self.puzzles[self.index]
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
            app.handle(event)
        app.update(dt)
        app.draw(canvas)
        window.fill(theme.BG)
        window.blit(pygame.transform.smoothscale(canvas, size), offset)
        pygame.display.flip()


if __name__ == "__main__":
    main()