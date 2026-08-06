"""PetBrain: the pet's behavior state machine.

Deliberately has zero dependency on Tkinter or Windows APIs so it can
be unit tested anywhere (see tests/test_behavior.py) and reasoned
about independently of rendering.

Behavior
--------
Default (not being dragged, not falling): the pet continuously moves
toward the mouse cursor, offset slightly so it hovers just below/left
of the pointer instead of sitting directly on top of it (which would
get in the way of clicking). It walks while closing the distance and
idles (with a blink) once it's caught up.

DRAG -> position is driven externally while the user holds the pet
FALL -> gravity takes over after being dropped in mid-air; once it
        lands, it resumes chasing the cursor
"""

import math
import random

IDLE, WALK, DRAG, FALL = "idle", "walk", "drag", "fall"

FOLLOW_SPEED = 260.0      # pixels/second while chasing the cursor
COMFORT_RADIUS = 45.0     # within this distance of the target point, stop and idle
FALL_ACCEL = 900.0        # pixels/second^2
FALL_TERMINAL = 700.0     # pixels/second

# Where the pet tries to sit relative to the cursor -- offset so it
# trails just below-left of the pointer instead of sitting directly on
# top of it.
DEFAULT_OFFSET = (-40.0, 25.0)


class PetBrain:
    def __init__(self, ground_y, screen_width, x=100, rng=None, speed_multiplier=1.0,
                 offset=DEFAULT_OFFSET):
        self.rng = rng or random.Random()
        self.ground_y = ground_y
        self.screen_width = screen_width
        self.speed_multiplier = speed_multiplier
        self.offset_x, self.offset_y = offset

        self.x = float(x)
        self.y = float(ground_y)
        self.vy = 0.0
        self.direction = 1

        # Sane defaults until the first real set_cursor() call arrives.
        self.cursor_x = float(x)
        self.cursor_y = float(ground_y)

        self.state = IDLE
        self.frame_index = 0
        self._frame_timer = 0.0

    # -- external events (called by PetWindow in response to mouse input) --

    def set_cursor(self, x, y):
        """Called every tick with the current global mouse position."""
        self.cursor_x = float(x)
        self.cursor_y = float(y)

    def pick_up(self):
        self.state = DRAG
        self.vy = 0.0

    def drag_to(self, x, y):
        self.x = float(x)
        self.y = float(y)

    def release(self):
        if self.y < self.ground_y - 1:
            self.state = FALL
            self.vy = 0.0
        else:
            self.y = self.ground_y
            self._enter(IDLE)

    # -- per-frame update --

    def update(self, dt):
        if self.state == DRAG:
            return  # position driven externally via drag_to()

        if self.state == FALL:
            self.vy = min(self.vy + FALL_ACCEL * dt, FALL_TERMINAL)
            self.y += self.vy * dt
            if self.y >= self.ground_y:
                self.y = self.ground_y
                self.vy = 0.0
                self._enter(IDLE)
            self._tick_frame(dt, fps=1.5)
            return

        self._follow_cursor(dt)

    def _follow_cursor(self, dt):
        target_x = self.cursor_x + self.offset_x
        target_y = self.cursor_y + self.offset_y
        target_x = max(0.0, min(target_x, self.screen_width))
        target_y = max(0.0, min(target_y, self.ground_y))

        dx = target_x - self.x
        dy = target_y - self.y
        dist = math.hypot(dx, dy)

        if dist > COMFORT_RADIUS:
            step = FOLLOW_SPEED * self.speed_multiplier * dt
            if step >= dist:
                self.x, self.y = target_x, target_y
            else:
                self.x += dx / dist * step
                self.y += dy / dist * step
            if dx != 0:
                self.direction = 1 if dx > 0 else -1
            self.state = WALK
        else:
            self.state = IDLE

        self._tick_frame(dt, fps=4.0 if self.state == WALK else 1.5)

    # -- internals --

    def _enter(self, state):
        self.state = state
        self.frame_index = 0
        self._frame_timer = 0.0

    def _tick_frame(self, dt, fps):
        self._frame_timer += dt
        step = 1.0 / fps
        if self._frame_timer >= step:
            self._frame_timer -= step
            self.frame_index += 1

    @property
    def facing_right(self):
        return self.direction >= 0
