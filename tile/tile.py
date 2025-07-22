from core.elements import Element
import pygame

'''
The tilemap will be able to render using type and varient.
Additionally, i can just add more attributes here, like, 'modifications' or smth, and then tilemap can use that fine.
'''


class Tile(Element):
    def __init__(self, pos, type, varient, bounce):
        super().__init__()
        self.pos = pos
        self.type = type
        self.varient = varient
        self.bounceFactor = bounce

    @property
    def bounce(self):
        if isinstance(self.bounceFactor, (list, tuple)):
            return self.bounceFactor
        else:
            return (self.bounceFactor, self.bounceFactor)

    def rect(self, tilesize):        
        return pygame.Rect(self.pos[0] * tilesize, self.pos[1] * tilesize, tilesize, tilesize)

    def processVel(self, entity):
        v = entity.vel
        b = self.bounce
        return (v[0] * -b[0], v[1] * -b[1])



'''
This is how itd work
tiles = {
'1' = ([Tileobj(special_args)], number available, )
etc.
}

active = [TileObj]


{
pos: id (form tiles)
(0, 0): 1,
(1230, 231), 1,
etc.
}

Then we can have an update right, that will go through ALL the tiles on screen and basically say:
ok, ur this type, do i have a tile at this position?
    no? ok, find a tile, move it, and mark it 'active', if there arent enough, then make another and incrament the number available

    yes? ok, move onto the next tile, and mark u 'active'


The issue is, thats a O(x * n) (worse case) where x is the number of tiles that fit horizontally and n is verticly
^^ that using the 'active' distance for the game.

Rendering uses the screens width.
So we could couple those together and optimize a little bit


When marking active, also mark for render (if its needed)
That means updates will be O(x * y) (as said before), and renders will be O(n) the number of tiles marked for renders
That could be BAD though, like REALLY bad.

Collisions and stuff will remain optimized though, thats VERY good. 
'''

