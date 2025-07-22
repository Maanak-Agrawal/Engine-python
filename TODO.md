STRUCTURE
Element - anything that is part of the world, and can recieve, react to, or dispatch events.
CustomEvent - a custom event, this is more of a struct. This will contain data, and the actual event.
EventSystem - a middleman for events, this recieves requests to dispatch an event, and dispatches them.
Camera - for now, just calculates an offset for the world to center a position. This is here for later extendability (we can clamp the camera to the world).
GameRenderer - a custom rendering pipeline using moderngl and pygame (kinda like SDL + opengl but higher level lol). This will handle all renders
ImageCache - this will cache all images rendered (maybe idk?). Mostly here so we dont have to create as many images. We can just grab them (gonna be a lot of memory though.) - NOPE NOT DOING ALLAT (just caching textures so kinda doing this?), just have the System to it for something like particles (or anything dynamically creating new images)
Game - braids everything together.
Entity - this will be a litteral entity (think minecraft). Anything with collisions or anything like that will fall under this.
Health - wrapper class to manage health
Damage - wrapper class to store metadata for damage along with the damage itself. Will contain helpful methods too
Effect - base class for effects
Particle - particle lol
Projectile - projectile...
Inventory - a specialized inventory for the player to use
Item - just a base class that has support for actual items.
Gun - shoots projectiles
Sword - slashes
Tile - tile lol

SYSTEM MANAGERS! (these all serve similar purposes, just to manage the system they're named after)
ParticleSystem
ProjectileSystem
ItemSystem
WeaponSystem
EntityManager
Tilemap


Just read through a good chunk of DaFluffyPotato's engine
His system is much smarter then mine
He has Element, and ElementSingleton, then Elements
Element is anything where there can be multiple occurances of the same class type (entities, particles, etc)
ElementSingleton is anything where there can only be 1 occurance of that type (game, window, renderer, etc)
Elements essentially groups all of these together, and manages holding all of them. EVERYTHING, gets a reference to this.

So EVERY system can access everything else.

This completely eliminates the need for an event system! I can use my logic that i actually enjoyed using a lot more! I can have something more fun to code it (though objectively more spaghetti like!). I can just let anywhere do self.e['WINDOW'].delete() and crash my game! No seriously though.
The main reason i swapped to event architecture was that everything got a bit too messy. I was particularly thinking about applying items to projectiles and such whilst making this change. Now instead, what i can do is have the player shoot, so player.shoot() right, then in here, i can shoot, get the bullet, and then just go through items, and call apply! Then the item can just tell the projectile 'hey add me' directly! No need for the bs event watcher!
Actually, this system IS his replacement for an event watcher, and i like it i cant lie. Imma copy this word for word, and not hide a thing. Clever fucker.

New List (after looking at potato's framework):


Element(DONE)
ElementSingleton(DONE)
Elements(DONE)
Game(DONE)
Scene(DONE)
Input(DONE)
Mouse(DONE)
Text
Entity (DONE)
PhysicsEntity
Tile(DONE)
DamagableEntity
Damage(DONE)
Effect(DONE)
Health(DONE)
Particle(DONE)
Projectile(DONE)

SYSTEMS
InputSystem(DONE)
Tilemap(DONE)
EQuads (quadtree for entities)(DONE)
EntityGroup
EntityDataBase(DONE)

Structure
EVERYTHING WILL INHERIT FROM EITHEr ELEMENT OR ELEMENTSINGLETON

Game is self explanatory, same with Scene.
InputSystem will handle grabbing and storing events. This will also handle access for any keys (is x key pressed/held/released)
Tilemap will store, and handle all interaction with tiles
Entity will have support for animations, images, and various transformations.
Entity Group will basically just store all entites into groups, render/update them, and optimize certain groups through EQuad (more taxing groups)
Entity Data Base will help load, and read from the config files. Attributes will not be sent via paramaters. It will all be held in config files (json files). This will load all config files on the first frame, and then cache the results in a dictionary. Entities being created will grab this config, and set their attributes using it.
EQuad is a quadtree (kinda). It essentially just groups entities into a quad of space (think tile space), and then can just say 'HEY THE ENTITES IN THIS QUAD ARE ACTIVE!' This helps optimize a lot, cause it essentially acts as a 'render' distance, but updates. I think i can just pass in a rect of the whole update space, and check if entities within a quad are within it (4 comparisons fast asf for each entity).
Damagable etity is an physics entity with support for damage (damage, effect, and health are all composition for this, and just help offload some capabilities to seperate classes. They enable to just give any old entity damage like projectiles or even particles if i get fancy).



Ok, now for inputs. This is for Keys, and just general keyboard input. Input will be any 'key' or anything needed to be stored. Then Mouse will just handle all the mouse inputs (including storing ui pos, and world pos, along with clicks/held). InputSystem will basically just oversee all of this.

Text will have support for some basic stuff, mostly just uh writing text lmao. It's probably gonna have support for a lot of the nice animation that comes with text n thw web.
Ill see how potato does it and then probably shift my approach to be similar to his. Im not too sure what im doing here. 
OK FUCK! 
So hes smart again
Text - oversees font
Font - handles rendering using a specific font
PreppedText - essentially words (sentences or whatever)
UiBox - creates a box using a tiled approach
TextBox - creates a box of some size, and then renders text box over it
TextInputBuffer - just a buffer to store user input (text), goes through the inputSystem
(gonna steal this but do it in a more smarter way lol)

I know what tile, tilemap, projectile, and particles are (no need to expand).

K lets go in this order

1) ElementSingleton, Element, Elements
2) Scene
3) Game
4) Input, Mouse, InputSystem
5) 1. Camera
   2. MAKE UTILITY FUNCTIONS (everything u could ever need hopefully?)
   3. Shift Rendering pipeline to use texture atlasses. The idea is, send 1 big image with all of the sprites for the game. Then, have renderEntries store a uv_min and uv_max for said entry. Then the quadbuffer will use these uv's to sample pixels from the atlas instead of always sampling from an entire image (which used to be a single sprite).

6) Tilemap, tile
7) EntityDatabase, Entity ,EntityGroup - Figure out how to do config and config loading. 
8) Text, Font, PreppedText. - Get text rendering on screen at this point
9) UiBox, TextBox, TextInputBuffer - get solid ui base going, also make sure to link up to inputSystem and stuff.
10) We will see. I think particles, ropes (see how he does that, prob using the gpu), then sparks, and maybe look at water. Im curious how he does that.
