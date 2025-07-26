from core.elements import ElementSingleton
from entity.equad import Equad
from utils.io import load
from collections import defaultdict

class EntityGroups(ElementSingleton):
    _registry = {}
    def __init__(self, path):
        super().__init__()
        from entity.physicsEntity import PhysicsEntity # here to avoid round-imports
        from entity.entity import Entity

        self.config = load(path)

        self.groups = defaultdict(list) # will be: group: []
        self.activatedEquads = set(self.config['equads'])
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
        self.activatedEquads.add(group)
        quad = Equad(group, self.config['quadSize'], True)
        for entity in self.groups[group]:
            quad.register(entity)
        self.equads[group] = quad

    def disableEntityQuad(self, group):
        self.activatedEquads.remove(group)
        del self.equads[group]

    def deleteEntity(self, entity, group):
        entity._delete()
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
            self.queries[groupToUpdate] += len(self.groups[groupToUpdate])
            for entity in reversed(self.groups[groupToUpdate]):
                if (entity.update(dt)):
                    self.deleteEntity(entity, groupToUpdate)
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


