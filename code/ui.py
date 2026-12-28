import math
import pygame
from functools import lru_cache
import gameclock
import controls
import options
from settings import *
from barrel import Barrel
from chest import Chest
from goals import GOALS
from shrine import Shrine
from support import clock_time, load_image, tinted

@lru_cache(maxsize = None)
def draw_shade(colour, strength, light):
    """Darkness or fog twice the size of the screen, with a round clear place in the middle."""
    dark = pygame.Surface((WIDTH * 2, HEIGTH * 2), pygame.SRCALPHA)
    dark.fill((*colour, strength))
    steps = 24
    for i in range(steps):
        share = i / steps # from the edge of the light inwards
        pygame.draw.circle(dark, (*colour, int(strength * (1 - share) ** 1.5)), (WIDTH, HEIGTH), light * (1 - share * 0.6))
    return dark

@lru_cache(maxsize = None)
def draw_glow(strength, reach):
    """What to take away from the darkness around a fire."""
    glow = pygame.Surface((reach * 2, reach * 2), pygame.SRCALPHA)
    for i in range(16):
        share = i / 16 # from the edge inwards
        pygame.draw.circle(glow, (0, 0, 0, int(strength * share)), (reach, reach), reach * (1 - share))
    return glow

@lru_cache(maxsize = None)
def night_sheet():
    """Where the darkness is put together when something burns. There is only one, as a new one for each frame takes long."""
    return pygame.Surface((WIDTH, HEIGTH), pygame.SRCALPHA)

@lru_cache(maxsize = None)
def draw_light(colour):
    light = pygame.Surface((WIDTH, HEIGTH), pygame.SRCALPHA)
    light.fill(colour)
    return light

