from core.game import Game
from core.elements import Elements

elems = Elements()
Game(camPath='data/configs/camera.json', scenePath='data/configs/scene.json', windowPath='data/configs/window.json', inputPath='data/configs/inputs.json', entityPath='data/configs/entities', groupPath='data/configs/groups.json', tilemapPath='data/configs/tilemap.json').run()


