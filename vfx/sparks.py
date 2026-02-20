from core.elements import Element
from core.scene import RenderEntry
from utils.extraMath import advance
from utils.image import colorkey
from entity.group import EntityGroups
import pygame
import math

@EntityGroups.register('spark')
class Spark(Element):
    def __init__(self, type, pos, angle, speed=250, size=(6, 1), decay=3.0, color=(255, 255, 255), z=0):
        super().__init__()
        self.pos = list(pos)
        if (len(size) == 2):
            size = (size[0], size[1], size[0], size[1])

        self.size = tuple(size)

        self.angle = angle
        self.speed = speed

        self.color = color
        self.decay = decay * self.speed

        # Sparks do not have any uniform support yet.
        self.entry = RenderEntry(None, self.pos, (0, 100), z)

    def generatePoints(self):
        return [
            advance([0, 0], self.angle, self.speed * 0.01 * self.size[0]),
            advance([0, 0], self.angle + math.pi * 0.5, self.speed * 0.01 * self.size[1]),
            advance([0, 0], self.angle + math.pi, self.speed * 0.01 * self.size[2]),
            advance([0, 0], self.angle - math.pi * 0.5, self.speed * 0.01 * self.size[3]),
        ]

    def update(self, dt):
        self.speed -= self.decay * dt
        if self.speed <= 0:
            return True

        advance(self.pos, self.angle, self.speed * dt)

    def render(self, scene, cam, entityDB, sw, sh):
        op = cam.offset(self.pos)
        if (op[0] >= 0 and op[0] <= sw and op[1] >= 0 and op[1] <= sh):
            surf = pygame.Surface((self.size[0] * 2, self.size[1] * 2))
            pygame.draw.polygon(surf, self.color, self.generatePoints())
            self.entry.image = surf
            self.entry.pos = op
            scene.addRender(self.entry)