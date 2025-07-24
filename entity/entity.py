from core.elements import Element
from core.scene import RenderEntry
from entity.group import EntityGroups
import pygame
import random

@EntityGroups.registers(['BANANA!', 'testEntity2'])
class Entity(Element):
    def __init__(self, type, pos, z, uniforms, id=None):
        super().__init__(id)
        self.config = self.e['EntityDatabase'].configs[type] # grab the 
        self.type = type

        # Actual entity stuff u think about.
        self.baseSize = self.config['size']
        self.pos = list(pos).copy()
        self.rect = pygame.Rect(self.pos[0], self.pos[1], self.baseSize[0], self.baseSize[1])
        # Rendering
        self.renderLoc = self.config['renderLoc']
        self.flip = [random.random() > 0.5, random.random() > 0.5]
        self.rotation = -1

        if self.flip[0]:
            self.pos[0] -= 100
        else:
            self.pos[0] += 100
        
        if (self.flip[1]):
            self.pos[1] -= 100
        else:
            self.pos[1] += 1

        # all the other images and stuff
        self.action = self.config['default']
        self.source = self.config['source']

        # assets will be more so 'image', 'banner' etc. Static images to be specific.
        self.assets = self.config['assets'] 
        self.animations = {action: animation.copy() for action, animation in self.config['animations'].items()}

        self.baseImg = self.assets[self.action] if self.source == 'images' else None
        self.animation = self.animations[self.action] if self.source == 'animation' else None
        # for custom pipeline stuff
        self.entry = RenderEntry(self.baseImg, self.pos, uniforms, z)
        
        # img caching optimizing
        self._dirtyRenderKey = True
        self._renderKey = [self.flip, self.rotation]

    def setAction(self, action):
        if (self.action == action):
            return
        if (self.source == 'animation'):
            if action in self.animations:
                self.animation.reset()
                self.animation = self.animations[action]
                self.action = action
            else:
                print(f'Warning. {self.type} has no animation with action: {action}')
        else:
            if (action in self.assets):
                self.baseImg = self.assets[action]
                self.action = action
            else:
                print(f'Warning. {self.type} has no asset with action: {action}')

    def update(self, dt):
        if (self.source == 'animation'):
            # update animation
            self.animation.update(dt)

        return False

    def changeUniforms(self, uniforms):
        self.entry.uniforms = uniforms

    def changeZ(self, z):
        self.entry.z = z

    def changeRotation(self, newRotation):
        self.rotation = newRotation
        self._dirtyRenderKey = True

    def changeFlip(self, newFlip):
        self.flip = newFlip
        self._dirtyRenderKey = True

    # if i need anything other then this, then i can just edit the engine lol
    def renderPos(self):
        if (self.renderLoc == 'center'):
            return self.center()
        elif (self.renderLoc == 'topleft'):
            return self.topleft()

    def center(self, dtype='i', wrapper='t'):
        ret = self.rect.center
        if dtype == 'i':
            ret = self.rect.center
        if dtype == 'f':
            ret = (float(ret[0]), float(ret[1]))
        
        if wrapper == 'l':
            return list(ret)
        if wrapper == 't':
            return ret

    def topleft(self):
        return self.rect.topleft

    def img(self, db=None):
        if (self.source == 'animation'):
            self.baseImg = self.animation.retrieve()

        try:
            return db.getimg(self)
        except AttributeError:
            return self.e['EntityDatabase'].getimg(self)

    def renderKey(self):
        if (self._dirtyRenderKey):
            self.cleanRenderKey()
            self._dirtyRenderKey = False

        return self._renderKey

    # Subclasses that have access to more render options (therefore more cache states) will be REQUIRED to modify this.
    def cleanRenderKey(self):
        self._renderKey = (tuple(self._renderKey[0]), self.rotation)

    def render(self, scene, camera, entityDb, sw, sh):
        op = camera.offset(self.renderPos())
        if (op[0] >= 0 and op[0] <= sw and op[1] >= 0 and op[1] <= sh):
            if (self._dirtyRenderKey or self.source == 'animation'):
                self.entry.image = self.img(entityDb)
            self.entry.pos = op
            scene.addRender(self.entry)

    def __str__(self):
        return(f'Pos: {self.pos}\nRect: {self.rect}\tpos: ({self.rect.x}, {self.rect.y})\tsize: {self.rect.size}\nBaseSize: {self.baseSize}\nAction: {self.action}\nSource: {self.source}\nRenderLoc: {self.renderLoc}')
