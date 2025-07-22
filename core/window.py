from core.elements import ElementSingleton
import time
import pygame
from utils.io import load

# handle storage, and managing of several attributes needed across several different spaces (dt, window dimensions, etc.)
class Window(ElementSingleton):
	def __init__(self, path):
		super().__init__()
		self.config = load(path)
		self.activeDistance = self.config['activeDistance']

		self.startTime = time.time()
		self.lastFrame = time.time()
		self.goalFramerate = self.config['fps']
		self.dt = 1 / self.goalFramerate
		self.DT_THRESHOLD = 0.1
		self.curFramerate = 1.0 / self.dt
		self._avgFps = [0, []]

		
		self.clock = pygame.Clock()
		pygame.init()

	@property
	def avgFps(self):
		return self._avgFps[0]
	
		

	def update(self):
		self.clock.tick(self.goalFramerate)
		# calc dt:
		frameTime =  time.time()
		self.dt = min(frameTime - self.lastFrame, self.DT_THRESHOLD)
		self.lastFrame = frameTime
		self.curFramerate = 1.0 / self.dt
		self._avgFps[1].append(self.curFramerate)
		self._avgFps[0] = sum(self._avgFps[1]) / len(self._avgFps[1])