class UI:
    def __init__(self):
        self.display_surface = pygame.display.get_surface()
        self.big_font = pygame.font.Font('./graphics/font/joystix.ttf', 48)
        self.small_font = pygame.font.Font('./graphics/font/joystix.ttf', 20)
        self.tiny_font = pygame.font.Font('./graphics/font/joystix.ttf', 12)
        self.large_font = pygame.font.Font('./graphics/font/joystix.ttf', LARGE_TEXT)
        self.edge = pygame.Surface(self.display_surface.get_size(), pygame.SRCALPHA)
        self.chosen = None # the line of a banner that the cursor is on, or how it begins
        self.places = [] # each line of the banner on the screen, and where it is
        self.fresh = {} # move -> frames for which it is still told that it works again
        self.trails = {} # bar -> the share it showed before the last hit, shrinking
        self.health_rect = pygame.Rect(10, 10, 200, 20)
        self.energy_rect = pygame.Rect(10, 34, 140, 14)
        self.weapon_box = pygame.Rect(10, HEIGTH - 90, 80, 80)
        self.weapon_icons = {
            name: load_image(f'./graphics/weapons/{name}/full.png')
            for name in WEAPONS
        }

    def banner(self, title, *lines):
        """Dim the screen and show a heading with smaller lines under it."""
        shade = pygame.Surface(self.display_surface.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 180))
        self.display_surface.blit(shade, (0, 0))

        y = HEIGTH // 2 - 60
        parts = [(part, line, bool(self.chosen) and line.startswith(self.chosen)) for line in lines for part in self.wrap(line)]
        surfaces = [self.big_font.render(title, True, 'white')] + [self.small_font.render(part, True, '#ffd75e' if chosen else 'white') for part, _, chosen in parts]
        # a long list starts higher, to end above the bottom of the screen; a very long one also moves closer together
        heights = [surface.get_height() for surface in surfaces]
        highest = 10 + heights[0] // 2
        gap = max(0, min(16, (HEIGTH - 10 - highest - sum(heights)) // len(surfaces)))
        y = max(highest, min(y, HEIGTH - 10 - sum(heights) - gap * len(surfaces)))
        for surface, (_, line, chosen) in zip(surfaces, ((title, '', False), *parts)):
            place = surface.get_rect(center = (WIDTH // 2, y))
            self.display_surface.blit(surface, place)
            self.places.append((line, place.inflate(60, gap)))
            if chosen:
                x, middle = place.left - 28, place.centery
                pygame.draw.polygon(self.display_surface, '#ffd75e', [(x, middle - 9), (x + 14, middle), (x, middle + 9)])
            y += surface.get_height() + gap

    def news_font(self):
        return self.large_font if options.on('large_text') else self.small_font

    def wrap(self, line, font = None, width = WIDTH - 80):
        """Split a line that is too wide for the screen, at its spaces."""
        font = font or self.small_font
        parts = ['']
        for word in line.split(' '):
            longer = f'{parts[-1]} {word}' if parts[-1] else word
            if parts[-1] and font.size(longer)[0] > width:
                parts.append(word)
            else:
                parts[-1] = longer
        return parts

    def fade(self, darkness):
        shade = pygame.Surface(self.display_surface.get_size())
        shade.set_alpha(round(255 * darkness))
        self.display_surface.blit(shade, (0, 0))

    def evening(self):
        self.display_surface.blit(draw_light(EVENING_LIGHT), (0, 0))

    def night(self, light, fires = ()):
        """Darkness around the player, who is at light, except where something burns."""
        shade = draw_shade((5, 8, 30), NIGHT_DARKNESS, NIGHT_LIGHT)
        corner = pygame.Vector2(WIDTH - light[0], HEIGTH - light[1]) # of the screen on the shade
        screen = self.display_surface.get_rect()
        near = [place for place in fires if screen.inflate(FIRE_LIGHT * 2, FIRE_LIGHT * 2).collidepoint(place)][:FIRE_LIGHTS]
        if not near:
            self.display_surface.blit(shade, -corner)
            return
        part = shade.subsurface((corner, screen.size))
        part.set_alpha(None) # copy it as it is, instead of blending it with what was there
        dark = night_sheet()
        dark.blit(part, (0, 0))
        for place in near:
            dark.blit(draw_glow(NIGHT_DARKNESS, FIRE_LIGHT), (place[0] - FIRE_LIGHT, place[1] - FIRE_LIGHT), special_flags = pygame.BLEND_RGBA_SUB)
        self.display_surface.blit(dark, (0, 0))

    def fog(self, clear):
        self.display_surface.blit(draw_shade((205, 214, 220), FOG_THICKNESS, FOG_LIGHT), (clear[0] - WIDTH, clear[1] - HEIGTH))

    def rain(self):
        width, height = WIDTH + 40, HEIGTH + 40
        across, down = RAIN_FALL
        now = gameclock.now()
        for i in range(RAIN_DROPS):
            # spread by two numbers that do not divide the screen evenly
            speed = 1 + i % 5 * 0.15
            x = (i * 397 + now * across * speed) % width - 20
            y = (i * 211 + now * down * speed) % height - 20
            pygame.draw.line(self.display_surface, '#dcebff', (x, y), (x + across * 30, y + down * 30), 2)

    @staticmethod
    def page_line(end = 'for the next page'):
        return f"Press {controls.prompt('H', 'X')} {end} - {controls.prompt('Left and Right turn', 'the stick turns')} pages"

    def help(self, page = 1):
        shade = pygame.Surface(self.display_surface.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 200))
        self.display_surface.blit(shade, (0, 0))
        title = self.big_font.render(f'HELP {page} OF {HELP_PAGES}', True, 'white')
        self.display_surface.blit(title, title.get_rect(center = (WIDTH // 2, 60)))
        if page == 2:
            self.help_with_moves()
            return
        if page == 3:
            self.help_with_later_rounds()
            return
        if page == 4:
            self.help_with_bosses()
            return
        if page == 5:
            self.help_with_things()
            return
        y = 150
        for name, (label, tip) in MONSTER_TIPS.items():
            picture = load_image(f'./graphics/monsters/{name}/idle/0.png')
            picture = pygame.transform.scale_by(picture, 72 / max(picture.get_size()))
            self.display_surface.blit(picture, picture.get_rect(center = (130, y)))
            self.display_surface.blit(self.small_font.render(label, True, '#ffd75e'), (200, y - 26))
            self.display_surface.blit(self.small_font.render(tip, True, 'white'), (200, y + 2))
            y += 88
        for line in ('Quick kills in a row score more, and so does a fast win',
                     'Leaves heal - blue stars and grass give energy - orange stars add damage',
                     'Scenery and grass hide you from monsters',
                     self.page_line()):
            text = self.small_font.render(line, True, 'white')
            self.display_surface.blit(text, text.get_rect(center = (WIDTH // 2, y)))
            y += 38

    def help_with_moves(self):
        y = 140
        for number, (name, trait) in enumerate(WEAPON_TRAITS.items(), 1):
            icon = self.weapon_icons[name]
            self.display_surface.blit(icon, icon.get_rect(center = (280, y)))
            self.display_surface.blit(self.small_font.render(f'{number} {name.capitalize()}', True, '#ffd75e'), (340, y - 12))
            self.display_surface.blit(self.small_font.render(trait, True, 'white'), (500, y - 12))
            y += 66
        y += 10
        for line in (*MOVE_TIPS, self.page_line()):
            text = self.small_font.render(line, True, 'white')
            self.display_surface.blit(text, text.get_rect(center = (WIDTH // 2, y)))
            y += 38

    def help_with_later_rounds(self):
        y = 140
        for name, (label, tip) in VARIANT_TIPS.items():
            _, first, added, taken = VARIANTS[name]
            picture = tinted(load_image(f'./graphics/monsters/{name}/idle/0.png'), added, taken)
            picture = pygame.transform.scale_by(picture, min(1, 72 / max(picture.get_size())))
            self.display_surface.blit(picture, picture.get_rect(center = (130, y)))
            self.display_surface.blit(self.small_font.render(f'{label} - from round {first}', True, '#ffd75e'), (200, y - 26))
            self.display_surface.blit(self.small_font.render(tip, True, 'white'), (200, y + 2))
            y += 80
        y += 10
        for line in (*PLACE_TIPS, self.page_line()):
            text = self.small_font.render(line, True, 'white')
            self.display_surface.blit(text, text.get_rect(center = (WIDTH // 2, y)))
            y += 42

    def help_with_bosses(self):
        y = 140
        for name, tip in BOSS_TIPS.items():
            picture = load_image(f'./graphics/monsters/{name}/idle/0.png')
            picture = pygame.transform.scale_by(picture, 76 / max(picture.get_size()))
            self.display_surface.blit(picture, picture.get_rect(center = (130, y)))
            self.display_surface.blit(self.small_font.render(f'Giant {name}', True, '#ffd75e'), (200, y - 26))
            self.display_surface.blit(self.small_font.render(tip, True, 'white'), (200, y + 2))
            y += 84
        y += 10
        for line in (*LATER_TIPS, self.page_line()):
            text = self.small_font.render(line, True, 'white')
            self.display_surface.blit(text, text.get_rect(center = (WIDTH // 2, y)))
            y += 40

    def help_with_things(self):
        pictures = {'barrel': Barrel((0, 0), []).image, 'shrine': Shrine((0, 0), []).image, 'chest': Chest((0, 0), []).image}
        y = 150
        for name, (label, tip) in THING_TIPS.items():
            if name == 'bounty':
                self.bounty_mark((130, y + 58))
            else:
                self.display_surface.blit(pictures[name], pictures[name].get_rect(center = (130, y)))
            self.display_surface.blit(self.small_font.render(label, True, '#ffd75e'), (200, y - 26))
            self.display_surface.blit(self.small_font.render(tip, True, 'white'), (200, y + 2))
            y += 92
        for line in (*FIGHT_TIPS, self.page_line('to go back')):
            text = self.small_font.render(line, True, 'white')
            self.display_surface.blit(text, text.get_rect(center = (WIDTH // 2, y)))
            y += 40

    def scores(self, runs, totals, fastest, stats, deaths, bests):
        # as every letter of the font is equally wide, spaces make columns
        widths = [max((len(str(run[column])) for run in runs), default = 0) for column in range(3)]
        lines = [f'{place}.  {score:>{widths[0]}}  -  round {number:>{widths[1]}}  -  {difficulty:<{widths[2]}}' for place, (score, number, difficulty) in enumerate(runs, 1)]
        self.banner('BEST RUNS', *(lines or ['No finished games yet']), '',
                    *(['Best score: ' + ' - '.join(f'{name} {score}' for name, score in bests.items())] if bests else []),
                    *(['Fastest win: ' + ' - '.join(f'{name} {clock_time(time)}' for name, time in fastest.items())] if fastest else []),
                    f"Rounds won: {stats['rounds']} - time played: {stats['seconds'] // 3600} h {stats['seconds'] // 60 % 60} min",
                    f"Furthest round: {max([stats['furthest'], *(number for _, number, _ in runs)])} - bosses defeated: {stats['bosses']}",
                    *([f'Most often defeated by {max(deaths, key = deaths.get)} ({max(deaths.values())} of {sum(deaths.values())})'] if deaths else []),
                    f'Monsters defeated: {sum(totals.values())}',
                    ' - '.join(f'{MONSTER_TIPS[name][0]} {count}' for name, count in totals.items()), f"Press {controls.prompt('S', 'RB')} to go back")

    def goals(self, reached):
        shade = pygame.Surface(self.display_surface.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 200))
        self.display_surface.blit(shade, (0, 0))
        title = self.big_font.render(f'GOALS {len(reached)} OF {len(GOALS)}', True, 'white')
        self.display_surface.blit(title, title.get_rect(center = (WIDTH // 2, 80)))
        for i, (name, (text, _)) in enumerate(GOALS.items()):
            done, y = name in reached, 130 + i * 21
            box = pygame.Rect(230, y + 2, 18, 18)
            pygame.draw.rect(self.display_surface, '#9dff7a' if done else '#777777', box, 0 if done else 3)
            self.display_surface.blit(self.small_font.render(text, True, 'white' if done else '#aaaaaa'), (270, y))
        text = self.small_font.render(f"Press {controls.prompt('G', 'LB')} to go back", True, 'white')
        self.display_surface.blit(text, text.get_rect(center = (WIDTH // 2, HEIGTH - 40)))

    def announce(self, title, lines, strength):
        """Words over the running game; strength goes from 1 to 0 as they fade."""
        small = self.news_font()
        parts = [part for line in lines for part in self.wrap(line, small)]
        words = [(font, text, y) for font, text, y in ((self.big_font, title, 150), *((small, part, 200 + (small.get_height() + 6) * i) for i, part in enumerate(parts))) if text]
        areas = [font.render(text, True, 'white').get_rect(center = (WIDTH // 2, y)) for font, text, y in words]
        band = areas[0].unionall(areas[1:]).inflate(48, 24) # or white letters are hard to read on flowers and snow
        shade = pygame.Surface(band.size, pygame.SRCALPHA)
        pygame.draw.rect(shade, (0, 0, 0, int(150 * strength)), shade.get_rect(), border_radius = 14)
        self.display_surface.blit(shade, band)
        for font, text, y in words:
            for colour, shift in (('#111111', 3), ('white', 0)):
                surface = font.render(text, True, colour)
                surface.set_alpha(int(255 * strength))
                self.display_surface.blit(surface, surface.get_rect(center = (WIDTH // 2 + shift, y + shift)))

    def bar(self, area, fraction, colour, name = None):
        """With a name, what was just lost stays visible for a moment."""
        pygame.draw.rect(self.display_surface, '#222222', area)
        filled = area.copy()
        if name:
            trail = self.trails[name] = max(fraction, self.trails.get(name, 0) - TRAIL_SPEED)
            filled.width = int(area.width * trail)
            pygame.draw.rect(self.display_surface, '#f3e3c3', filled)
        filled.width = int(area.width * fraction)
        pygame.draw.rect(self.display_surface, colour, filled)
        pygame.draw.rect(self.display_surface, '#111111', area, 3)

    def bar_numbers(self, area, text):
        for colour, shift in (('#111111', 1), ('white', 0)):
            surface = self.tiny_font.render(text, True, colour)
            self.display_surface.blit(surface, surface.get_rect(center = (area.centerx + shift, area.centery + shift)))

    def monster_bar(self, enemy, offset):
        area = pygame.Rect(0, 0, 50, 8)
        area.midbottom = enemy.rect.midtop - offset
        pygame.draw.rect(self.display_surface, '#222222', area)
        area.width = int(area.width * max(enemy.health, 0) / enemy.stats['health'])
        pygame.draw.rect(self.display_surface, 'red', area)

    def combo_bar(self, text, left):
        """A line under the combo that shrinks until it ends."""
        area = pygame.Rect(text.left, text.bottom, text.width, 5)
        pygame.draw.rect(self.display_surface, '#222222', area)
        area.width = round(area.width * left)
        area.right = text.right
        pygame.draw.rect(self.display_surface, '#ffd75e', area)

    def shield_ring(self, middle):
        radius = 44 + round(2 * math.sin(gameclock.now() / 200))
        pygame.draw.circle(self.display_surface, '#111111', middle, radius + 1, 5)
        pygame.draw.circle(self.display_surface, MAP_COLOURS['shield'], middle, radius, 3)

    def danger(self, middle, radius, share):
        """A circle on the ground that fills up until something happens there."""
        full = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(full, (255, 120, 60, 90), (radius, radius), max(1, round(radius * share)))
        self.display_surface.blit(full, (middle[0] - radius, middle[1] - radius))
        pygame.draw.circle(self.display_surface, '#111111', middle, radius + 1, 5)
        pygame.draw.circle(self.display_surface, '#ffd75e', middle, radius, 3)
        pygame.draw.circle(self.display_surface, '#ffd75e', middle, max(1, round(radius * share)), 2)

    def hurt_arc(self, middle, way, strength):
        """A red arc around the player on the side that a hit came from; it gets thinner."""
        way = pygame.math.Vector2(way).normalize() * 66
        points = [middle + way.rotate(turn) for turn in range(-32, 33, 8)]
        pygame.draw.lines(self.display_surface, '#111111', False, points, 4 + round(7 * strength))
        pygame.draw.lines(self.display_surface, '#ff5c57', False, points, 1 + round(6 * strength))

    def warning_mark(self, head):
        """Says the same as the red glow, for those who do not see red well."""
        x, y = head
        points = [(x - 14, y - 40), (x + 14, y - 40), (x, y - 10)]
        pygame.draw.polygon(self.display_surface, 'white', points)
        pygame.draw.polygon(self.display_surface, '#111111', points, 3)
        pygame.draw.line(self.display_surface, '#111111', (x, y - 34), (x, y - 26), 4)
        pygame.draw.line(self.display_surface, '#111111', (x, y - 22), (x, y - 19), 4)

    def bounty_mark(self, head):
        """A small target high above the marked monster."""
        middle = head[0], head[1] - 58
        for colour, radius in (('#111111', 14), ('white', 12), ('#e8433f', 9), ('white', 6), ('#e8433f', 3)):
            pygame.draw.circle(self.display_surface, colour, middle, radius)

    def blessing_mark(self, head):
        """The red gem of the shrine above the player."""
        x, y = head[0], head[1] - 14 + 3 * math.sin(gameclock.now() / 250)
        gem = [(x, y - 11), (x + 7, y), (x, y + 11), (x - 7, y)]
        pygame.draw.polygon(self.display_surface, '#e8433f', gem)
        pygame.draw.polygon(self.display_surface, '#111111', gem, 2)

    def stun_stars(self, head):
        """Three small stars that circle above a stunned monster."""
        for i in range(3):
            turn = math.radians(gameclock.now() * 0.36 + i * 120)
            middle = pygame.math.Vector2(head) + (math.cos(turn) * 28, math.sin(turn) * 8 - 12)
            points = [middle + pygame.math.Vector2(0, -8 if j % 2 == 0 else -3.5).rotate(j * 36) for j in range(10)]
            pygame.draw.polygon(self.display_surface, '#ffd75e', points)
            pygame.draw.polygon(self.display_surface, '#111111', points, 1)

    def sleep_mark(self, head):
        """Three letters z that rise from a sleeping monster."""
        for i in range(3):
            risen = (gameclock.now() / 2400 + i / 3) % 1 # from 0 to 1
            letter = self.tiny_font.render('z', True, '#dcebff')
            letter.set_alpha(round(255 * (1 - risen)))
            self.display_surface.blit(letter, (head[0] + 6 + 14 * risen, head[1] - 4 - 26 * risen))

    def boss_bar(self, boss):
        area = pygame.Rect(0, 0, 500, 20)
        area.midbottom = (WIDTH // 2, HEIGTH - 20)
        self.bar(area, max(boss.health, 0) / boss.stats['health'], '#e8433f' if boss.furious() else '#d9822b', 'boss')
        x = area.left + round(area.width * FURIOUS_HEALTH) # where it becomes furious
        pygame.draw.line(self.display_surface, '#111111', (x, area.top), (x, area.bottom - 1), 3)
        name = self.small_font.render(f'{"FURIOUS" if boss.furious() else "GIANT"} {boss.name.upper()}', True, 'white', '#222222')
        self.display_surface.blit(name, name.get_rect(midbottom = (WIDTH // 2, area.top - 4)))

    def notice(self, text):
        surface = self.news_font().render(f' {text} ', True, 'white', '#222222')
        self.display_surface.blit(surface, surface.get_rect(midtop = (WIDTH // 2, 12)))

    def hint(self, text, above_boss = False):
        """At the bottom of the screen; higher while the bar of a boss is there."""
        bottom = HEIGTH - (86 if above_boss else 60)
        for part in self.wrap(text, self.news_font(), HINT_WIDTH - self.news_font().size('  ')[0])[::-1]:
            surface = self.news_font().render(f' {part} ', True, '#ffd75e', '#222222')
            place = surface.get_rect(midbottom = (WIDTH // 2, bottom))
            self.display_surface.blit(surface, place)
            bottom = place.top

    def arrow(self, start, target, colour = '#e8433f', away = 90):
        """A small arrow beside the player that points towards something off screen."""
        way = pygame.math.Vector2(target) - start
        if way.magnitude() == 0:
            return
        way.scale_to_length(1)
        side = way.rotate(90)
        tip = start + way * away
        points = [tip, tip - way * 22 + side * 12, tip - way * 22 - side * 12]
        pygame.draw.polygon(self.display_surface, colour, points)
        pygame.draw.polygon(self.display_surface, '#111111', points, 3)

    def low_health_warning(self):
        # fades in and out about once per second
        strength = abs(gameclock.now() % 1000 - 500) / 500 if options.on('flashing') else 0.6
        for i in range(4):
            colour = (200, 30, 30, int(strength * (160 - 40 * i)))
            pygame.draw.rect(self.edge, colour, self.edge.get_rect().inflate(-12 * i, -12 * i), 6)
        self.display_surface.blit(self.edge, (0, 0))

    def move_name(self, name, ready, share):
        """White as far as the move has recharged, and gold for a moment once it works again."""
        left = self.fresh.get(name, 0)
        self.fresh[name] = max(0, left - 1) if ready else READY_FRAMES
        if ready:
            return self.small_font.render(name, True, '#ffd75e' if left else 'white', '#222222')
        text = self.small_font.render(name, True, '#777777', '#222222').convert() # or it has no room for white
        done = self.small_font.render(name, True, 'white', '#222222')
        text.blit(done, (0, 0), (0, 0, int(text.get_width() * share), text.get_height()))
        return text

    def draw(self, player, score, monsters_left, round_number, combo_factor, difficulty = 'Normal', combo_left = 0, challenge = None, record = False, clock = None):
        colours = {}
        lines = [f'SCORE {score}', f'MONSTERS LEFT {monsters_left}', f'ROUND {round_number}']
        if clock is not None:
            lines.append(f'CLOCK {clock_time(clock)}')
        if difficulty != 'Normal':
            lines.append(difficulty.upper())
        if challenge:
            lines.append(challenge[0])
            colours = dict([challenge])
        if record:
            colours[lines[0]] = '#ffd75e'
        if combo_factor > 1:
            lines.append(f'COMBO x{combo_factor:g}')
        for i, line in enumerate(lines):
            text = self.small_font.render(line, True, '#ffd75e' if line.startswith('COMBO') else colours.get(line, 'white'), '#222222')
            place = text.get_rect(topright = (WIDTH - 10, 10 + i * 28))
            self.display_surface.blit(text, place)
            if line.startswith('COMBO'):
                self.combo_bar(place, combo_left)

        if 0 < player.health <= player.max_health * LOW_HEALTH:
            self.low_health_warning()

        # upgrades make the bars longer, up to a limit
        self.health_rect.width = min(2 * player.max_health, 500)
        self.energy_rect.width = min(140 * player.max_energy // PLAYER_ENERGY, 500)
        self.bar(self.health_rect, player.health / player.max_health, 'red', 'health')
        self.bar(self.energy_rect, player.energy / player.max_energy, '#3a7bd5')
        for area, now, most in ((self.health_rect, player.health, player.max_health), (self.energy_rect, player.energy, player.max_energy)):
            self.bar_numbers(area, f'{int(now)}/{int(most)}')
        if player.short_of_energy():
            pygame.draw.rect(self.display_surface, '#ffd75e', self.energy_rect.inflate(4, 4), 4)

        # which moves are ready
        x = 10
        recharged = player.recharged()
        for name, ready in player.ready().items():
            text = self.move_name(name, ready, recharged[name])
            self.display_surface.blit(text, (x, 56))
            key = self.tiny_font.render(controls.name_for(name.lower()), True, '#ffd75e' if ready else '#777777', '#222222')
            self.display_surface.blit(key, (x, 56 + text.get_height()))
            x += max(text.get_width(), key.get_width()) + 8

        # what will soon be over
        x = 10
        for name, left, colour in (('Power', player.power_left(), '#ff9a3d'), ('Slowed', player.chill_left(), '#8fc4ff')):
            if left:
                text = self.small_font.render(f'{name} {math.ceil(left / 1000)}', True, colour, '#222222')
                self.display_surface.blit(text, (x, 98))
                x += text.get_width() + 8

        # hits in a row; when all but one are full, the next is a finishing blow
        hits = player.hits_in_a_row()
        for i in range(FINISHER_HITS):
            middle = (self.weapon_box.left + 14 + i * 26, self.weapon_box.top - 16)
            colour = '#ffd75e' if hits == FINISHER_HITS - 1 else 'white'
            pygame.draw.circle(self.display_surface, colour if i < hits else '#444444', middle, 8)
            pygame.draw.circle(self.display_surface, '#111111', middle, 9, 3)

        # current weapon
        pygame.draw.rect(self.display_surface, '#222222', self.weapon_box)
        pygame.draw.rect(self.display_surface, '#111111', self.weapon_box, 3)
        icon = self.weapon_icons[player.weapon_name]
        self.display_surface.blit(icon, icon.get_rect(center = self.weapon_box.center))
        if player.last_weapon and player.last_weapon != player.weapon_name:
            box = pygame.Rect(self.weapon_box.right + 6, self.weapon_box.bottom - 48, 48, 48)
            pygame.draw.rect(self.display_surface, '#222222', box)
            pygame.draw.rect(self.display_surface, '#111111', box, 3)
            icon = pygame.transform.scale_by(self.weapon_icons[player.last_weapon], 0.55)
            self.display_surface.blit(icon, icon.get_rect(center = box.center))
            key = self.tiny_font.render(controls.prompt('X', 'RS'), True, 'white')
            self.display_surface.blit(key, (box.x + 5, box.y + 3))
        number = self.small_font.render(str(list(WEAPONS).index(player.weapon_name) + 1), True, 'white')
        self.display_surface.blit(number, (self.weapon_box.x + 7, self.weapon_box.y + 4))
