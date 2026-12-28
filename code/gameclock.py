import pygame

# game time in milliseconds; it stands still while paused, so cooldowns do too, and runs slower in a slower game
_before = 0 # game time when it last started to run
_since = 0 # real time of that moment, or None while paused
_speed = 1

def now():
    return _before if _since is None else _before + int((pygame.time.get_ticks() - _since) * _speed)

def pause():
    global _before, _since
    _before, _since = now(), None

def resume():
    global _since
    if _since is None:
        _since = pygame.time.get_ticks()

def set_speed(speed):
    """How fast game time runs compared with real time, from this moment on."""
    global _before, _since, _speed
    if speed != _speed:
        _before = now()
        if _since is not None:
            _since = pygame.time.get_ticks()
        _speed = speed

def reset():
    """Forget all pauses; for tools that start their own clock."""
    global _before, _since, _speed
    _before, _since, _speed = 0, 0, 1
