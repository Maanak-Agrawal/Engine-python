from core.elements import Element

class NormalAnimation(Element):
    def __init__(self, frames, animationLength, loop,):
        super().__init__()
        # how long the current frame has been going for.
        self.frameTimer = 0 
        self.frames = frames
        self.frameDur = animationLength / len(self.frames)
        self.loop = loop
        self.done = False

    def copy(self,):
        return NormalAnimation(self.frames.copy(), self.frameDur * len(self.frames), self.loop)

    def update(self, dt):
        if (self.loop):
            self.frameTimer = (self.frameTimer + dt) % (self.frameDur * len(self.frames))
        else:
            animationLength = self.frameDur * len(self.frames)
            self.frameTimer = min(self.frameTimer + dt, animationLength)
            if (self.frameTimer == animationLength):
                self.done = True

    def retrieve(self):
        return self.frames[min(int(self.frameTimer // self.frameDur), len(self.frames) - 1)]

class PausableAnimation(NormalAnimation):
    def __init__(self, frames, animationLength, loop, pauseFrame, pauseDur):
        super().__init__(frames, animationLength, loop)
        self.pauseFrame = pauseFrame
        self.pauseDur = pauseDur
        self.paused = 0

    def copy(self):
        return PausableAnimation(self.frames, self.frameDur * len(self.frames), self.loop, self.pauseFrame, self.pauseDur)

    def update(self, dt):
        if (self.paused > 0):
            self.paused += dt
            if (self.paused >= self.pauseDur):
                self.paused = 0
        else:
            super().update(dt)
            if (int(self.frameTimer // self.frameDur) == self.pauseFrame):
                self.paused = self.pauseDur

