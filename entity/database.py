from core.elements import ElementSingleton
from utils.animation import NormalAnimation, PausableAnimation
from utils.errors import AssetError
from collections import defaultdict
from utils.io import load, write, update
import os
import pygame
import numpy as np

class EntityDatabase(ElementSingleton):
    def __init__(self, path):
        super().__init__()
        self.configs = {}
        self.cache = defaultdict(dict) # baseimg - key - cpu_transformed_image
        self.path = path

        self.loadConfigs()
        print(self.configs)

    def loadConfigs(self):
        ANIMATION_ATTRIBUTES = {'animationLength': 0, 'loop': 0, 'paused': 0, 'pauseFrame': 0, 'pauseDur': 0, }
        REQUIRED_ATTRIBUTES = {'default': 'idle', 'source': 'NONE', 'assets': {}, 'animations': {}, 'size': [0, 0], 'renderLoc': 'topleft', 'collisionMap': {}, 'colorKey': [0, 0, 0], 'colorPalleteSwap': {}} # also, EITHER an IMAGE or an ANIMATION.
        for entity in os.listdir(self.path):
            remainingAnimationAttributes = ANIMATION_ATTRIBUTES.copy()
            remaingingRequirements = REQUIRED_ATTRIBUTES.copy()
            animations = []
            images = []
            config = REQUIRED_ATTRIBUTES.copy()
            config['_burnerAttr'] = 0

            for f in os.listdir(self.path + '/' + entity):
                if ('.' not in f):
                    animations.append(f)
                elif (f.split('.')[-1] == 'png'):
                    images.append(f)
                elif (f == 'config.json'):
                    config = load(self.path + '/' + entity + '/' + f)

            if ('_burnerAttr' not in config):
                for attr in config:
                    if attr in remaingingRequirements:
                        remaingingRequirements.pop(attr)
                
                for attr, val in remaingingRequirements.items():
                    update(self.path + '/' + entity + '/config.json', {attr: val})
                    config[attr] = val
                
                config['colorKey'] = tuple(config['colorKey'])
                config['size'] = tuple(config['size'])
            else:
                config.pop('_burnerAttr')
                print(f'Warning. {entity} has no config. A default config was generated and inserted into their folder. Please replace it soon!')
                write(self.path + '/' + entity + '/config.json', config) # put a default config in.

            if animations:
                # load all the frames and store them into a dictionary.
                for animation in animations:

                    if (animation in config['animations']):
                        animationConfig = config['animations'][animation]
                    else:
                        print( f'Warning. Animation: {animation} not found within {entity} config.')

                    for attr in animationConfig:
                        remainingAnimationAttributes.pop(attr, None)
                    for attr in remainingAnimationAttributes:
                        animationConfig[attr] = ANIMATION_ATTRIBUTES[attr]
                    
                    animationConfig['loop'] = animationConfig['loop'] == 1
                    animationConfig['paused'] = animationConfig['paused'] == 1
                    # load the images up
                    frames = []
                    for f in os.listdir(self.path + '/' + entity + '/' + animation):
                        frames.append(self.cleanImage(config, self.path + '/' + entity + '/' + animation + '/' + f))
                    
                            
                    # with all of that, create an animation (this is gonna be messy as FUCK)
                    if animationConfig['paused']:
                        animationObj = PausableAnimation(frames, animationConfig['animationLength'], animationConfig['loop'], animationConfig['pauseFrame'], animationConfig['pauseDur'])
                    else:
                        animationObj = NormalAnimation(frames, animationConfig['animationLength'], animationConfig['loop'])

                    config['animations'][animation] = animationObj

            # holy FUCK that was messy.
            if (len(images)):
                config['assets'] = {image.split('.')[0]: self.cleanImage(config, self.path + '/' + entity + '/' + image) for image in images}

            if not (len(config['assets']) or len(config['animations'])):
                raise AssetError(f'No assets for {entity}')
            
            self.configs[entity] = config

    # FIGURE OUT HOW TO MANUALLY DO COLORKEY (convert pixls to be clear.)
    def cleanImage(self, config, path):
        surf = pygame.image.load(path)
        surf.convert_alpha()
        colorKey = config['colorKey']
        surf.set_colorkey(colorKey)
        # all this is broken as fuck lol
        for x in range(surf.get_width()):
            for y in range(surf.get_height()):
                color = surf.get_at((x, y))
                if color == colorKey:
                    # Set alpha to 0
                    surf.set_at((x, y), (0, 0, 0, 0))

        for originalColor, newColor in config['colorPalleteSwap'].items():
            pass

        return surf

    def ensureHashable(self, obj):
        if isinstance(obj, (list, tuple)):
            return tuple(self.ensureHashable(e) for e in obj)
        elif isinstance(obj, dict):
            return tuple(sorted((self.ensureHashable(k), self.ensureHashable(v)) for k, v in obj.items()))
        else:
            return obj  # hashable (int, str, float, etc.)

    def getimg(self, entity,):
        key = entity.renderKey()
        base = entity.baseImg
        if (base in self.cache):
            innerDict = self.cache[base]
            if (key in innerDict):
                return innerDict[key]
            
        # create an image:
        img = base.copy()
        transformed = False
        changes = list(key)
        if (entity.flip != [False, False]):
            changes[0] = tuple(entity.flip)
            img = pygame.transform.flip(img, entity.flip[0], entity.flip[1])
            transformed = True

        if (entity.rotation != -1):
            changes[1] = entity.rotation
            img = pygame.transform.rotate(img, entity.rotation)
            transformed = True

        if (transformed):
            changes = self.ensureHashable(changes)
        else:
            changes = tuple(changes)
        self.cache[base][changes] = img
        return self.cache[base][changes]
