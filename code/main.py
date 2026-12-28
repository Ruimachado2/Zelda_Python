import argparse, os, sys, tempfile, time
import pygame
from random import choice
from settings import *
from level import Level
from minimap import MiniMap
import controls
import gameclock
import goals
import highscore
import options
import sound

# number row and number pad
NUMBER_ROWS = ((pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9),
               (pygame.K_KP1, pygame.K_KP2, pygame.K_KP3, pygame.K_KP4, pygame.K_KP5, pygame.K_KP6, pygame.K_KP7, pygame.K_KP8, pygame.K_KP9))
UPGRADE_KEYS = {key: place for row in NUMBER_ROWS for place, key in enumerate(row[:UPGRADES_OFFERED])}
SWAP_KEYS = [row[UPGRADES_OFFERED] for row in NUMBER_ROWS]
WEAPON_KEYS = {key: name for row in NUMBER_ROWS for key, name in zip(row, WEAPONS)}

OPTION_KEYS = {key: name for row in NUMBER_ROWS for key, name in zip(row, options.NAMES)}
MUSIC_OPTION = pygame.K_1 + list(options.NAMES).index('music')
# lines of the options with more than on and off: the keys that Left and Right stand for there
LESS_AND_MORE = {pygame.K_m: (pygame.K_MINUS, pygame.K_EQUALS), MUSIC_OPTION: (pygame.K_COMMA, pygame.K_PERIOD)}
VOLUME_KEYS = {pygame.K_MINUS: -0.1, pygame.K_KP_MINUS: -0.1, pygame.K_EQUALS: 0.1, pygame.K_PLUS: 0.1, pygame.K_KP_PLUS: 0.1}
MUSIC_KEYS = {pygame.K_COMMA: -0.1, pygame.K_PERIOD: 0.1}

ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
STEPS = {pygame.K_UP: -1, pygame.K_DOWN: 1, pygame.K_LEFT: -1, pygame.K_RIGHT: 1}
FIRST_CHOICE = {'title': pygame.K_RETURN, 'leaving': pygame.K_p} # where the cursor starts, if not at the top

PICTURES = './screenshots'

