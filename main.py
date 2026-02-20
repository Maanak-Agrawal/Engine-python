from core.game import Game
from core.elements import Elements
import build.pathfinding as pathfinding

print(pathfinding.__file__)
print(pathfinding.aStar({(0, 0), (1, 1), (1, 0)}, (0, 0), (1, 0)))


elems = Elements()
Game(camPath='data/configs/camera.json', scenePath='data/configs/scene.json', windowPath='data/configs/window.json', inputPath='data/configs/inputs.json', entityPath='data/configs/entities', groupPath='data/configs/groups.json', tilemapPath='data/configs/tilemap.json').run()

