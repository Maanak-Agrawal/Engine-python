import pygame

def loadImage(colorKey, path):
    surf = pygame.image.load(path)
    surf.convert_alpha()
    surf.set_colorkey(colorKey)
    # this is still pretty broken lol
    for x in range(surf.get_width()):
        for y in range(surf.get_height()):
            color = surf.get_at((x, y))
            if color == colorKey:
                # Set alpha to 0
                surf.set_at((x, y), (0, 0, 0, 0))
    
    return surf
