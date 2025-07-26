from core.scene import RenderEntry
from core.elements import Element
from tile.tilemap import Tilemap
import pygame

@Tilemap.registers(['stone', 'grass', 'test'])
class Tile(Element):
    def __init__(self, type, varient, tilemap, pos):
        super().__init__()
        varientConfig = tilemap.tileConfigs[type][varient]
        config = tilemap.tileConfigs[type]['config']
        self.pos = pos
        self.worldPos = (pos[0] * tilemap.tilesize, pos[1] * tilemap.tilesize)
        self.type = type
        self.varient = varient
        self.bounceFactor = config['bounce']

        self.animations = {key: anim.copy() for key, anim in varientConfig['animations'].items()}
        self.assets = varientConfig['assets']
        self.action = config['default']
        self.source = config['source']
        if self.source == 'assets':
            self.entry = RenderEntry(self.assets[self.action], (self.pos[0] * tilemap.tilesize, self.pos[1] * tilemap.tilesize), (0,), -1)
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
        scene.addRender(self.entry)
