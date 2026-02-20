from core.elements import Element
from core.scene import RenderEntry
from entity.group import EntityGroups
from utils.extraMath import normalize
from utils.image import colorkey
import math
import pygame

PARTICLE_FUNCS = {'init': {}, 'behavior': {}}

def particleInit(argument):
    def decorator(func):
        PARTICLE_FUNCS['init'][argument] = func
        return func
    return decorator

def particleBehavior(argument):
    def decorator(func):
        PARTICLE_FUNCS['behavior'][argument] = func
        return func
    return decorator

@particleInit('idle')
def init(argument):
    pass

@particleBehavior('idle')
def behave(self, dt):
    pass

@particleBehavior('test')
def behave(self, dt):
    self.vel[0] -= math.sin(self.e['Window'].time * 0.001) * 0.1
    self.vel[1] -= math.cos(self.e['Window'].time * 0.001) * 0.1


@EntityGroups.register('particle')
class Particle(Element):
    def __init__(self, pType, pos, vel=(0, 0), decayRate=1.0, behavior='idle', skip=0, colors=None, colision=False, bounce=0.5, z=0):
        super().__init__()
        self.type = pType
        self.behavior = behavior
        self.pos = list(pos)
        self.vel = list(vel)

        self.collision = colision
        self.bounce = bounce
        
        self.acceleration = [0, 0]
        self.velocityCaps = [99999, 99999]
        self.velocityNormalization = [0, 0]
        self.nextMovement = [0, 0]

        self.decayRate = decayRate
        # self.animation = self.e['EntityDB'].config[self.type]['animations'].copy()

        self.color = colors

        if (self.color):
            # COLOR PALLETE SWAP HERE (not implemented yet)
            pass
        
        # Will not be utilizing any uniforms for now.
        self.entry = RenderEntry(None, self.pos, (0, 100), z)

        # self.animation.update(skip)
        PARTICLE_FUNCS['init'][behavior](self)
    
    def update(self, dt=None):
        if not dt:
            dt = self.e['Window'].dt
        
        # self.animation.update(dt * self.decayRate)
        PARTICLE_FUNCS['behavior'][self.behavior](self, dt)

        self.nextMovement[0] += self.vel[0] * dt
        self.nextMovement[1] += self.vel[1] * dt

        # handle movement & physics
        self.pos[0] += self.nextMovement[0]
        self.pos[1] += self.nextMovement[1]

        if (self.collision):
            # handle collisions with tiles
            tilemap = self.e['Tilemap']
            for tile in tilemap.nearby(self.pos, 'phsyics'):
                tRect = tile.rect(tilemap.tilesize)
                if (tRect.collidepoint(self.pos[0], self.pos[1])):
                    # handle collision response
                    if (self.nextMovement[0] > 0):
                        self.pos[0] = tRect.left
                        self.vel[0] *= -self.bounce
                        tile.processVel(self)
                    if (self.nextMovement[0] < 0):
                        self.pos[0] = tRect.right
                        self.vel[0] *= -self.bounce
                        tile.processVel(self)
                    if (self.nextMovement[1] > 0):
                        self.pos[1] = tRect.top
                        self.vel[1] *= -self.bounce
                        tile.processVel(self)
                    if (self.nextMovement[1] < 0):
                        self.pos[1] = tRect.bottom
                        self.vel[1] *= -self.bounce
                        tile.processVel(self)

        self.vel[0] = max(-self.velocityCaps[0], min(self.velocityCaps[0], self.vel[0] + self.acceleration[0]))
        self.vel[1] = max(-self.velocityCaps[1], min(self.velocityCaps[1], self.vel[1] + self.acceleration[1]))

        self.vel[0] = normalize(self.vel[0], self.velocityNormalization[0] * dt)
        self.vel[1] = normalize(self.vel[1], self.velocityNormalization[1] * dt)

        self.nextMovement = [0, 0]
        self.acceleration = [0, 0]

        # return self.animation.done
        return self.vel[0] == 0 and self.vel[1] == 0

    def render(self, scene, camera, entityDb, sw, sh):
        op = camera.offset(self.pos)
        if (op[0] >= 0 and op[0] <= sw and op[1] >= 0 and op[1] <= sh):
            self.entry.image = self.animation.img()
            self.entry.pos = op
            scene.addRender(self.entry)

