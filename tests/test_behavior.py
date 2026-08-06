import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pet.behavior import PetBrain, IDLE, WALK, SIT, SLEEP, DRAG, FALL


def make_brain(seed=1, ground_y=500, screen_width=1000, x=100):
    return PetBrain(ground_y=ground_y, screen_width=screen_width, x=x, rng=random.Random(seed))


def test_starts_idle_on_the_ground():
    b = make_brain()
    assert b.state == IDLE
    assert b.y == 500


def test_walk_moves_and_clamps_to_screen_bounds():
    b = make_brain()
    b.direction = 1
    b._enter(WALK)
    b.timer = 100  # long enough that it won't auto-transition mid-test
    for _ in range(200):
        b.update(0.1)
    assert 0 <= b.x <= 1000


def test_walk_bounces_off_right_edge():
    b = make_brain(x=995)
    b.direction = 1
    b._enter(WALK)
    b.timer = 100
    for _ in range(50):
        b.update(0.1)
    assert b.x <= 1000
    assert b.direction == -1


def test_pick_up_sets_drag_state_and_freezes_autonomous_movement():
    b = make_brain()
    b.pick_up()
    assert b.state == DRAG
    b.drag_to(300, 50)
    b.update(1.0)  # update should be a no-op while dragging
    assert b.x == 300
    assert b.y == 50


def test_release_high_above_ground_triggers_fall_then_lands_idle():
    b = make_brain()
    b.pick_up()
    b.drag_to(200, 50)  # well above ground (500)
    b.release()
    assert b.state == FALL

    landed = False
    for _ in range(500):
        b.update(0.02)
        if b.state == IDLE:
            landed = True
            break
    assert landed
    assert abs(b.y - 500) < 1e-6


def test_release_already_at_ground_goes_straight_to_idle():
    b = make_brain()
    b.pick_up()
    b.drag_to(300, 500)
    b.release()
    assert b.state == IDLE


def test_idle_always_transitions_to_a_different_state_when_timer_expires():
    b = make_brain(seed=42)
    b.timer = 0.001
    b.update(0.01)
    assert b.state in (WALK, SIT, SLEEP)


def test_sleep_always_returns_to_idle_when_timer_expires():
    b = make_brain()
    b._enter(SLEEP)
    b.timer = 0.001
    b.update(0.01)
    assert b.state == IDLE


def test_frame_index_advances_over_time():
    b = make_brain()
    b._enter(WALK)
    b.timer = 100
    start_frame = b.frame_index
    for _ in range(20):
        b.update(0.1)
    assert b.frame_index > start_frame
