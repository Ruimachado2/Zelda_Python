"""Turns game controllers into the keyboard keys the game already understands."""
import sys
import pygame
import highscore

# button numbers of an Xbox controller; others may differ
A, B, X, Y, LB, RB, BACK, START = range(8)
HELD = {A: pygame.K_SPACE, B: pygame.K_LSHIFT, X: pygame.K_e, Y: pygame.K_r, RB: pygame.K_q}
UPGRADES = {X: pygame.K_1, B: pygame.K_3, Y: pygame.K_4} # A takes the marked one; the last one asks for others
MOUSE = (pygame.K_SPACE, None, pygame.K_LSHIFT) # left, middle and right button
# what the hints call each move: on the keyboard, on a controller
NAMES = {'move': ('Arrows or WASD', 'Left stick'), 'attack': ('Space', 'A'), 'dodge': ('Shift', 'B'), 'fire': ('E', 'X'), 'thunder': ('F', 'RT'), 'frost': ('V', 'LT'), 'heal': ('R', 'Y'), 'weapon': ('Q', 'RB')}
# the moves whose key the player can change: what the page calls them, and their normal key, which the game goes on asking for
CHANGEABLE = {'attack': ('Attack', pygame.K_SPACE), 'dodge': ('Dodge', pygame.K_LSHIFT), 'fire': ('Fireball', pygame.K_e), 'thunder': ('Thunder', pygame.K_f),
              'frost': ('Frost', pygame.K_v), 'heal': ('Heal', pygame.K_r), 'weapon': ('Next weapon', pygame.K_q)}
# keys that already do something else while playing
FIXED = {pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_x, pygame.K_p, pygame.K_m, pygame.K_t,
         pygame.K_TAB, pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_F11, pygame.K_F12, pygame.K_COMMA, pygame.K_PERIOD,
         pygame.K_MINUS, pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_MINUS, pygame.K_KP_PLUS,
         *range(pygame.K_1, pygame.K_5 + 1), *range(pygame.K_KP1, pygame.K_KP5 + 1)}
RIGHT_TRIGGER = 5 # axis number

def layout(platform):
    """The numbers that depend on the system's driver: the axis of the left trigger, and the button of the right stick."""
    return (2, 10) if platform.startswith('linux') else (4, 9)

LEFT_TRIGGER, RIGHT_STICK = layout(sys.platform)
DEAD_ZONE = 0.4 # how far the stick must be pushed

_pads = {}
_typing = False # was the keyboard or the mouse used last, although there is a controller?

def used(controller):
    """Remember what the player holds, so that the texts name its keys or buttons."""
    global _typing
    _typing = not controller

def notice_use(event):
    if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
        used(False)
    elif event.type == pygame.JOYBUTTONDOWN or event.type == pygame.JOYHATMOTION and any(event.value):
        used(True)
    elif event.type == pygame.JOYAXISMOTION and (abs(event.value) if event.axis < 2 else event.value) > DEAD_ZONE: # a trigger rests at -1
        used(True)

_tilt = {} # stick axis -> the way it was pushed

def steer(event):
    """The arrow key for a stick or D-pad that was pushed just now, or None. For menus."""
    if event.type == pygame.JOYHATMOTION:
        x, y = event.value[0], -event.value[1] # up is positive on a hat
    elif event.type == pygame.JOYAXISMOTION and event.axis < 2:
        way = (event.value > DEAD_ZONE) - (event.value < -DEAD_ZONE)
        if _tilt.get(event.axis, 0) == way:
            return None # still held
        _tilt[event.axis] = way
        x, y = (0, way) if event.axis else (way, 0)
    else:
        return None
    return {(0, -1): pygame.K_UP, (0, 1): pygame.K_DOWN, (-1, 0): pygame.K_LEFT, (1, 0): pygame.K_RIGHT}.get((x, y))

def connect(index):
    try:
        pad = pygame.joystick.Joystick(index)
    except pygame.error:
        return # unplugged again already
    _pads[pad.get_instance_id()] = pad
    used(True)

def disconnect(instance_id):
    """Returns True if a controller in use was removed."""
    return _pads.pop(instance_id, None) is not None

def rumble(strength, duration):
    """Shake every controller that can; strength from 0 to 1, duration in ms."""
    for pad in _pads.values():
        try:
            pad.rumble(strength, strength, duration)
        except (AttributeError, pygame.error):
            pass # not every one has a motor

def connected():
    return bool(_pads)

def prompt(keyboard, controller):
    """The text for whichever the player is using."""
    return controller if connected() and not _typing else keyboard

