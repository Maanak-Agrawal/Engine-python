import pygame
import numpy as np

def loadImage(colorKey, path):
    surf = pygame.image.load(path)
    colorkey(surf, colorKey, 0)    
    return surf

# BROKEN! DO NOT USE! (lmao still using this)
def colorkey(surface, targetColor, alpha=0):
    surface = surface.convert_alpha()
    
    # Extract raw RGBA bytes
    rgba_bytes = pygame.image.tostring(surface, "RGBA", False)
    pixel_array = np.frombuffer(rgba_bytes, dtype=np.uint8).copy()

    # Reshape to 2D array: [num_pixels, 4]
    pixel_array = pixel_array.reshape(-1, 4)

    # Match pixels with target RGB
    r, g, b = targetColor
    match = (pixel_array[:, 0] == r) & (pixel_array[:, 1] == g) & (pixel_array[:, 2] == b)

    # Set alpha to desired value (e.g. 0) where match
    pixel_array[match, 3] = alpha

    # Convert back to bytes
    edited_bytes = pixel_array.tobytes()

    # Create a new surface with the modified bytes
    w, h = surface.get_size()
    new_surface = pygame.image.frombuffer(edited_bytes, (w, h), "RGBA")
    return new_surface.convert_alpha()
