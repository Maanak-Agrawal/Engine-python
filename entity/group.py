from core.elements import ElementSingleton
from entity.equad import Equad
from utils.io import load
from collections import defaultdict
import time

'''
SO entity groups are VERY convenient. 100% of the time, you will want to use them.
They are used to group entities together, and provide a way to query them efficiently.
They are also used to manage the rendering of entities, and provide a way to render them efficiently.
They are used to manage the logic of entities, and provide a way to update them efficiently.

But, the thing is. They assume everything registered in them is an entity.
If something is not an entity, it can still be registered, but, you have to follow rules:
    1. The object must have a 'type' attribute, which is a string. It must be the 1st argument into their constructor.
    2. The object must have an update function that takes a dt argument (1st)
    3. The object must have a render function that takes a scene, camera, database, sw, sh arguments in that order.
    4. The group the object will be contained in must be registered in the 'blockedEquads' list in the config file

Failure to follow these rules will result in an error.
This is because the entity groups are designed to work with entities, and not other objects.
'''


class EntityGroups(ElementSingleton):
    _registry = {}
    def __init__(self, path):
        super().__init__()
        from entity.physicsEntity import PhysicsEntity # here to avoid round-imports
        from entity.entity import Entity
        from vfx.particles import Particle
        from vfx.sparks import Spark
        from vfx.rope import Rope

        self.config = load(path)

        self.groups = defaultdict(list) # will be: group: []
        self.activatedEquads = set(self.config['equads'])
        self.blockedEquads = set(self.config['blockedEquads']) # groups that will not have equads EVER
        self.equads = {key: Equad(key, self.config['quadSize']) for key in self.activatedEquads} # group: Equad object

        self.queries = defaultdict(int)
        self.QUERY_LIMIT = self.config['queryLimit']
        self.DYNAMIC_EQUAD_TIME_LIMIT = self.config['dynamicEquadTimeLimit']

        self.locked = False
        self.queue = []

    @classmethod
    def register(cls, entityType):
        def inner(subclass):
            cls._registry[entityType] = subclass
        return inner

    @classmethod
    def registers(cls, types):
        def decorator(subclass):
            for entityType in types:
                cls._registry[entityType] = subclass
            return subclass
        return decorator

    def create(self, group, *args):
        if (args[0] not in self._registry):
            raise ValueError(f'Unknown entity type: {args[0]}')
        e = self._registry[args[0]](*args)
        self.add(e, group)
        return e

    def add(self, entity, group):
        if self.locked:
            self.queue.append(entity)
        else:
            self.groups[group].append(entity)
            if (group in self.activatedEquads):
                # add to equad
                self.equads[group].register(entity)

    def enableEntityQuad(self, group):
        # no premature optimization lol
        if (group in self.blockedEquads):
            return
        self.activatedEquads.add(group)
        quad = Equad(group, self.config['quadSize'], True)
        for entity in self.groups[group]:
            quad.register(entity)
        self.equads[group] = quad

    def disableEntityQuad(self, group):
        self.activatedEquads.remove(group)
        del self.equads[group]

    def deleteEntity(self, entity, group):
        entity.delete()
        self.groups[group].remove(entity)

    def get(self, entity, group):
        self.queries[group] += len(self.groups[group])
        if (self.queries[group] > self.QUERY_LIMIT):
            self.enableEntityQuad(group)
        if (group in self.activatedEquads and group not in self.activatedEquads):
            return self.equads[group].nearby(entity.center())
        
        return self.groups[group]

    # 2 main utilizations for 'groupToUpdate'. 1 - special update. 2 - inner logic.
    def update(self, unlock=False, groupToUpdate=None):
        dt = self.e['Window'].dt
        if not groupToUpdate:
            if (unlock):
                self.locked = False
                for entity in self.queue:
                    self.add(entity, entity.type)
 
            # update all groups:
            for group in self.groups:
                if (group in self.activatedEquads):
                    equad = self.equads[group]
                    equad.updateActive(dt)
                    if (equad.dynamic and equad.time > self.DYNAMIC_EQUAD_TIME_LIMIT):
                        self.disableEntityQuad(group)
                else:
                    self.update(groupToUpdate=group)

            for group in self.groups:
                if (self.queries[group] > self.QUERY_LIMIT and group not in self.activatedEquads):
                    self.enableEntityQuad(group)

        else:
            # t = time.perf_counter()
            self.queries[groupToUpdate] += len(self.groups[groupToUpdate])
            for entity in reversed(self.groups[groupToUpdate]):
                if (entity.update(dt)):
                    self.deleteEntity(entity, groupToUpdate)

            # print(f'Updated {len(self.groups[groupToUpdate])} entities in {time.perf_counter() - t:.4f} seconds')
            return

    def render(self):
        scene = self.e['Scene']
        camera = self.e['Camera']
        database = self.e['EntityDatabase']
        sw, sh = scene.getDispSize()
        for group, entities in self.groups.items():
            if group in self.activatedEquads:
                self.equads[group].renderActive(scene, camera, database, sw, sh)
                continue
            # will apply offset and try rendering (only on screen renders)
            for entity in entities:
                entity.render(scene, camera, database, sw, sh) 