def name_for(move):
    keyboard, controller = NAMES[move]
    return prompt(pygame.key.name(_changed[move]).capitalize() if move in _changed else keyboard, controller)

_changed = {} # move -> the key that the player chose for it

def key_of(move):
    return _changed.get(move, CHANGEABLE[move][1])

def change_key(move, key):
    """Give a move another key. If a move has that key already, the two swap theirs."""
    key = pygame.K_LSHIFT if key == pygame.K_RSHIFT else key # they are one and the same
    keys = {other: key_of(other) for other in CHANGEABLE}
    keys.update({other: keys[move] for other in keys if keys[other] == key})
    keys[move] = key
    _changed.clear()
    _changed.update({other: chosen for other, chosen in keys.items() if chosen != CHANGEABLE[other][1]})
    highscore.save_keys(_changed)

def reset_keys():
    _changed.clear()
    highscore.save_keys(_changed)

def load_keys():
    _changed.clear()
    saved = {move: key for move, key in highscore.load_keys().items() if move in CHANGEABLE and key not in FIXED and pygame.key.name(key)}
    keys = [saved.get(move, normal) for move, (_, normal) in CHANGEABLE.items()]
    if len(set(keys)) == len(keys): # or one key would do two things
        _changed.update(saved)

def _pad_keys(pad):
    keys = {key for button, key in HELD.items() if button < pad.get_numbuttons() and pad.get_button(button)}
    x, y = (pad.get_axis(0), pad.get_axis(1)) if pad.get_numaxes() >= 2 else (0, 0)
    if pad.get_numhats():
        hat = pad.get_hat(0)
        x, y = x + hat[0], y - hat[1] # up is positive on a hat
    if x > DEAD_ZONE: keys.add(pygame.K_RIGHT)
    if x < -DEAD_ZONE: keys.add(pygame.K_LEFT)
    if y > DEAD_ZONE: keys.add(pygame.K_DOWN)
    if y < -DEAD_ZONE: keys.add(pygame.K_UP)
    if pad.get_numaxes() > RIGHT_TRIGGER and pad.get_axis(RIGHT_TRIGGER) > DEAD_ZONE:
        keys.add(pygame.K_f)
    if pad.get_numaxes() > RIGHT_TRIGGER and pad.get_axis(LEFT_TRIGGER) > DEAD_ZONE:
        keys.add(pygame.K_v)
    return keys

class Held:
    """Which keys are down, on the keyboard, the mouse or a controller."""
    def __init__(self):
        self.keyboard = pygame.key.get_pressed()
        self.others = {key for key, down in zip(MOUSE, pygame.mouse.get_pressed()) if down}.union(*(_pad_keys(pad) for pad in _pads.values()))

    def __getitem__(self, key):
        move = 'dodge' if key == pygame.K_RSHIFT else next((move for move, (_, normal) in CHANGEABLE.items() if key == normal), None)
        chosen = _changed.get(move, key)
        # both shift keys are one, whichever move they belong to
        return self.keyboard[chosen] or chosen == pygame.K_LSHIFT and self.keyboard[pygame.K_RSHIFT] or key in self.others

def key_for(button, state, level):
    """The key a button press stands for on this screen, or None."""
    if button == START:
        return pygame.K_RETURN if state == 'title' or level.finished() else pygame.K_p
    if button == Y and state == 'paused' or button == BACK and state == 'playing' and level.lost():
        return pygame.K_t
    if button == BACK:
        return {'title': pygame.K_c, 'paused': pygame.K_q}.get(state)
    if button == Y and state == 'title':
        return pygame.K_d
    if button == X and state in ('title', 'paused', 'help'):
        return pygame.K_h
    if button == RB and state == 'paused':
        return pygame.K_r
    if button == RB and state in ('title', 'scores'):
        return pygame.K_s
    if button == B and state in ('options', 'keys'):
        return pygame.K_ESCAPE
    if button == A and state in ('title', 'paused', 'options', 'keys'):
        return pygame.K_RETURN
    if button == B and state in ('title', 'paused'):
        return pygame.K_o
    if state in ('help', 'scores', 'goals') and button in (A, B):
        return pygame.K_h if button == A else pygame.K_ESCAPE # on, or back
    if button == LB and state in ('title', 'goals'):
        return pygame.K_g
    if button == LB:
        return pygame.K_TAB
    if button == A and state == 'playing' and level.won():
        return pygame.K_RETURN
    if button == RIGHT_STICK and state == 'playing':
        return pygame.K_x
    if state == 'playing' and level.won():
        return UPGRADES.get(button)
    return None
