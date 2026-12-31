"""Colours, fonts and small drawing helpers. Change the look here.

Owner: Member A
"""

from functools import lru_cache

import pygame

SIZE = (1280, 800)
BG = (15, 18, 32)
CARD = (26, 31, 51)
CARD_EDGE = (48, 56, 86)
TEXT = (236, 239, 250)
MUTED = (146, 155, 186)
INK = (22, 26, 44)
BLUE = (88, 166, 255)
PURPLE = (184, 134, 255)
GREEN = (52, 199, 123)
RED = (240, 82, 96)
YELLOW = (255, 196, 61)

# Region colours. Neighbouring regions never share one.
REGIONS = [
    (255, 179, 186), (255, 215, 160), (250, 240, 160), (186, 237, 190),
    (170, 226, 240), (186, 204, 255), (218, 190, 250), (245, 190, 230),
]


@lru_cache(maxsize=None)
def font(size, bold=False):
    return pygame.font.SysFont("segoeui,helveticaneue,arial,dejavusans", size, bold=bold)


def text(surface, value, position, size=16, colour=TEXT, bold=False, anchor="topleft"):
    image = font(size, bold).render(str(value), True, colour)
    rect = image.get_rect(**{anchor: position})
    surface.blit(image, rect)
    return rect


def card(surface, rect, edge=CARD_EDGE):
    pygame.draw.rect(surface, CARD, rect, border_radius=14)
    pygame.draw.rect(surface, edge, rect, 1, border_radius=14)


def badge(surface, value, centre, colour):
    image = font(14, True).render(value, True, INK)
    rect = image.get_rect(center=centre)
    pygame.draw.rect(surface, colour, rect.inflate(24, 10), border_radius=14)
    surface.blit(image, rect)
