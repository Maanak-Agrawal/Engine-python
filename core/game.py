import pygame
import sys
import random
import gc
import math
from core.elements import ElementSingleton
from core.scene import Scene
from core.window import Window
from core.inputs import InputSystem
from core.camera import Camera
from entity.database import EntityDatabase
from entity.group import EntityGroups
from tile.tilemap import Tilemap

# IN THE FINAL PRODUCT, THIS WILL BE EMPTY! THE INHERITED CLASS WILL CONTROL EVERYTHING (so we dont want any logic being directly stored here).
class Game(ElementSingleton):
	def __init__(self, camPath, scenePath, windowPath, inputPath, entityPath, groupPath, tilemapPath):
		super().__init__()
		Window(windowPath)
		InputSystem(inputPath)
		Scene(scenePath)
		Camera(camPath)
		EntityDatabase(entityPath)
		EntityGroups(groupPath)
		Tilemap(tilemapPath)

		# making a couple test-tiles!!!!!!
		# self.e['Tilemap'].create('test', 'onlyOne', (0, 0))
		# self.e['Tilemap'].create('test', 'onlyOne', (0, 1))
		# self.e['Tilemap'].create('test', 'onlyOne', (0, -1))
		# self.e['Tilemap'].create('test', 'onlyOne', (1, 0))
		# self.e['Tilemap'].create('test', 'onlyOne',  (-1, 0))

		# points = [(150, x * 10  + 150, 0) for x in range(15)]

		# ok so ropes are broken!
		# self.r = self.e['EntityGroups'].create('ropes', 'rope', points, (255, 0, 0), 0, 144, True)

		self.e['Camera'].setTarget((0, 0), False)

		# uniforms = [(0,), (1, 2), (4, 5), (6, 7), (1, 5), (1, 6), (1, 7), (2, 9)]
		# for i in range(50_000):
		# 	self.e['EntityGroups'].create('testGroup', 'bullet', (0, 0), 1, random.choice(uniforms))

	# kills any necessary components (that have SPECIAL kill functions) ex. renderer (clear up vram)
	def kill(self):
		self.e['Scene'].kill()
		pygame.quit()
		sys.exit()

	def run(self):
		while True:
			# gc.set_debug(gc.DEBUG_STATS)
			self.update()
			self.render()

			particles = len(self.e['EntityGroups'].groups['sparks'])

			if (self.e['Input']['quit']):
				print(self.e['Window'].avgFps)
				self.kill()


			groups = self.e['EntityGroups']
			while particles < 20:
				groups.create('sparks', 'spark', (0, 0), random.random() * math.pi * 2, random.randint(50, 600))
				particles += 1

			# self.r.impulse((100, 15))

	def update(self):
		self.e['Input'].poll()
		self.e['Window'].update()
		self.e['Camera'].update()
		self.e['Tilemap'].render() # also updates tiles, wierd naming, but its fine
		self.e['EntityGroups'].update()

	def render(self,):
		self.e['EntityGroups'].render()
		# ...
		self.e['Scene'].render()