class Game():
    def __init__(self):

        #general setup
        # asset paths are relative to the project root
        os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
        pygame.init()
        if not pygame.mixer.get_init():
            # no speakers or headphones: play silently instead of failing
            os.environ['SDL_AUDIODRIVER'] = 'dummy'
            pygame.mixer.init()
        self.screen = pygame.display.set_mode((WIDTH,HEIGTH), pygame.SCALED | pygame.RESIZABLE) # the picture scales with the window
        pygame.display.set_caption("PROJETO ESPASMA")
        self.full = highscore.load_fullscreen() and self.toggle_fullscreen() # as it was last time
        self.clock = pygame.time.Clock()

        pygame.mixer.music.load('./audio/main.ogg')
        options.load()
        controls.load_keys()
        sound.apply(highscore.load_volume(), False, highscore.load_music_volume())
        pygame.mixer.music.play(-1) # loop forever
        self.difficulty = highscore.load_difficulty()
        self.level = Level(difficulty = self.difficulty)
        pygame.display.set_icon(self.level.player.image)
        self.state = 'title'
        self.notice = '' # a few words at the top for a moment
        self.notice_end = 0
        self.wants_picture = False
        controls.used(True) # if there is one, until a key is pressed
        self.changing = None # the move that is waiting for its new key
        self.leaving = None # the key that would leave this round if it is pressed again
        self.cursors = {} # screen -> the key that its chosen line stands for, once it was moved
        self.best = highscore.load()
        self.saved = highscore.load_progress()

    @staticmethod
    def toggle_fullscreen():
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            return False # not every display can do it; stay in the window
        return True

    def screen_name(self):
        if self.state == 'playing' and self.level.finished():
            return 'over'
        if self.changing:
            return 'changing'
        return 'leaving' if self.state == 'paused' and self.leaving else self.state

    def choices(self):
        """The lines of this screen that can be chosen, or how they begin, each with the key that it stands for."""
        lines = {'title': self.title_lines, 'paused': self.pause_lines, 'leaving': self.leaving_lines, 'options': self.option_lines, 'over': self.end_lines, 'keys': self.key_lines}.get(self.screen_name())
        return lines() if lines else []

    def chosen(self):
        """The line that the cursor is on, with its key; None twice on a screen without a choice."""
        choices = self.choices()
        first = pygame.K_2 if self.screen_name() == 'over' and controls.connected() else FIRST_CHOICE.get(self.screen_name()) # X, A and B are the three upgrades
        wanted = self.cursors.get(self.screen_name(), first)
        return next((choice for choice in choices if choice[1] == wanted), choices[0] if choices else (None, None))

    def move_cursor(self, step):
        keys = [key for _, key in self.choices()]
        self.cursors[self.screen_name()] = keys[(keys.index(self.chosen()[1]) + step) % len(keys)]

    def change_option(self, step):
        """Left or Right on the marked line."""
        key = self.chosen()[1]
        if key in LESS_AND_MORE:
            self.handle_key(LESS_AND_MORE[key][step > 0])
        elif key in OPTION_KEYS:
            self.handle_key(key)

    def new_key(self, key):
        """A key was pressed for the move that waits for one."""
        if key == pygame.K_ESCAPE:
            self.changing = None
        elif key in controls.FIXED:
            self.tell('That key is needed for something else')
        elif key:
            controls.change_key(self.changing, key)
            self.changing = None

    def handle_key(self, key):
        if self.changing:
            self.new_key(key)
            return
        if key in STEPS and self.choices() and not self.level.lost(): # then they may still be walking
            if key in (pygame.K_UP, pygame.K_DOWN):
                self.move_cursor(STEPS[key])
            elif self.state == 'options':
                self.change_option(STEPS[key])
            return
        if key in ENTER_KEYS:
            key = self.chosen()[1] or pygame.K_RETURN
        asked, self.leaving = self.leaving, None
        if self.state == 'paused' and key in (pygame.K_t, pygame.K_q, pygame.K_r) and self.level.kills and key != asked:
            self.leaving = key # the monsters defeated so far would be back, so ask first
            self.cursors.pop('leaving', None)
        elif key == pygame.K_m:
            sound.apply(muted = not sound.muted())
            self.tell_volume()
        elif key in VOLUME_KEYS:
            sound.apply(sound.level() + VOLUME_KEYS[key], False)
            highscore.save_volume(sound.level())
            self.tell_volume()
        elif key in MUSIC_KEYS:
            sound.apply(music = sound.music_level() + MUSIC_KEYS[key])
            highscore.save_music_volume(sound.music_level())
            self.tell(f'Music {sound.music_level():.0%}' if options.on('music') else 'The music is switched off')
        elif key == pygame.K_TAB:
            MiniMap.change()
        elif key == pygame.K_F11:
            if self.toggle_fullscreen():
                self.full = not self.full
                highscore.save_fullscreen(self.full)
        elif key == pygame.K_F12:
            self.wants_picture = True # taken once this frame is drawn
        elif self.state in ('title', 'paused') and key == pygame.K_h:
            self.before_help = self.state
            self.state = 'help'
            self.help_page = 1
        elif self.state == 'help' and key == pygame.K_h and self.help_page < HELP_PAGES:
            self.help_page += 1
        elif self.state == 'help' and key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.help_page = max(1, min(HELP_PAGES, self.help_page + STEPS[key]))
        elif self.state == 'title' and key == pygame.K_s:
            self.before_help = self.state
            self.state = 'scores'
            self.records = highscore.load_runs(), highscore.load_totals(), highscore.load_fastest(), highscore.load_stats(), highscore.load_deaths(), highscore.load_bests()
        elif self.state == 'title' and key == pygame.K_g:
            self.before_help = self.state
            self.state = 'goals'
            self.goals = goals.reached()
        elif self.state in ('title', 'paused') and key == pygame.K_o:
            self.before_help = self.state
            self.state = 'options'
        elif self.state == 'options' and key in OPTION_KEYS:
            options.toggle(OPTION_KEYS[key])
            sound.apply() # one of them is the music
        elif self.state == 'options' and key == pygame.K_k:
            self.state = 'keys'
        elif self.state == 'keys':
            self.changing = next((move for move, (_, normal) in controls.CHANGEABLE.items() if key == normal), None)
            if key == pygame.K_BACKSPACE:
                controls.reset_keys()
            elif key in (pygame.K_ESCAPE, pygame.K_o, pygame.K_k, pygame.K_p):
                self.state = 'options'
        elif self.state in ('help', 'scores', 'options', 'goals'):
            if key in (pygame.K_h, pygame.K_s, pygame.K_o, pygame.K_g, pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_p):
                self.state = self.before_help
        elif key == pygame.K_t and (self.state == 'paused' or self.state == 'playing' and self.level.lost()):
            self.go_to_title()
        elif self.state == 'paused' and key == pygame.K_r:
            self.restart()
        elif self.state in ('paused', 'title') and key == pygame.K_q:
            pygame.event.post(pygame.event.Event(pygame.QUIT)) # fullscreen has no close button
        elif self.state == 'title' and key == pygame.K_RETURN:
            if self.level.difficulty != self.difficulty:
                self.level = Level(difficulty = self.difficulty)
            self.level.player.ignore_held()
            self.state = 'playing'
        elif self.state == 'title' and key == pygame.K_d:
            names = list(DIFFICULTIES)
            self.difficulty = names[(names.index(self.difficulty) + 1) % len(names)]
            highscore.save_difficulty(self.difficulty)
        elif self.state == 'title' and key == pygame.K_c and self.saved:
            self.level = Level.resume(self.saved)
            self.state = 'playing'
        elif self.state == 'playing' and key == pygame.K_RETURN and self.level.lost():
            self.cursors.clear()
            self.level = Level(difficulty = self.level.difficulty)
        elif self.state == 'playing' and key in UPGRADE_KEYS and self.level.can_upgrade():
            self.cursors.clear()
            self.level = self.level.next_round(self.level.offers[UPGRADE_KEYS[key]])
        elif self.state == 'playing' and key in SWAP_KEYS and self.level.can_swap():
            self.level.swap_offers()
        elif self.state == 'playing' and key in WEAPON_KEYS and not self.level.finished():
            self.level.player.wanted_weapon = WEAPON_KEYS[key]
        elif self.state == 'playing' and key == pygame.K_x and not self.level.finished():
            self.level.player.wanted_weapon = self.level.player.last_weapon
        elif self.state == 'playing' and key in (pygame.K_p, pygame.K_ESCAPE) and not self.level.finished():
            self.pause()
        elif self.state == 'paused' and key in (pygame.K_p, pygame.K_ESCAPE):
            self.resume()

    def tell(self, text):
        self.notice = text
        self.notice_end = pygame.time.get_ticks() + NOTICE_TIME # also while paused, when the game's clock stands still

    def tell_volume(self):
        self.tell('Sound off' if sound.muted() else f'Volume {sound.level():.0%}')

    def take_picture(self):
        name = time.strftime('%Y-%m-%d %H-%M-%S')
        try:
            os.makedirs(PICTURES, exist_ok = True)
            same = sum(one.startswith(name) for one in os.listdir(PICTURES)) # taken within this second
            pygame.image.save(self.screen, os.path.join(PICTURES, f'{name} ({same + 1}).png' if same else f'{name}.png'))
            self.tell('Picture saved in screenshots')
        except (OSError, pygame.error):
            self.tell('The picture could not be saved')

    def go_to_title(self):
        gameclock.resume()
        sound.resume()
        self.level.leave()
        self.level = Level(difficulty = self.difficulty)
        self.best = highscore.load()
        self.saved = highscore.load_progress()
        self.cursors.clear()
        self.state = 'title'

    def restart(self):
        self.level.leave()
        self.resume()
        self.level = self.level.again()

    def pause(self):
        self.state = 'paused'
        self.cursors.clear()
        gameclock.pause()
        sound.pause()

    def interrupt(self):
        if self.state == 'playing' and not self.level.finished():
            self.pause()

    def resume(self):
        self.state = 'playing'
        self.level.player.ignore_held()
        gameclock.resume()
        sound.resume()

    def handle_event(self, event):
        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            self.point(event) # before the click changes what the lines say, from buttons to keys
        controls.notice_use(event)
        if event.type == pygame.QUIT:
            self.level.leave()
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            self.handle_key(event.key)
        elif event.type == pygame.MOUSEWHEEL and event.y and self.state == 'playing' and not self.level.finished():
            self.level.player.next_weapon(-1 if event.y > 0 else 1)
        elif event.type in (pygame.JOYAXISMOTION, pygame.JOYHATMOTION):
            key = controls.steer(event)
            if key: # a stick is never quite still, and that must not count as an answer
                self.handle_key(key)
        elif event.type == pygame.JOYBUTTONDOWN and self.leaving and event.button == controls.B:
            self.leaving = None # back to the pause screen
        elif event.type == pygame.JOYBUTTONDOWN:
            self.handle_key(controls.key_for(event.button, self.state, self.level))
        elif event.type == pygame.JOYDEVICEADDED:
            controls.connect(event.device_index)
        elif event.type == pygame.JOYDEVICEREMOVED:
            if controls.disconnect(event.instance_id):
                self.interrupt()
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.interrupt() # the player switched to another window

    def start_lines(self):
        if self.saved:
            saved = f"round {self.saved['round']} ({self.saved['difficulty'].lower()}, score {self.saved['score']})"
            return f"Press {controls.prompt('C', 'Back')} to continue {saved}", f"Press {controls.prompt('Enter', 'Start')} for a new game"
        return (f"Press {controls.prompt('Enter', 'Start')} to start",)

    def title_lines(self):
        lines = list(self.start_lines())
        if self.cursors.get('title', pygame.K_RETURN) != pygame.K_RETURN:
            lines[-1] = 'Start a new game' # Enter chooses another line now
        return [*zip(lines[::-1], (pygame.K_RETURN, pygame.K_c))][::-1] + [
            (f"Difficulty: {self.difficulty} - press {controls.prompt('D', 'Y')} to change", pygame.K_d),
            (f"Press {controls.prompt('S', 'RB')} for best runs", pygame.K_s),
            (f"Press {controls.prompt('G', 'LB')} for goals", pygame.K_g),
            (f"Press {controls.prompt('H', 'X')} for help", pygame.K_h),
            (f"Press {controls.prompt('O', 'B')} for options", pygame.K_o),
            (controls.prompt('Press Q to quit', 'Quit'), pygame.K_q)]

    @staticmethod
    def pause_lines():
        return [(f'Press {controls.prompt(name, button)} {what}', key) for name, button, what, key in (
            ('P', 'Start', 'to continue', pygame.K_p), ('H', 'X', 'for help', pygame.K_h), ('O', 'B', 'for options', pygame.K_o),
            ('R', 'RB', 'to start this round again', pygame.K_r), ('T', 'Y', 'for the title screen', pygame.K_t), ('Q', 'Back', 'to quit', pygame.K_q))]

    @staticmethod
    def option_lines():
        lines = []
        for key, (name, text) in enumerate(options.NAMES.items(), 1):
            line = f"{text} {'on' if options.on(name) else 'off'}" + (f', {sound.music_level():.0%}' if name == 'music' else '')
            lines.append((controls.prompt(f'{key}: {line}', line), pygame.K_0 + key))
        volume = 'Sound off' if sound.muted() else f'Volume {sound.level():.0%}'
        return [*lines, (controls.prompt(f'M: {volume}', volume), pygame.K_m), (controls.prompt('K: Choose keys', 'Choose keys'), pygame.K_k),
                (f"Press {controls.prompt('O', 'B')} to go back", pygame.K_ESCAPE)]

    @staticmethod
    def key_lines():
        # each line stands for the normal key of its move
        return [*((f'{text}: {pygame.key.name(controls.key_of(move)).capitalize()}', normal) for move, (text, normal) in controls.CHANGEABLE.items()),
                ('All as they were at first', pygame.K_BACKSPACE), (f"Press {controls.prompt('Esc', 'B')} to go back", pygame.K_ESCAPE)]

    def end_lines(self):
        if self.level.lost():
            return [(f"Press {controls.prompt('Enter', 'Start')} ", pygame.K_RETURN), (f"Press {controls.prompt('T', 'Back')} ", pygame.K_t)]
        if not self.level.can_upgrade():
            return []
        others = [(f"Press {controls.prompt('4', 'Y')} ", SWAP_KEYS[0])] if self.level.can_swap() else []
        return [*((f'{place + 1}: ', key) for place, key in enumerate(NUMBER_ROWS[0][:UPGRADES_OFFERED])), *others]

    def leaving_lines(self):
        name, button, what = {pygame.K_t: ('T', 'Y', 'go to the title screen'), pygame.K_q: ('Q', 'Back', 'quit'), pygame.K_r: ('R', 'RB', 'start it again')}[self.leaving]
        return [(f"Press {controls.prompt(name, button)} again to {what}", self.leaving), (f"Press {controls.prompt('P', 'Start')} to continue playing", pygame.K_p)]

    def line_at(self, place):
        """The key of the line at this place on the screen, or None."""
        lines = [line for line, area in self.level.ui.places if area.collidepoint(place)]
        return next((key for start, key in self.choices() for line in lines if line.startswith(start)), None)

    def point(self, event):
        """The mouse was moved or clicked."""
        key, screen = self.line_at(event.pos), self.screen_name()
        if event.type == pygame.MOUSEMOTION:
            if key:
                self.cursors[screen] = key
        elif event.button == 1 and screen in ('help', 'scores', 'goals'):
            self.handle_key(pygame.K_h) # on, or back
        elif event.button == 1 and key and (screen != 'over' or self.cursors.get(screen) == key): # there it could be a swing that came too late
            self.handle_key(key)

    def show_cursor(self):
        """While playing the mouse only has buttons to fight with, so hide the cursor."""
        wanted = self.screen_name() != 'playing'
        if pygame.mouse.get_visible() != wanted:
            pygame.mouse.set_visible(wanted)

    def frame(self):
        gameclock.set_speed(self.speed())
        self.show_cursor()
        self.screen.fill('black')
        self.level.ui.chosen = self.chosen()[0]
        self.level.ui.places.clear()
        if self.state == 'title':
            name = controls.name_for
            self.level.draw()
            self.level.ui.banner('PROJETO ESPASMA', f'Best score {self.best}', *(line for line, _ in self.title_lines()),
                *controls.prompt((
                f"Arrows or WASD move - {name('attack')} attacks - {name('weapon')} or 1-5 switch weapon",
                f"{name('dodge')} dodges - {name('fire')} fireball - {name('thunder')} thunder - {name('frost')} frost - {name('heal')} heals",
                'P pauses - M mutes - Tab changes the map - F11 fullscreen'), (
                'Left stick moves - A attacks - RB switches weapon',
                'B dodges - X fireball - RT thunder - LT frost - Y heals',
                'Start pauses - LB changes the map')))
        elif self.state == 'help':
            self.level.draw()
            self.level.ui.help(self.help_page)
        elif self.state == 'scores':
            self.level.draw()
            self.level.ui.scores(*self.records)
        elif self.state == 'goals':
            self.level.draw()
            self.level.ui.goals(self.goals)
        elif self.state == 'options':
            self.level.draw()
            self.level.ui.banner('OPTIONS', *(line for line, _ in self.option_lines()), controls.prompt('Left and Right change the marked line', 'The stick changes the marked line'))
        elif self.state == 'keys':
            self.level.draw()
            self.level.ui.banner('KEYS', *([f'Press the new key for: {controls.CHANGEABLE[self.changing][0]}', f"{controls.prompt('Esc', 'B')} leaves it as it is"] if self.changing
                else [line for line, _ in self.key_lines()]))
        elif self.state == 'paused' and self.leaving:
            self.level.draw()
            self.level.ui.banner('LEAVE THIS ROUND?', 'You would have to start it again' if self.level.round_number > 1 else 'This game would be over',
                *(line for line, _ in self.leaving_lines()))
        elif self.state == 'paused':
            self.level.draw()
            upgrades = self.level.player.upgrades()
            self.level.ui.banner('PAUSED', *(line for line, _ in self.pause_lines()),
                controls.prompt('Sound off - M turns it on', 'Sound off - turn it on in the options') if sound.muted() else
                f"Volume {sound.level():.0%} - change {controls.prompt('with - and + (music with , and .)', 'it in the options')}",
                self.level.so_far(),
                *([self.level.challenge.describe()] if self.level.challenge else []),
                *([f'Your upgrades: {upgrades}'] if upgrades else []))
        else:
            self.level.run()
        if self.wants_picture:
            self.wants_picture = False
            self.take_picture()
        if pygame.time.get_ticks() < self.notice_end:
            self.level.ui.notice(self.notice)

    @staticmethod
    def speed():
        return SLOWER if options.on('slow') else 1

    def run(self):
        while True:
            for event in pygame.event.get():
                self.handle_event(event)

            self.frame()
            pygame.display.update()
            self.clock.tick(FPS * self.speed()) # everything moves a little each frame, so fewer frames make it slower

def try_round(number, difficulty):
    """A game that begins in this round with random upgrades, and leaves the real save file alone."""
    highscore.PATH = os.path.join(tempfile.mkdtemp(), 'savegame.json')
    game = Game()
    level = Level(1, 0, difficulty)
    for _ in range(number - 1):
        name = choice(level.open_upgrades())
        setattr(level.player, name, getattr(level.player, name) + UPGRADES[name][1])
    game.level = Level.resume({'round': number, 'score': 0, 'difficulty': difficulty, **level.player.gear()})
    game.state = 'playing'
    return game

def main(words = None):
    parser = argparse.ArgumentParser(description = 'Play the game.')
    parser.add_argument('--round', type = int, help = 'try this round with random upgrades; nothing is saved')
    parser.add_argument('--difficulty', choices = DIFFICULTIES, default = 'Normal', help = 'for --round')
    args = parser.parse_args(words)
    if args.round is not None and args.round < 1:
        parser.error('--round starts at 1')
    return try_round(args.round, args.difficulty) if args.round else Game()

if __name__ == '__main__':
    main().run()

