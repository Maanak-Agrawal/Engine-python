from core.elements import ElementSingleton
from utils.animation import NormalAnimation, PausableAnimation
from utils.io import load, dump, write
from utils.errors import AssetError, ConfigError
from utils.image import loadImage
from collections import defaultdict

import os
import pygame

NEIGHBOR_OFFSETS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 0), (0, 1), (1, -1), (1, 0), (1, 1)]

'''
The config structure is a bit wierd, so im making a template here (on an ideal config)

{
    'start': 0
    'maps': ["pathToMap1.json", "pathToMap2.json"]
    'tilesize': 32,
    'tilePath': "pathToFolderContainingTileMetadata" (see loadTileData for more detail
    'processingTypes': {'physics': [tile_types], 'otherProcessingType': [tile_types], etc.},
    'offgridTypes': [tiles that are offgrid],
    'traversableTiles': [tiles that are traversable],
}

Then for tilePath, its like this:

--- Root folder
-------- Tile type <------------------------------------ Using assets and no animations
------------- config.json
------------- Varient 1
------------------ asset1.png
------------- Varient 2
------------------ asset2.png

-------- Tile Type 2<------------------------------------ Using assets and no animations
------------- config.json
------------- Varient 1
------------------ asset1.png

-------- Tile type 3<------------------------------------ Using animations and assets
------------- config.json
------------- Varient 1
------------------- asset.png
------------------- Floaty
------------------------ 0.png
------------------------ 1.png
------------------------ 2.png

Then the config in each type will be like this:
{
    'source': 'assets',
    'default': 'idle', 
    'bounce': 1.0
    'animationLength': 0, 
    'loop': 0, 
    'paused': 0, 
    'pauseFrame': 0, 
    'pauseDur': 0, 
    'additionalAttrib': "idkWhatever"
}

NOTE: those are the base attributes that will be auto-filled in. THe only truly required things are source and default. the rest is really optional, but if you do end up using animation, then some of the animation stuff is vital for everything to function well.


FINALLY, 1 last thing.
Each tile type MUST be explicitly registered with a class.
For example:
@Tilemap.registers(["stone", "grass"]) <------------ Registers both stone and grass to be associated with 'Tile'
class Tile():
    ...

    
Actually, 1 more last final thing.


All of the image related stuff will VERY likely change.
In the new scene im making in C++, it is optimized to use an atlas (1 image containing all sprites). That means, to store an 'image', EVERYTHING will store 2 flags. 1 - uv, 2 - size
This will be sent in using the new structs i have made. Its a lot more complexity, but its a LOTTTTTTTTTT cleaner.

My route for doing this is pretty straight-forward. each .png file will be replaced with a .json file (or something lighter if its easy) containing this data  
    
'''

