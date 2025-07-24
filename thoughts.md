Alright so im making this pretty late into the commit.
ive made the registry system for entities and tiles, and ive created loading, saving, and rendering+update in the tilemap. Ive also done the 'nearby' stuff for tilemap.

So im actually thinking about nearby still.
Id rather not have like 60 different functions that do:
tileCord = pos / tilesize
for offset in offsets
    tilecord += offset
    t = tilecord
    tiles.append(t)

right that makes perfect sense to me.

My inital thought is to have 'groupings'

SO i can say:

groups = {
    'physics': [All_tile_types_that_have_physics_collisions]
    'trap': [All_tile_types_that-Have_trap_collisions]
}

or something similar, but then you think about how 1 tile type could have multiple collision types (a liquid has physics_collisions AND trap collisions if its poison or something)
Thats not an inherint issue but at the same time tis kinda like im 'double' stroing something. then theres the argument that i can have hybrid groups that are just combos of physics and traps, but again thats dumb.

I feel like there has to be a good way??? DFP does the stuff i said up here (lines 4-10 where i talk about 60 different functions) but he 'double' looped in a way. he had a nearby that got nearby tiles then he filtered through them (o(2n) loop plus dictionary acess)

For now, ive just done groups. IM likely changinge it next commit though.

