from .core.camera import Camera
from .core.scene import Scene
from .core.window import Window
from .core.inputs import InputSystem
from .core.elements import Elements

def init(camPath, scenePath, windowPath, inputPath):
	Camera(camPath)
	Scene(scenePath)
	Window(windowPath)
	InputSystem(inputPath)

elems = Elements()