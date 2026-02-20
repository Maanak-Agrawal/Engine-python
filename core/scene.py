import pygame
import time
import moderngl
import numpy as np
from array import array
from collections import defaultdict
from core.elements import ElementSingleton
from utils.io import load

class RenderEntry():
	def __init__(self, image, pos, uniforms, z):
		self.image = image
		self.uniforms = uniforms
		self.pos = pos
		self.z = z

# manages rendering and creation of the scene.
class Scene(ElementSingleton):
# very dynamic. Will utilize shaders not even written here.
	def __init__(self, path):
		super().__init__()
		# loading and creating initial screen and required things
		self.config = load(path)
		self.screen = pygame.display.set_mode(self.config['screenSize'], flags= pygame.OPENGL | pygame.DOUBLEBUF)
		self.batches = defaultdict(lambda: defaultdict(list))

		self.ctx = moderngl.create_context()
		# loading normal shaders
		frag, vert = None, None
		if ('normal' in self.config):
			frag, vert = self.load(self.config['normal'])
		else:
			frag, vert = self.load('shaders/normal')
		# normal program used when rendering sprites
		self.program = self.ctx.program(vertex_shader=vert, fragment_shader=frag,)
		self.program['tex'] = 0

		# make secondary surface (self.display in other normal pygame engines.)
		sw, sh = self.screen.get_size()
		self.program['screenSize'] = (sw // 2, sh // 2)
		self.displayTexture = self.ctx.texture((sw // 2, sh // 2), 4)
		self.displayTexture.filter = (moderngl.NEAREST, moderngl.NEAREST)

		self.display = self.ctx.framebuffer(color_attachments=[self.displayTexture]) # this is actually rendered onto the final display
		self.bgColor = tuple(c / 255 if c != 0 else 0 for c in self.config['bgColor'])

		if ('postProcessing' in self.config):
			frag, vert = self.load(self.config['postProcessing'])
		else:
			frag, vert = self.load('shaders/postProcessing')
		# post processing stuff
		self.postProcessingProgram = self.ctx.program(vertex_shader=vert, fragment_shader=frag)
		self.postProcessingProgram['tex'] = 0

		# both initialized with premade vbo and vao for the final blit.
		self.cachedvbo = {
			'postProcessing': self.ctx.buffer(data=array('f', [
			-1.0,  1.0, 0.0, 1.0,  # top-left vertex, uv.y=1.0
			1.0,  1.0, 1.0, 1.0,  # top-right vertex
			-1.0, -1.0, 0.0, 0.0,  # bottom-left vertex
			1.0, -1.0, 1.0, 0.0,  # bottom-right vertex
		]))
		}
		self.cachedvao = {
			'postProcessing': self.ctx.vertex_array(self.postProcessingProgram, [(self.cachedvbo['postProcessing'], '2f 2f', 'vert', 'texcoord')])
		}
		self.cachedTex = {}
		self.cachedQuadBuffer = {}

	def getDispSize(self):
		return (self.display.width, self.display.height)

	def kill(self,):
		i = 0
		for key in self.cachedTex:
			self.cachedTex[key].release()
			i += 1
		for key in self.cachedQuadBuffer:
			self.cachedQuadBuffer[key].release()
			i += 1
		for key in self.cachedvao:
			self.cachedvao[key].release()
			i += 1
		for key in self.cachedvbo:
			self.cachedvbo[key].release()
			i += 1

		self.displayTexture.release()

	def load(self, path):
		with open(path + '/vert.glsl', 'r', encoding='utf-8') as file:
			vert = file.read()
		with open(path + '/frag.glsl', 'r', encoding='utf-8') as file:
			frag = file.read()

		return frag, vert

	def surfToTexture(self, surf):
		tex = self.ctx.texture(surf.get_size(), 4)
		tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
		tex.swizzle = 'RGBA'
		tex.write(surf.get_view('1'))
		return tex

	def addRender(self, entry):
		self.batches[entry.z][(entry.image, entry.uniforms)].append(entry.pos)

	def quadbuffer(self, img):
		sw, sh = self.getDispSize()
		# Convert the texture size to NDC space ([-1, 1] range)
		ndcWidth = (img.get_width() / sw) * 2  # NDC width
		ndcHeight = (img.get_height() / sh) * 2  # NDC height

		# Define the quad using NDC space positions
		quadBuffer = self.ctx.buffer(data=array('f', [
			-ndcWidth / 2, ndcHeight / 2, 0.0, 0.0,  # top left
			ndcWidth / 2, ndcHeight / 2, 1.0, 0.0,   # top right
			-ndcWidth / 2, -ndcHeight / 2, 0.0, 1.0, # bottom left
			ndcWidth / 2, -ndcHeight / 2, 1.0, 1.0,  # bottom right
		]))
		return quadBuffer

	def render(self):
		self.display.use()
		self.display.clear(self.bgColor[0], self.bgColor[1], self.bgColor[2], self.bgColor[3])
		for z in sorted(self.batches.keys(), reverse=False):
			for (image, uniforms), positions in self.batches[z].items():
				# INTERPRET UNIFORMS HERE
				# pretend like this binds uniforms!
				# 1 = red , and then i say 'if 1 in uniform', 
				# then turn red on!)

				# it also wont be in the quadbuffer, so make that as well.
				if (100 not in uniforms and image not in self.cachedTex):
					self.cachedQuadBuffer[image] = self.quadbuffer(image)
					self.cachedTex[image] = self.surfToTexture(image)				
					tex = self.cachedTex[image]
					tex.use(0)
				else:
					self.cachedQuadBuffer[image] = self.quadbuffer(image)
					tex = self.surfToTexture(image)
					tex.use(0)

				npPositions = np.array(positions, dtype='f4')
				nBytes = npPositions.nbytes
				# GET/CREATE VBO
				if ((image, uniforms) in self.cachedvbo):
					vbo = self.cachedvbo[(image, uniforms)]
					if (nBytes > vbo.size):
						vbo.orphan(nBytes)
					vbo.write(npPositions.tobytes())
				else:
					# make a vbo and cache it
					self.cachedvbo[(image, uniforms)] = self.ctx.buffer(npPositions.tobytes(), dynamic=True)

				if (image, uniforms) not in self.cachedvao:
					self.cachedvao[(image, uniforms)] = self.ctx.vertex_array(self.program, [
						(self.cachedQuadBuffer[image], '2f 2f', 'vert', 'texcoord'),
						(self.cachedvbo[(image, uniforms)], '2f/i', 'instancePosition',)
					])

				self.cachedvao[(image, uniforms)].render(mode=moderngl.TRIANGLE_STRIP, instances=len(positions))
				positions.clear()

				if (100 in uniforms):
					self.cachedQuadBuffer[image].release()
					self.cachedvao[(image, uniforms)].release()
					self.cachedvbo[(image, uniforms)].release()
					tex.release()

		self.batches.clear()
		self.ctx.screen.use()
		self.ctx.clear(self.bgColor[0], self.bgColor[1], self.bgColor[2], self.bgColor[3]) # clear main screen

		# render onto the larger screen while scaling up!
		self.displayTexture.use(0)
		self.cachedvao['postProcessing'].render(moderngl.TRIANGLE_STRIP)

		pygame.display.flip()

