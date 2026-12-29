"""Play, pause, step and speed.

Owner: Member B
"""

import pygame


class Controls:
    def __init__(self):
        # TODO: paused flag and steps per second
        raise NotImplementedError

    def handle(self, event):
        # TODO: space = play/pause, right arrow = step, up/down = speed, R = restart
        raise NotImplementedError

    def should_advance(self, dt):
        # TODO: return True when the next solver event is due
        raise NotImplementedError