class Tilemap(ElementSingleton):
    _registry = {}
    def __init__(self, path):
        super().__init__()
        from tile.tile import Tile # AVOIDS THE CIRCULAR IMPORT ISSUE
        self.path = path
        self.config = load(self.path)
        self.currentMap = self.config['start'] if 'start' in self.config else -1
        self.offgridTypes = self.config['offgridTypes']

        self.tilesize = self.config['tilesize']
        self.tileProcessingTypes = {key: set(data) for key, data in self.config['processingTypes'].items()}
        self.tileConfigs = defaultdict(dict)
        '''
        {
            'type': {
                'config'                
                'varient1': {'assets': assets, 'animations':animations},
                etc.
            }
        }
        '''
        self.loadTileData() # loads the data into tileConfigs

        self.trabersableTiles = set(self.config['traversableTiles']) if 'traversableTiles' in self.config else set()  # used for pathfinding, stores all traversable tile types
        self.traversableLocs = set()  # used for pathfinding, stores all traversable tiles

        #                 x min max y min max
        self.worldMinMax = [[0, 0], [0, 0]]
        # the tilemap (like tilemap tilemap)
        self.tiles = {}
        self.offgrid = {}

    @classmethod
    def register(cls, tileType):
        def inner(subclass):
            cls._registry[tileType] = subclass
        return inner

    @classmethod
    def registers(cls, types):
        def decorator(subclass):
            for tileType in types:
                cls._registry[tileType] = subclass
            return subclass
        return decorator

    def create(self, tileType, varient, pos):
        if (tileType not in self._registry):
            raise ValueError(f'Unknown tile type: {tileType}')

        x = self.worldMinMax[0]
        y = self.worldMinMax[1]
        if (pos[0] > x[1]):
            x[1] = pos[0]
        elif (pos[0] < x[0]):
            x[0] = pos[0]

        if (pos[1] > y[1]):
            y[1] = pos[1]
        elif (pos[1] < y[0]):
            y[0] = pos[1]

        t = self._registry[tileType](tileType, varient, self, pos)
        if (tileType in self.offgridTypes):
            self.offgrid[pos] = t
        else:
            self.tiles[pos] = t

        if (tileType in self.trabersableTiles):
            self.traversableLocs.add(pos)

        return t

    def save(self, path):
        data = []
        for pos, tile in self.tiles.items():
            tileData = [tile.type, tile.varient, list(pos)]
            data.append(tileData)
        
        for pos, tile in self.offgrid.items():
            tileData = (tile.type, tile.varient, list(pos))
            data.append(tileData) 
       
        write(path, data)

    def load(self, path):
        # now load the map itself (iffff theres a map present)
        '''
        remember format is this (for everything):
        [
            ["type", "variant", [position]]
        ]        
        '''
        config = load(path)
        # simple ahh loader :)

        # store min and max x and y (to create world rect)
        for tileData in config['map']:
            tType = tileData[0]
            varient = tileData[1]
            pos = tuple(tileData[2])

            t = self.create(tType, varient, pos)

        # these are stored in actual coordinates (not tiled coords)
        for tileData in config['offgrid']:
            tType = tileData[0]
            varient = tileData[1]
            pos = tuple(tileData[2])

            t = self.create(tType, varient, pos)

    def loadTileData(self):
        def cleanImage(config, path):
            surf = loadImage(config['colorKey'], path)
            # colorPallete swap eventually
            for original, new in config['colorPalleteSwap']:
                pass
            return surf

        def clean(config):
            for attrib in ANIMATION_ATTRIBUTES:
                if not attrib in config:
                    config[attrib] = ANIMATION_ATTRIBUTES[attrib]

            for attrib in REQ_ATTRIB:
                if not attrib in config:
                    config[attrib] = REQ_ATTRIB[attrib]

            config['colorKey'] = tuple(config['colorKey'])
            for original, new in config['colorPalleteSwap'].copy().items():
                o = tuple(original)
                n = tuple(new)
                config['colorPalleteSwap'][o] = n

        tilePath = self.config['tilePath']
        ANIMATION_ATTRIBUTES = {'animationLength': 0, 'loop': 0, 'paused': 0, 'pauseFrame': 0, 'pauseDur': 0, }
        REQ_ATTRIB = {'source': 'assets', 'default': 'idle', 'bounce': 1.0, 'colorKey': [0, 0, 0], 'colorPalleteSwap': {}}
        for tileType in os.listdir(tilePath):
            config = {}
            varients = []

            for f in os.listdir(tilePath + '/' + tileType):
                if ('.' not in f):
                    varients.append(f)
                elif (f == 'config.json'):
                    config = load(tilePath + '/' + tileType + '/' + f)
                else:
                    raise AssetError(f'Found loose folder OR file in {tilePath + '/' + tileType} ')
                    # load all images here, and throw into an animation.

            if config == {}:
                write(tilePath + '/' + tileType + '/config.json', config)
            clean(config)

            # write back the config (cleaned)
            dump(tilePath + '/' + tileType + '/config.json', config)


            # fill in config
            self.tileConfigs[tileType]['config'] = config

            # now go through all the varients.
            print('Tile type: ' + tileType)
            print('\tVarients:')
            for varient in varients:
                print('\t\t' +varient)
                assets = {}
                images = []
                animationObjs = {}
                animationPaths = []
                for f in os.listdir(tilePath + '/' + tileType + '/' + varient):
                    if (f.split('.')[-1] == 'png'):
                        images.append(f)
                    elif ('.' not in f):
                        animationPaths.append(f)
                    else:
                        raise AssetError(f'Found loose folder OR file in {tilePath + '/' + tileType + '/' + varient}')

                # load all animation stuff:
                for anim in animationPaths.copy():
                    images = []
                    for f in os.listdir(tilePath + '/' + tileType + '/' + varient + '/' + anim):
                        if (f.split('.')[-1] == 'png'):
                            images.append(f)
                        else:
                            raise AssetError(f'Found loose folder OR file in {tilePath + '/' + tileType + '/' + varient + '/' + anim}')
                    if (config['paused'] == 0):
                        animationObjs[anim] = NormalAnimation(images, config['animationLength'], config['loop'] == 1)
                    else:
                        animationObjs[anim] = PausableAnimation(images, config['animationLength'], config['loop'] == 1, config['pausedFrame'], config['pauseDur'])
    
                # process images:
                if (len(images)):
                    assets = {image.split('.')[0]: cleanImage(config, tilePath + '/' + tileType + '/' + varient + '/' + image) for image in images}
            

                # add to config
                self.tileConfigs[tileType][varient] = {'assets': assets, 'animations': animationObjs}

    def nextMap(self):
        if (self.currentMap == -1):
            raise ConfigError('The tilemap config does NOT contain any starting maps. Do use "nextMap()" please add maps to the config.')
        self.currentMap += 1
        self.load(self.config[self.currentMap])

    def worldRect(self):
        x = self.worldMinMax[0]
        y = self.worldMinMax[1]
        return pygame.Rect(x[0] * self.tilesize, y[0] * self.tilesize, (x[1] - x[0]) * self.tilesize, (y[1] - y[0]) * self.tilesize)

    def nearby(self, pos, processType='physics'):
        # change to tiles
        tiles = []
        tiledPos = (int(pos[0] // self.tilesize), int(pos[1] // self.tilesize))
        for offset in NEIGHBOR_OFFSETS:
            loc = (tiledPos[0] + offset[0], tiledPos[1] + offset[1])
            try:
                tile = self.tiles[loc]
                if (tile in self.tileProcessingTypes[processType]):
                    tiles.append(self.tiles[loc])
            except KeyError: #decently big optimization.
                continue
        return tiles
 
    def render(self):
        scene = self.e['Scene']
        cam = self.e['Camera']
        window = self.e['Window']

        scroll = cam.scroll
        aw, ah = window.activeDistance
        sw, sh = scene.getDispSize()
        dt = window.dt

        minRen = [int(scroll[0] // self.tilesize), int(scroll[1] // self.tilesize)]
        maxRen = [int((scroll[0] + sw) // self.tilesize + 1), int((scroll[1] + sh) // self.tilesize + 1)]

        for x in range(int((scroll[0] - aw) // self.tilesize), int((scroll[0] + aw) // self.tilesize + 1)):
            for y in range(int((scroll[1] - ah) // self.tilesize), int((scroll[1] + ah) // self.tilesize + 1)):
                loc = (x, y)
                try:
                    t = self.tiles[loc]
                    t.update(dt)
                    if (loc[0] >= minRen[0] and loc[1] >= minRen[1] and loc[0] <= maxRen[0] and loc[1] <= maxRen[1]):
                        t.render(scene, cam)
                except KeyError: # suprisingly big optimization lol (depends on tile size)
                    continue
                
        for x in range(minRen[0], maxRen[0]):
            for y in range(minRen[1], maxRen[1]):
                loc = (x, y)
                try:
                    t = self.offgrid[loc]
                    t.update(dt)
                    t.render(scene, cam)
                except KeyError:
                    continue

