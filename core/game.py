import pygame
import sys
import random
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
		self.e['Tilemap'].create('test', 'onlyOne', (0, 0))
		self.e['Tilemap'].create('test', 'onlyOne', (0, 1))
		self.e['Tilemap'].create('test', 'onlyOne', (0, -1))
		self.e['Tilemap'].create('test', 'onlyOne', (1, 0))
		self.e['Tilemap'].create('test', 'onlyOne',  (-1, 0))


		self.e['Camera'].setTarget((0, 0), False)

		uniforms = [(0,), (1, 2), (4, 5), (6, 7), (1, 5), (1, 6), (1, 7), (2, 9)]
		for i in range(1):
			# self.e['EntityGroups'].create('testGroup', 'bullet', (random.randint(-2500, 2500), random.randint(-2500, 2500)), random.randint(0, 6), random.choice(uniforms))
			self.e['EntityGroups'].create('testGroup', 'bullet', (random.randint(-200, 200), random.randint(-150, 150)), random.randint(0, 6), random.choice(uniforms))

	# kills any necessary components (that have SPECIAL kill functions) ex. renderer (clear up vram)
	def kill(self):
		self.e['Scene'].kill()
		pygame.quit()
		sys.exit()

	def run(self):
		while True:
			self.update()
			self.render()

			if (self.e['Input']['quit']):
				qquads = self.e['EntityGroups'].equads['testGroup']
				quads = qquads.quads
				print(f'\n{len(quads)} quads total')
				print(self.e['Window'].avgFps)
				self.kill()

	def update(self):
		self.e['Input'].poll()
		self.e['Window'].update()
		self.e['Camera'].update()
		self.e['EntityGroups'].update()

	def render(self,):
		self.e['Tilemap'].render() # also updates tiles, wierd naming, but its fine?

		self.e['EntityGroups'].render()
		# ...
		self.e['Scene'].render()
