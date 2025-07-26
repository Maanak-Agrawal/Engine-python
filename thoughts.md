So im working on groups now. i think im gonna stick with something similar to what i have rn. 

Im thinking of just doing sets instead of lists.

I can do this: 
    (litterally just transform into a set after loading everything and dumping.)

So ive added a couple other features. Lets see what the tilemap has now.

1 - take in tile data dynamically (driven using files and folders. The format of folders determine how the data is interpreted).
2 - Take in a config that can contain LITTERALLY ANYTHING i would ever need or want. Including levels
3 - Load levels and save tile-layouts.
4 - Go to the next map
5 - Get the rectangle of the world. Including width, height, min-x and min-y
6 - Efficient searching
7 - Efficient updating and rendering.
8 - Dynamically create objects of several different classes from one single function. - Based on tile type (needs to be registered before running)

Then the tiles have support for this stuff.

I honest to god cant think of anything else a typical tilemap could need. i do need to add offgrid-rendering though now that i think about it!

DONE!!

What else does tilemaps need..... procedural generation loading??????? no, the procedural generation just makes tiles in the correct format and we are good... seed loading? no thats more procedural generation too.

Level loader is tilemap related? I guess i make that later.

PATHFINDING!!!!!!!!!! THATS IMPORTANT!!! What do i make though? Well first how do i make it, python is a no go 100000%, so C++ side.
Now i dont want or plan to transfer something like the tilemap or tile system to C++ so how do we do this? Well tilemaps are mostly static, so i can get away with a lot of stuff. i think i can pre-make 'walkable' or traversable tiles and just throw them in a bigass dictionary that is basically just positions (0, 0), (0, 1) etc.
For traps that switch between walkable and unwalkable states, i can just remove them and add them.
This is much harder to do then it seems though. The pathfinding itself is actually VERY VERY easy, making the movement seem natural is the hard part. Essentially, we will output a couple tile positions, the issue is that we can have ai moving directly towards tile positions. thats mechanic and not natural at all. Python side, we should convert to world coordinates, then we should offset all the world coordinates slightly (to make it more natural), and then generate x number of nodes by lerping between nodes. I think recurssion is perfect for the generation of the nodes, offsetting should be done once before generation.

OH  MY GOODNESS. My head aches so bad. its throbbing. i just got pathfinding working, the pybind11 module wasnt working right and then all my research led me to a goose hunt. i uninstall-reinstalled python maybe 8 times, then i messed with my triplet settings in vcpkg, then i tried messing around, reverted changes, fixed it with claude (code was fucked up).