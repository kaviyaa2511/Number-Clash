"""Buttons, speed slider and keyboard shortcuts.

Owner: Member B

Space play/pause, Right step, R restart, F finish,
Up/Down speed, [ and ] change puzzle.
"""

import pygame

from ui import theme

SPEEDS = [1, 2, 5, 10, 25, 50, 100, 250, 1000]  # solver events per second
KEYS = {pygame.K_SPACE: "play", pygame.K_RIGHT: "step", pygame.K_r: "restart",
        pygame.K_f: "finish", pygame.K_UP: "faster", pygame.K_DOWN: "slower",
        pygame.K_LEFTBRACKET: "previous", pygame.K_RIGHTBRACKET: "next"}


class Controls:
    def __init__(self):
        self.mouse = (0, 0)
        self.speed = 3
        self.dragging = False
        self.buttons = {
            "previous": pygame.Rect(32, 96, 40, 40),
            "next": pygame.Rect(300, 96, 40, 40),
            "play": pygame.Rect(372, 96, 120, 40),
            "step": pygame.Rect(504, 96, 100, 40),
            "restart": pygame.Rect(616, 96, 110, 40),
            "finish": pygame.Rect(738, 96, 100, 40),
        }
        self.track = pygame.Rect(930, 113, 210, 6)
        self.reset()

    def reset(self):
        self.playing = False
        self.finishing = False
        self.budget = 0.0

    def stop(self):
        self.playing = self.finishing = False

    def handle(self, event):
        """Apply playback changes here; return anything the app must do."""
        action = None
        if event.type == pygame.KEYDOWN:
            action = KEYS.get(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.track.inflate(16, 30).collidepoint(self.mouse):
                self.dragging = True
                self._drag()
            else:
                action = next((name for name, rect in self.buttons.items()
                               if rect.collidepoint(self.mouse)), None)
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._drag()

        if action == "play":
            self.playing = not self.playing
            self.finishing = False
        elif action == "finish":
            self.finishing = True
        elif action == "step":
            self.stop()
        elif action == "faster":
            self.speed = min(self.speed + 1, len(SPEEDS) - 1)
        elif action == "slower":
            self.speed = max(self.speed - 1, 0)
        return action

    def _drag(self):
        part = (self.mouse[0] - self.track.x) / self.track.width
        self.speed = round(min(max(part, 0), 1) * (len(SPEEDS) - 1))

    def due_events(self, dt):
        if not self.playing:
            return 0
        self.budget += dt * SPEEDS[self.speed]
        count = int(self.budget)
        self.budget -= count
        return count

    def draw(self, surface, puzzle_name):
        labels = {"previous": "<", "next": ">", "play": "Pause" if self.playing else "Play",
                  "step": "Step", "restart": "Restart", "finish": "Finish"}
        for name, rect in self.buttons.items():
            hover = rect.collidepoint(self.mouse)
            fill = theme.BLUE if name == "play" else theme.CARD_EDGE if hover else theme.CARD
            pygame.draw.rect(surface, fill, rect, border_radius=10)
            pygame.draw.rect(surface, theme.CARD_EDGE, rect, 1, border_radius=10)
            theme.text(surface, labels[name], rect.center, 17,
                       theme.INK if name == "play" else theme.TEXT, True, "center")
        theme.text(surface, puzzle_name, (186, 116), 16, anchor="center")
        theme.text(surface, "Speed", (866, 116), 15, theme.MUTED, anchor="midleft")
        pygame.draw.rect(surface, theme.CARD_EDGE, self.track, border_radius=3)
        x = self.track.x + self.track.width * self.speed // (len(SPEEDS) - 1)
        pygame.draw.circle(surface, theme.BLUE, (x, self.track.centery), 11)
        theme.text(surface, f"{SPEEDS[self.speed]} steps/s", (1248, 116), 15, anchor="midright")
