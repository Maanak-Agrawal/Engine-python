from core.scene import RenderEntry
from core.elements import Element
from tile.tilemap import Tilemap
from enum import auto, IntFlag
import pygame

class Tile(IntFlag):
    NONE = 0
    SOLID = auto()
    LIQUID = auto()
    PHYSICS = auto()
    TRAP = auto()


@Tilemap.registers(['stone', 'grass', 'test'])
class Tile(Element):
    def __init__(self, type, varient, tilemap, pos):
        super().__init__()
        config = tilemap.tileConfigs[type][varient]
        self.pos = pos
        self.worldPos = (pos[0] * tilemap.tilesize, pos[1] * tilemap.tilesize)
        self.type = type
        self.varient = varient
        self.bounceFactor = config['bounce']

        self.animations = {key: anim.copy() for key, anim in config['animations'].items()}
        self.assets = config['assets']
        self.action = config['default']
        self.source = config['source']
        if self.source == 'assets':
            self.entry = RenderEntry(self.assets[self.action].img(), (self.pos[0] * tilemap.tilesize, self.pos[1] * tilemap.tilesize), (0,), -1)
        else:
            self.entry = RenderEntry(self.animations[self.action].img(), (self.pos[0] * tilemap.tilesize, self.pos[1] * tilemap.tilesize), (0,), -1)

    @property
    def bounce(self):
        if isinstance(self.bounceFactor, (list, tuple)):
            return self.bounceFactor
        else:
            return (self.bounceFactor, self.bounceFactor)

    def rect(self, tilesize):        
        return pygame.Rect(self.worldPos[0], self.worldPos[1], tilesize, tilesize)

    def processVel(self, entity):
        v = entity.vel
        b = self.bounce
        return (v[0] * -b[0], v[1] * -b[1])

    def update(self, dt):
        if (self.source == 'animation'):
            self.animations[self.action].update(dt)
        return False

    def render(self, scene, cam):
        self.entry.pos = cam.offset(self.worldPos)
        scene.addBatch(self.entry)
