from core.elements import ElementSingleton
from core.scene import RenderEntry

class Tilemap(ElementSingleton):
    def __init__(self, config):
        super().__init__()

    def worldRect(self):
        pass

    def nearby(self, pos):
        pass

    def render(self):
        pass
