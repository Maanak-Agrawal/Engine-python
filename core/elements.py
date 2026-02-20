from collections import defaultdict

class ElementSingleton: # there can only be 1 occurance of each of these (ex. game or renderer)
	_dynamicComponent = True # most things ARE dynamic. For non-dynamic things (classes not utilizing configs), set this to false.

	def __init__(self, id=None):
		self.e = elems
		self._name = self.__class__.__name__ if not id else id
		self._single = True
		self.e._register(self)

	def update(self):
		pass

	def delete(self):
		self.e._remove(self)

class Element: # there can be any number of these (ex. entities)
	_dynamicComponent = True # most things ARE dynamic. For non-dynamic things (classes not utilizing configs), set this to false.

	def __init__(self, id=None):
		self.e = elems
		self._name = self.__class__.__name__ if not id else id
		self._single = False
		self.e._register(self)

	def update(self):
		pass

	def delete(self):
		self.e._remove(self)

class Elements:
	def __init__(self,):
		self.elems = {'duplicates': defaultdict(list), 'singleton': {}}

	def _register(self, elem):
		if (elem._single):
			self.elems['singleton'][elem._name] = elem
		else:
			self.elems['duplicates'][elem._name].append(elem)
	
	def _remove(self, elem):
		if (elem._single):
			del self.elems['singleton'][elem._name]
		else:
			self.elems['duplicates'][elem._name].remove(elem)


	def __getitem__(self, key):
		return self.elems['singleton'][key]

elems = Elements()