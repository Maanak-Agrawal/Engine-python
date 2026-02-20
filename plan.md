Just a quick reminder heres what we plan on doing (or have already done):


1) ElementSingleton, Element, Elements (DONE)
2) Scene (DONE refactoring)
3) Game (DONE)
4) Input, Mouse, InputSystem (DONE refactoring)
5) 1. Camera (DONE)
   2. MAKE UTILITY FUNCTIONS (everything u could ever need hopefully?) (KINDA DONE?)
   3. Shift Rendering pipeline to use texture atlasses. The idea is, send 1 big image with all of the sprites for the game. Then, have renderEntries store a uv_min and uv_max for said entry. Then the quadbuffer will use these uv's to sample pixels from the atlas instead of always sampling from an entire image (which used to be a single sprite). (WORKING ON IT)

6) Tilemap, tile (DONE)
7) EntityDatabase, Entity ,EntityGroup - (DONE)
8) Text, Font, PreppedText. - Get text rendering on screen at this point 
9) UiBox, TextBox, TextInputBuffer - get solid ui base going, also make sure to link up to inputSystem and stuff.
10) We will see. I think particles, ropes (see how he does that, prob using the gpu), then sparks, and maybe look at water. Im curious how he does that.


SO for the scene and input system, its gonna be in C++ using glfw and opengl and stuff.
The reason being, python is efficient enough yes, but it lacks flexibility. U just cant send the instance data over efficiently.
So im re-designing the whole scene class in C++. That comes with some side effects. Because opengl 'owns' the window now, pygame cant handle inputs anymore.
That means i just have to transfer the input system to C++. Its annoying yeah, but again, its whatever.


Sadly, the textInputBuffer will also have to be C++ side too (unless i change the way it works). I was planning on having a string and just appending inputs, im probably gonna do that still but it just has to be C++ side to work well with the input system.

Additionally, i think its important to talk about what python side will have access to (from C++ side). 
For scene im thinking - RenderStruct, InstanceData, UniformData, and then Scene. 
        Any time scene is used, the C++ side code will have to be slightly modified. The InstanceData, UniformData, and Scene classes WILL be modified. InstanceData will store all the floats im sending to the gpu (if i want more/less i need to change it) and uniform data is a similar story (for uniforms). Scene has to be modified because the vao.setAttrib stuff isnt done automatically, i gotta manually do it. It also takes in void pointers which is something i just dont think pybind11 will convert for me, so i have to do it manually. It really isnt much work, its just a couple of lines removed or added (plus the shaders themselves being changed, but that happens either way).

Input should remain the exact same. (i think)


Also one more thing to note. C++ side things will not be looped into the Singleton system. Im going to have to inherit python side (dual inheritance) and then loop into the system once.
Since im doing that, i may consider some changed to scene. Specifically all the parts that are modified C++ side. I may wrap them into functions instead that python can overload and then it should work just fine, the downside there would be that i may have to open VAOs to python side, everything else should be fine.


WAS WORKING ON:

Scene - almost done, just have to fix a bug to get it working
Tilemap, tile - ~85% done.


AFTER THAT
Work on input, mouse, and inputsystem


Alright, i know i said input mouse, and inputsystem next. thats C++ stuff, id like to take a break from C++ cause of how angry pathfinding and Scene have made me recently.
I know i should probably work on the next couple of core components. but atp i have so much core stuff made, im tired of making this generalized ass code. i just wanna go wild and have some fun. that means *drumrolls* V F XXXXXXXXXXXXXXXXXXXXXX
So what to even start with, a list of VFX should be good
        1 - particles
        2 - sparks
        3 - ropes
        4 - grass
        5 - water
        6 - rotating shapes and stuff.
        7 - ??? what else... gotta be more.
Realistically, im gonna do particles, sparks, and ropes to start. ive done all 3, but i wanna do ropes on the gpu instead. same with grass, and MAYBE water. rotating shapes is easy too.
Im thinking of vertex + fragment or compute + vertex + fragment. thoughts to think about are thoughts indeed.

Theres also just makin them in C++ which ironically, i said i wanted a break from. i just need a break from big ass systems and confusing python bull shit.
AT the same time, i dont really wanna do any of that. kinda just wanna make a game atp.
Might take a little break to try actually USING the engine in a game?
Actually. Why dont i hold off on that for just a few more days. lets make some vfx, just a few. Particles and sparks at least, and then i can make a little tiny game.
I should NOT have made pathfinding, cause now i wanna mess around with all the different pathfinding things.



