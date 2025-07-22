import pygame
import math
from core.elements import ElementSingleton
from utils.extraMath import lerp, clamp
from utils.io import load

class Camera(ElementSingleton):
	def __init__(self, path):
		super().__init__()
		self.targetEntity = None
		self.targetPos = None
		self.scroll = [0, 0]

		config = load(path)
		self.smoothness = config['smoothness'] if 'smoothness' in config else 0.15
		self.clamp = config['clamped'] == 1
		sw, sh = self.e['Scene'].getDispSize()
		self.rect = pygame.Rect(self.scroll[0], self.scroll[1], sw, sh)

	def offset(self, pos):
		return (pos[0] - self.scroll[0], pos[1] - self.scroll[1])

	def setTarget(self, target, entity=True):
		if (entity):
			self.targetEntity = target
			self.targetPos = None
		else:
			self.targetPos = target
			self.targetEntity = None
	 
	def update(self):
		alpha = 1.0 - (1.0 - self.smoothness) ** (self.e['Window'].dt * self.e['Window'].goalFramerate)
		if (self.targetEntity):
			center = self.targetEntity.center()
			self.scroll[0] = lerp(self.scroll[0], center[0] - self.rect.w / 2, alpha)
			self.scroll[1] = lerp(self.scroll[1], center[1] - self.rect.h / 2, alpha)

		else:
			self.scroll[0] = lerp(self.scroll[0], self.targetPos[0] - self.rect.w / 2, alpha)
			self.scroll[1] = lerp(self.scroll[1], self.targetPos[1] - self.rect.h / 2, alpha)
		# remake rect
		self.rect.x = self.scroll[0]
		self.rect.y = self.scroll[1]
		if self.clamp:
			clamp(self.rect, self.e['Tilemap'].worldRect())

 
'''
cam options

1. Center around an entity
2. Center around a position


Ideal support
ability to clamp camera to not show anything outside of the map.


variables

1. dispSize - size of the display (secondary fbo) used to render
2. entity - None if centered around a position, entity obj if centered around an entity
3. pos - same as entity desc
4. 

'''
