import pygame
import time
import math
from core.elements import Element
from core.scene import RenderEntry
from utils.extraMath import distance
from entity.group import EntityGroups
from utils.image import colorkey

ROPE_ITERATIONS = 5

class Point:
    def __init__(self, pos, locked=False):
        self.pos = list(pos)
        self.prevPos = list(pos)
        self.acceleration = [0.0, 0.0]
        self.locked = locked

    def applyForce(self, fx, fy):
        if not self.locked:
            self.acceleration[0] += fx
            self.acceleration[1] += fy

    def update(self, dt):
        if self.locked:
            return

        vx = self.pos[0] - self.prevPos[0]
        vy = self.pos[1] - self.prevPos[1]

        nextX = self.pos[0] + vx + self.acceleration[0] * dt * dt
        nextY = self.pos[1] + vy + self.acceleration[1] * dt * dt

        self.prevPos = self.pos[:]
        self.pos[0] = nextX
        self.pos[1] = nextY
        self.acceleration = [0.0, 0.0]

class Segment:
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2
        self.length = distance(p1.pos, p2.pos)

    def solve(self):
        dx = self.p2.pos[0] - self.p1.pos[0]
        dy = self.p2.pos[1] - self.p1.pos[1]
        dist = math.hypot(dx, dy)
        if dist == 0:
            return

        diff = (self.length - dist) / dist
        offsetX = dx * 0.5 * diff
        offsetY = dy * 0.5 * diff

        if not self.p1.locked:
            self.p1.pos[0] -= offsetX
            self.p1.pos[1] -= offsetY
        if not self.p2.locked:
            self.p2.pos[0] += offsetX
            self.p2.pos[1] += offsetY

@EntityGroups.register('rope')
class Rope(Element):
    def __init__(self, type, pointPositions, color=(255, 255, 255), z=0, hz=144, lockStart=False, lockEnd=False):
        super().__init__()
        self.type = type
        self.color = color
        self.z = z
        self.hz = hz
        self.updateTimer = time.time()

        self.points = []
        for i, pos in enumerate(pointPositions):
            locked = (i == 0 and lockStart) or (i == len(pointPositions) - 1 and lockEnd)
            self.points.append(Point(pos, locked))

        self.segments = [
            Segment(self.points[i], self.points[i + 1])
            for i in range(len(self.points) - 1)
        ]

    @property
    def naturalLength(self):
        # Sum of resting lengths of all segments
        return sum(segment.length for segment in self.segments)

    @property
    def currentLength(self):
        # Sum of current distances between points (stretched length)
        return sum(distance(segment.p1.pos, segment.p2.pos) for segment in self.segments)

    def pointInfo(self, index):
        # Wrap negative indices
        if index < 0:
            index += len(self.points)
        if index < 0 or index >= len(self.points):
            return None

        pos = tuple(self.points[index].pos)
        if index > 0:
            # Angle from previous point to current point
            prevPos = self.points[index - 1].pos
            angle = math.atan2(pos[1] - prevPos[1], pos[0] - prevPos[0])
        elif index < len(self.points) - 1:
            # Angle from current point to next point
            nextPos = self.points[index + 1].pos
            angle = math.atan2(nextPos[1] - pos[1], nextPos[0] - pos[0])
        else:
            angle = 0.0
        return (pos, angle)

    def toggleLock(self, index, locked=True):
        if index < 0 or index >= len(self.points):
            return
        self.points[index].locked = locked

    def update(self, dt):
        now = time.time()
        if dt < 1 / self.hz:
            return
        self.updateTimer = now

        for point in self.points:
            point.update(dt)

        for _ in range(ROPE_ITERATIONS):
            for segment in self.segments:
                segment.solve()

    def impulse(self, force):
        for point in self.points:
            point.applyForce(force[0], force[1])

    # needs these parameters so we can just throw it into entityGroups
    def render(self, scene, cam, entityDB, sw, sh):
        surf = pygame.Surface((self.currentLength, self.currentLength))

        anchor = self.points[0].pos

        for segment in self.segments:
            # so how do i convert down into the currentLength space?
            pos1 = (segment.p1.pos[0] - anchor[0], segment.p1.pos[1] - anchor[1])
            pos2 = (segment.p2.pos[0] - anchor[1], segment.p2.pos[1] - anchor[1])
            pygame.draw.line(surf, self.color, pos1, pos2, 2)

        scene.addRender(RenderEntry(surf, self.segments[0].p1.pos, (0, 100), self.z))
