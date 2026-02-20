from core.elements import Element
from collections import defaultdict
import math

class Equad(Element):
    def __init__(self, group, quadSize=32, dynamicallyCreated=False):
        super().__init__()
        self.quadSize = quadSize
        self.knownActive = set()
        self.entities = []
        self.quads = {}
        self.group = group
        self.dynamic = dynamicallyCreated
        self.time = 0.0
    
    def register(self, entity):
        # find position in quads
        self.addToQuad(entity)
        self.entities.append(entity)

    def addToQuad(self, entity, key=None):
        if (key == None):
            key = self.convert(entity.center())

        if key not in self.quads:
            self.quads[key] = [entity]
        else:
            self.quads[key].append(entity)

    def convert(self, pos):
        pos = (int(math.floor(pos[0])), int(math.floor(pos[1])))
        return (pos[0] // self.quadSize, pos[1] // self.quadSize)

    def nearby(self, pos):
        quadKey = self.convert(pos)
        try:
            return self.quads[quadKey]
        except KeyError:
            return []

    def removeEntityFromQuad(self, entity, key=None):
        if not key:
            key = self.convert(entity.center())
        
        self.quads[key].remove(entity)
        if (len(self.quads[key]) == 0):
            self.quads.pop(key)

    def updateActive(self, dt):
        self.time += dt
        groups = self.e['EntityGroups']
        self.knownActive.clear() # reset active
        scroll = self.e['Camera'].scroll
        aw, ah = self.e['Window'].activeDistance

        for x in range(int((scroll[0] - aw) // self.quadSize), int((scroll[0] + aw) // self.quadSize + 1)):
            for y in range(int((scroll[1] - ah) // self.quadSize), int((scroll[1] + ah) // self.quadSize + 1)):
                currentQuadKey = (x, y)
                try:
                    quad = self.quads[currentQuadKey]
                    groups.queries[self.group] += len(quad)
                    for entity in reversed(quad):
                        if (entity.update(dt)):
                            self.removeEntityFromQuad(entity, currentQuadKey)
                            groups.deleteEntity(entity, self.group)
                        else:
                            newQuadKey = self.convert(entity.center())
                            if currentQuadKey == newQuadKey:
                                continue
                            # transfer quads
                            self.addToQuad(entity, newQuadKey)
                            self.removeEntityFromQuad(entity, currentQuadKey)

                        self.knownActive.add(entity)

                except KeyError: # suprisingly big optimization lol (depends on quad size)
                    continue
        
    def renderActive(self, scene, camera, database, sw, sh):
        scroll = camera.scroll
        for x in range(int(scroll[0] // self.quadSize), int((scroll[0] + sw) // self.quadSize + 1)): 
            for y in range(int(scroll[1] // self.quadSize), int((scroll[1] + sh) // self.quadSize + 1)):
                key = (x, y)
                try:
                    for entity in self.quads[key]:
                        entity.render(scene, camera, database, sw, sh)
                except KeyError: # suprisingly big optimization lol (depends on quad size)
                    continue
