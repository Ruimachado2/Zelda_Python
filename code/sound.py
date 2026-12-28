import pygame
import options
from settings import *

# every sound is loaded once and shares one master volume
_sounds = {} # (path, volume) -> Sound
_level = 1 # 0 to 1
_music = 1 # the same, for the music alone, on top of that
_muted = False

def load(path, volume = SOUND_VOLUME):
    key = (path, volume)
    if key not in _sounds:
        _sounds[key] = pygame.mixer.Sound(path)
        _sounds[key].set_volume(volume * master())
    return _sounds[key]

def play_at(sound, distance):
    """Play a sound more quietly the further away it happens."""
    channel = sound.play()
    if channel: # there is none when too much is playing already
        channel.set_volume(nearness(distance))

def nearness(distance):
    return max(SOUND_FAR, 1 - max(0, distance - SOUND_NEAR) / SOUND_FADE)

def master():
    return 0 if _muted else _level

def level():
    return _level

def music_level():
    return _music

def muted():
    return _muted

# pygame can freeze if a sound ends just as the music is paused or resumed, so stop all sounds first

def pause():
    pygame.mixer.stop()
    pygame.mixer.music.pause()

def resume():
    pygame.mixer.stop()
    pygame.mixer.music.unpause()

def apply(level = None, muted = None, music = None):
    """Change the volume, mute, or both, for the music and every sound; or the volume of the music alone."""
    global _level, _muted, _music
    if level is not None:
        _level = max(0, min(1, round(level, 1)))
    if muted is not None:
        _muted = muted
    if music is not None:
        _music = max(0, min(1, round(music, 1)))
    pygame.mixer.music.set_volume(MUSIC_VOLUME * _music * master() if options.on('music') else 0)
    for (path, volume), sound in _sounds.items():
        sound.set_volume(volume * master())
