from entity.entity import Entity
from utils.extraMath import normalize
from entity.group import EntityGroups

@EntityGroups.register('bullet')
class PhysicsEntity(Entity):
    def __init__(self, type, pos, z, uniforms, id=None):
        super().__init__(type, pos, z, uniforms, id)
        self.collisionDirs = {'left': False, 'right': False, 'bottom': False, 'top': False}
        self.lPos = self.pos.copy()
        self.collisionMap = self.config['collisionMap']
        self.acceleration = [0, 0]
        self.velocity = [0, 0]
        self.velocityCap = [99999, 99999]
        self.velocityNormalization = [0, 0]
        self.lAttemptedMovement = [0, 0]
        self.frameMovement = [0, 0]
        self.dropthrough = 0

    def customUpdate(self):
        pass

    def processStaticCollision(self, movement, rect, entity=None):
        # find directions of collision
        if (movement[0] > 0):
            self.collisionDirs['right'] = True
            self.rect.right = rect.rect.left
        elif (movement[0] < 0):
            self.collisionDirs['left'] = True
            self.rect.left = rect.rect.right

        if (movement[1] > 0):
            self.collisionDirs['bottom'] = True
            self.rect.bottom = rect.rect.top
        elif (movement[1] < 0):
            self.collisionDirs['top'] = True
            self.rect.top = rect.rect.bottom

        if (self.rect.x != self.pos[0]):
            self.pos[0] = self.rect.x
        if (self.rect.y != self.pos[1]):
            self.pos[1] = self.rect.y

    def processTileCollisions(self, movement, rect):
        # find directions of collision
        if (movement[0] > 0):
            self.collisionDirs['right'] = True
            self.rect.right = rect.rect.left
        elif (movement[0] < 0):
            self.collisionDirs['left'] = True
            self.rect.left = rect.rect.right

        if (movement[1] > 0):
            if (self.dropthrough == 0):
                self.collisionDirs['bottom'] = True
                self.rect.bottom = rect.rect.top
        elif (movement[1] < 0):
            self.collisionDirs['top'] = True
            self.rect.top = rect.rect.bottom

        self.pos[0] = self.rect.x
        self.pos[1] = self.rect.y

    def processTestCollision(self, movement, rect, entity=None):
        pass

    def physicsProcess(self, movement):
        tilemap = self.e['Tilemap']
        groups = self.e['EntityGroups']
        for tile in tilemap.nearby(self.pos):
            tRect = tile.rect(tilemap.tilesize)
            if (self.rect.colliderect(tRect)):
                self.processTileCollisions(movement, tRect)
                self.vel = tile.processVel(self)

        fixList = {} # will be: group: method()
        for group, collision in self.collisionMap.items():
            # go through all the entities
            for entity in  groups.nearby(self, group):
                eRect = entity.rect
                if (self.rect.colliderect(eRect)):
                    if (type(collision) == str):
                        # parse, get method and add to replace
                        method = getattr(self, f'process{collision}Collision')
                        fixList[group] = method
                        method(movement, eRect, entity=entity)
                    else:
                        self.collisionMap[group](movement, entity, eRect)

        for group, method in fixList.items():
            self.collisionMap[group] = method

    def physicsUpdate(self, dt):
        self.collisionDirs = {'left': False, 'right': False, 'bottom': False, 'top': False}
        self.lPos = self.pos[:]
        self.frameMovement[0] += self.velocity[0] * dt
        self.physicsProcess((self.frameMovement[0], 0))

        self.frameMovement[1] += self.velocity[1] * dt
        self.physicsProcess((0, self.frameMovement[1]))

        self.velocity[0] = normalize(self.velocity[0], self.velocityNormalization[0] * dt)
        self.velocity[1] = normalize(self.velocity[1], self.velocityNormalization[1] * dt)

        self.velocity[0] += max(-self.velocityCap[0], min(self.velocity[0] + self.acceleration[0], self.velocityCap[0]))
        self.velocity[1] += max(-self.velocityCap[1], min(self.velocity[1] + self.acceleration[1], self.velocityCap[1]))
        self.acceleration = [0, 0]

        # set movments
        self.lAttemptedMovement = [self.frameMovement[0] / dt, self.frameMovement[1] / dt]
        self.frameMovement = [0, 0]
        self.dropthrough = max(0, self.dropthrough - dt)

    def update(self, dt):
        self.physicsUpdate(dt)
        self.customUpdate()
        return super().update(dt)
