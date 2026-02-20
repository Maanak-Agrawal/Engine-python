from .core.camera import Camera
from .core.scene import Scene
from .core.window import Window
from .core.inputs import InputSystem
from .core.elements import Elements

from .entity.database import EntityDatabase
from .entity.group import EntityGroups

from .tile.tilemap import Tilemap

def init(camPath, scenePath, windowPath, inputPath, entityPath, groupPath, tilemapPath):
	Camera(camPath)
	Scene(scenePath)
	Window(windowPath)
	InputSystem(inputPath)
	EntityDatabase(entityPath)
	EntityGroups(groupPath)
	Tilemap(tilemapPath)

elems = Elements()