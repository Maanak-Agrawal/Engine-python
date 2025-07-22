import pygame
import time
from core.elements import ElementSingleton, Element
from utils.io import load

# will do: key: inputState (or like action: inputState)
class InputState(Element):
	_dynamicComponent = False
	def __init__(self):
		super().__init__('__inaccessible__')
		self.framesHeld = 0.0
		self.pressedFrame = False
		self.releasedFrame = False

	def update(self):
		if (self.pressedFrame or self.framesHeld != 0.0):
			self.framesHeld += 1
		
		self.pressedFrame = False
		self.releasedFrame = False

	def press(self):
		self.pressedFrame = True
	
	def release(self):
		self.releasedFrame = True
		self.framesHeld = 0

class Mouse(ElementSingleton):
	_dynamicComponent = False # this isnt really dynamic. It will never change, it may have scrollDir changing, it may not. Its always available though.
	def __init__(self):
		super().__init__()
		self.pos = pygame.mouse.get_pos()
		self.uiPos = (self.pos[0] // 2, self.pos[1] // 2)
		self.movement = (0, 0)


		self.lastScroll = [time.time(), time.time()]
		self.SCROLL_THRESHOLD = 0.125 # stop scrolling every few frames
		self.scrollDir = [0, 0]

	def update(self):
		p = self.pos[:]
		self.pos = pygame.mouse.get_pos()
		self.movement = (self.pos[0] - p[0], self.pos[1] - p[1])
		self.uiPos = (self.pos[0] // 2, self.pos[1] // 2)

		if (self.scrollDir[0] != 0):
			# check if we need to stop
			if (time.time() - self.lastScroll[0] >= self.SCROLL_THRESHOLD):
				self.scrollDir[0] = 0

		if (self.scrollDir[1] != 0):
			# check if we need to stop
			if (time.time() - self.lastScroll[1] >= self.SCROLL_THRESHOLD):
				self.scrollDir[1] = 0

	def yScroll(self, dir):
		self.scrollDir[1] = dir
		self.lastScroll[1] = time.time()

	def xScroll(self, dir):
		self.scrollDir[0] = dir
		self.lastScroll[0] = time.time()

class InputSystem(ElementSingleton):
	def __init__(self, path):
		super().__init__('Input')
		FORBIDDEN_KEYS = ['_restrictedChars'] # preset once here. Configs are expected to adhere to this naming convention.
		self.config = load(path)
		self.inputs = {key: InputState() for key in self.config if key not in FORBIDDEN_KEYS}  # i hope its this simple? IDK i gotta figure out json files.
		self.restrictedChars = [key for key in self.config['_restrictedChars']]
		self.mouse = Mouse()


		self.shiftHeld = False
		self.shiftMap = {
			'1': '!',
			'2': '@',
			'3': '#',
			'4': '$',
			'5': '%',
			'6': '^',
			'7': '&',
			'8': '*',
			'9': '(',
			'0': ')',
		}
		self.inputBuffer = None # input buffers can be set, we dont have support for 

	# just checks if holdings
	def __getitem__(self, key):
		return self.inputs[key].framesHeld > 0
	
	def pressed(self, key):
		return self.inputs[key].pressedFrame
	
	def released(self, key):
		return self.inputs[key].releasedFrame

	def holding(self, key):
		return self.inputs[key].framesHeld > 0

	def poll(self):
		for event in pygame.event.get():
			if (event.type == pygame.QUIT):
				self.inputs['quit'].press() # should only ever be pressed (since we have to close out of the app after this.)

			if (event.type == pygame.KEYDOWN):
				for mapping in self.config: # this could be left or whatever
					if (self.config[mapping][0] == 'key') and (self.config[mapping][1] == event.key): # checks if the first thing, meaning the type of input, is a key, then if its the correct key.
						self.inputs[mapping].press()
						break

			if (event.type == pygame.KEYUP):
				for mapping in self.config: # this could be left or whatever
					if (self.config[mapping][0] == 'key') and (self.config[mapping][1] == event.key): # checks if the first thing, meaning the type of input, is a key, then if its the correct key.
						self.inputs[mapping].release()
						break

			if (event.type == pygame.MOUSEWHEEL):
				if (event.x != 0):
					self.mouse.xScroll(event.x)
				else:
					self.mouse.yScroll(event.y)            


			if (event.type == pygame.MOUSEBUTTONDOWN):
				for mapping in self.config:
					if (self.config[mapping][0] == 'mouse') and (self.config[mapping][1] == event.button):
						self.inputs[mapping].press()
						break

			if (event.type == pygame.MOUSEBUTTONUP):
				for mapping in self.config:
					if (self.config[mapping][0] == 'mouse') and (self.config[mapping][1] == event.button):
						self.inputs[mapping].release()
						break


		self.mouse.update()
		for key, state in self.inputs.items():
			state.update()
		

'''
take in a config
THe config should look something like this:
{
	'left': ['key', 123456789] (that number is the const used under the hood as pygame.K_a)
	'shoot': ['mouse', 1823] (again, no idea if this is right.)
	
	Then later:

	'_validChars' [<list of valid characters for text>]

}

'''
