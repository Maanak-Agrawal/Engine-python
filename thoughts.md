And i commit!

whoops. just realized i didnt finish pathfinding.
the idea was to store walkable tiles in a set and add/remove as needed. i take in an array of 'walkable' tiles and just add them all to the list by default.

Alrighty! Done with pathfinding


Another thing, ive actually completed particles, sparks, and ropes. theyre pretty easy, i decided against throwing ropes onto the gpu (for now at least). Id much rather just have CPU side ropes, verlet integration itself is VERY efficient (as long as the ropes arent big ash) and we should get away with python ropes (worse case scenario i swap to C++)

Im really tryna make my game now, imma make sure the particles work and then go ahead and run.

Theres so much broken stuff. colorkey still doesnt work and i dont know how. manual gpu side colorkey wont work (checking if pixel is black then setting alpha = 0). particles exposed issues with the system. fixed those. particles exposed issues with scene (i think its permanently storing images and its too many.)
i think i understand? no i dont. ropes arent making lines, they're making these wierd black images im so confuzzeled.

The only thing it COULD be is that pygame surfs dont convert well to texture no actually i have surf to texture for that. theres something really wierd goin on.

Ok fixed spark, for some reason spark works just fine (ignoring the really wierd look it has with colorkey goin on)

Im assuming a similar issue on particle, lets go check. okay i was right about particles, still though theres some really wierd performance issues with particles specifically. gets worse over time (probably not handling them correctly somewhere, but its wierd that its particles specifically and not all entity groups lol)

alright! Fixed it all. i do need to figure out the wierd issues goin on with particle, then the last thing is colorkey. actually colorkey is more important i hate the way it looks rn O_O

yeah its really looking bad for colorkey. its looking more and more like im just gonna have to endure for a little longer. lets try manual GPU side stuff again!
Got it working via some bad code gpu side. temporary but its alright!


Okay onto particle perf issues. okay i think i was wrong.
Im noticing uh 39k textures being held (gpu side im pretty sure), thats verrrrrrrrrrrrrrrrryyyyyy major perf issues.
TBF, that SHOULDDDDDDDD go away once i get the whole gpu stuff working in C++. Though, im seeing a lot of issues now with the GPU side stuff i have architecture for. im thinking of removing atlases. yeah a major section of the C++ optimization was having the atlas, i think the dynamic abilities of just binding textures is too great. Ive greatly underestimated how dynamic shit is. For exmaple, rn im doing probably 2k batches because of the # of sparks on screen with unique images.
HOld the phone, maybe i just have some really realllllllllly poor sytems going on. 201 batches and im at 30 fps. thats interesting.

201 batches on normal entities are on 109 fps. lets see about ropes
Okay, adding a rope plummets fps down to 74.
lets see about 200 sparks only then.
Okay about 35 fps. theres something really funky going on here and i dont like it.

ok fixed the gpu side storage, storing litterallly nothing now (when uniform contains 100)
ok, also removed the manual colorkey.

up to 54 fps now.


alright what could be causing the performance issues? I know its not overbatching,

its just making too many surfaces dynnamically, that mens that sparks have to be compute shaders



rope - rendering issue (doing it by minx miny is bad cause it warps stuff in wierd ways, i need to use an anchor and make sure that the anchor is the middle of the surface (make surface 2x as big))




Havent worked on the project in months now. The pathfinding module broke (on a new system, so my pybind11 stuff is probably misconfigured)
Im gonna have to figure out how to do pybind11 right now, and what it looks like i was saying is that i need compute shaders so that i dont have to be dynamically creating surfaces as often which makes sense i suppose.
Im willing to bet that the real issue is just memory allocation in python being really bad. Im really considering doing some of this stuff completely in C++.
Stuff like vfx (procedural animation really), and all my rendering systems would be easy to do in C++, i really wouldnt mind doing that.
At the same time im not sure if itd actually solve any issues.
This is a core issue within my engine. Maybe what i should do is literally have stuff like polygons be raw point data, and then make a texture FROM the point data and a color? This would basically just be changing RenderEntry.image, to being called, RenderEntry.data, and then id give uniform (100 maybe), a meaning of basically "HEY THIS REPRESENTS A SHAPE THAT IS DECODED IN x WAY" right? Then i could basically just send in point data, and a color, and instead of generating 1 python side object (pygame surface), and converting this into a gpu side texture, i could just, make a gpu side texture directly right?






It is... febuary 2026! The 19th. So, honestly, i have no idea whats goin on in here anymore. Im remaking in C++. I visit this occasionally for architectural decisions, but im planning on making an ACTUAL ECS and then my tilemap is actually quite solid, probably gonna just string it in with the ECS though.
Gonna push to github, call it 'final commit' and then yeah!

