import math

def lerp(a, b, t):
	return a + (b - a) * t

# clamps rect1 to rect2
def clamp(rect1, rect2):
	appliedClamp = False  
	if (rect1.x < rect2.x):
		rect1.x = rect2.x
		appliedClamp = True
	elif (rect1.x + rect1.w > rect2.x + rect2.w):
		rect1.x = (rect2.x + rect2.w) - rect1.w
		appliedClamp = True
	
	if (rect1.y < rect2.y):
		rect1.y = rect2.y
		appliedClamp = True
	elif (rect1.y + rect1.y > rect2.y + rect2.y):
		rect1.y = (rect2.y + rect2.y) - rect1.y
		appliedClamp = True

	return appliedClamp

def normalize(v, amt, target=0):
    if v > target + amt:
        v -= amt
    elif v < target - amt:
        v += amt
    else:
        v = target
    return v

def advance(pos, angle, distance):
	pos[0] += math.cos(angle) * distance
	pos[1] += math.sin(angle) * distance
	return pos

def distance(p1, p2):
	return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)
