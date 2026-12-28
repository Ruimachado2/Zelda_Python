"""What each round brings: its weather, its boss, and which monsters stand where."""
from random import shuffle
import pygame
from settings import *

def is_night(round_number):
    return round_number % NIGHT_EVERY == 0

def is_evening(round_number):
    return is_night(round_number + 1)

def is_rainy(round_number):
    return round_number % RAIN_EVERY == 0

def is_foggy(round_number):
    return round_number % FOG_EVERY == 0

def has_bounty(round_number):
    return round_number % BOUNTY_EVERY == 2

def has_falling_stars(round_number):
    """Rounds after the first that would have nothing of their own."""
    return round_number > 1 and not (is_night(round_number) or is_rainy(round_number) or is_foggy(round_number) or has_bounty(round_number) or boss_of(round_number))

def boss_of(round_number):
    """The kind of monster that is the boss of this round, or None."""
    return list(BOSSES)[(round_number // BOSS_EVERY - 1) % len(BOSSES)] if round_number % BOSS_EVERY == 0 else None

def variants(round_number, kind):
    """How many monsters of this kind have a special power."""
    if kind not in VARIANTS or round_number < VARIANTS[kind][1]:
        return 0
    return min(VARIANTS_LIMIT, 1 + (round_number - VARIANTS[kind][1]) // 3)

def golden_ones(round_number):
    """How many monsters are golden."""
    return min(GOLDEN_LIMIT, 1 + (round_number - 1) // GOLDEN_MORE) if round_number > 1 else 0

def growth(round_number):
    """How many times their normal health and damage monsters have in this round."""
    before, late = round_number - 1, max(0, round_number - LATE_ROUND)
    return 1 + ROUND_GROWTH * before + LATE_GROWTH * late, 1 + ROUND_DAMAGE_GROWTH * before + LATE_DAMAGE_GROWTH * late

def first_times(round_number):
    """What is there for the first time: a few words about each, and lines that explain it."""
    words, lines = FIRST_TIMES.get(round_number, ('', ()))
    words, lines = [words] if words else [], list(lines)
    for kind, (power, first, _, _) in VARIANTS.items():
        if first == round_number:
            name, tip = VARIANT_TIPS[kind]
            words.append(f'{power} {kind}')
            lines.append(f'New: {name.lower()} - {tip[0].lower()}{tip[1:]}')
    return words, lines

def preview(round_number):
    """What will be special about a round, as a few words, or nothing."""
    boss = boss_of(round_number)
    return ', '.join([word for word, true in (('night', is_night(round_number)), ('fog', is_foggy(round_number)), ('rain', is_rainy(round_number))) if true]
                     + ([f'giant {boss}'] if boss else []) + ['bounty'] * has_bounty(round_number) + ['falling stars'] * has_falling_stars(round_number)
                     + [f'first {words}' for words in first_times(round_number)[0]])

def line_up(round_number, spawns, home):
    """Pairs of a monster and its place. The boss, if any, comes first.

    The first round is as drawn on the map; later ones are tougher and shuffled.
    """
    if round_number == 1:
        return spawns
    names = [name for name, pos in spawns]
    for _ in range(min(round_number - 1, PROMOTED_ROUNDS)):
        for weaker, tougher in PROMOTIONS:
            if weaker in names:
                names[names.index(weaker)] = tougher
    places = [pos for name, pos in spawns]
    shuffle(places)
    # far places first, and hand them to the raccoons and then the spirits, which attack from a distance
    home = pygame.math.Vector2(home)
    places.sort(key = lambda pos: home.distance_to(pos) < RACCOON_DISTANCE)
    order = {'raccoon': 0, 'spirit': 1}
    names.sort(key = lambda name: order.get(name, 2))
    boss = boss_of(round_number)
    if boss:
        # all of its kind may have been replaced by tougher ones
        names.remove(boss) if boss in names else names.pop()
        names.insert(0, boss)
    return list(zip(names, places))
