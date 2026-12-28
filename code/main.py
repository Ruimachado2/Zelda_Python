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
NUMBER_ROWS = ((pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6),
               (pygame.K_KP1, pygame.K_KP2, pygame.K_KP3, pygame.K_KP4, pygame.K_KP5, pygame.K_KP6))
UPGRADE_KEYS = {key: place for row in NUMBER_ROWS for place, key in enumerate(row[:UPGRADES_OFFERED])}
SWAP_KEYS = [row[UPGRADES_OFFERED] for row in NUMBER_ROWS]
WEAPON_KEYS = {key: name for row in NUMBER_ROWS for key, name in zip(row, WEAPONS)}

OPTION_KEYS = {key: name for row in NUMBER_ROWS for key, name in zip(row, options.NAMES)}
VOLUME_KEYS = {pygame.K_MINUS: -0.1, pygame.K_KP_MINUS: -0.1, pygame.K_EQUALS: 0.1, pygame.K_PLUS: 0.1, pygame.K_KP_PLUS: 0.1}
MUSIC_KEYS = {pygame.K_COMMA: -0.1, pygame.K_PERIOD: 0.1}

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
        self.leaving = None # the key that would leave this round if it is pressed again
        self.best = highscore.load()
        self.saved = highscore.load_progress()

    @staticmethod
    def toggle_fullscreen():
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            return False # not every display can do it; stay in the window
        return True

    def handle_key(self, key):
        asked, self.leaving = self.leaving, None
        if self.state == 'paused' and key in (pygame.K_t, pygame.K_q, pygame.K_r) and self.level.kills and key != asked:
            self.leaving = key # the monsters defeated so far would be back, so ask first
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
        elif self.state == 'title' and key == pygame.K_s:
            self.before_help = self.state
            self.state = 'scores'
            self.records = highscore.load_runs(), highscore.load_totals(), highscore.load_fastest(), highscore.load_stats(), highscore.load_deaths()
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
            self.state = 'playing'
        elif self.state == 'title' and key == pygame.K_d:
            names = list(DIFFICULTIES)
            self.difficulty = names[(names.index(self.difficulty) + 1) % len(names)]
            highscore.save_difficulty(self.difficulty)
        elif self.state == 'title' and key == pygame.K_c and self.saved:
            self.level = Level.resume(self.saved)
            self.state = 'playing'
        elif self.state == 'playing' and key == pygame.K_RETURN and self.level.lost():
            self.level = Level(difficulty = self.level.difficulty)
        elif self.state == 'playing' and key in UPGRADE_KEYS and self.level.can_upgrade():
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
            pygame.image.save(self.screen, os.path.join(PICTURES, f'{name}.png'))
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
        self.state = 'title'

    def restart(self):
        self.level.leave()
        self.resume()
        self.level = self.level.again()

    def pause(self):
        self.state = 'paused'
        gameclock.pause()
        sound.pause()

    def interrupt(self):
        if self.state == 'playing' and not self.level.finished():
            self.pause()

    def resume(self):
        self.state = 'playing'
        gameclock.resume()
        sound.resume()

    def handle_event(self, event):
        controls.notice_use(event)
        if event.type == pygame.QUIT:
            self.level.leave()
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            self.handle_key(event.key)
        elif event.type == pygame.MOUSEWHEEL and self.state == 'playing' and not self.level.finished():
            self.level.player.next_weapon(-1 if event.y > 0 else 1)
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

    def show_cursor(self):
        """The mouse only has buttons to fight with, so hide the cursor while playing."""
        wanted = self.state != 'playing'
        if pygame.mouse.get_visible() != wanted:
            pygame.mouse.set_visible(wanted)

    def frame(self):
        self.show_cursor()
        self.screen.fill('black')
        if self.state == 'title':
            self.level.draw()
            self.level.ui.banner('PROJETO ESPASMA', f"Best score {self.best} - press {controls.prompt('S', 'RB')} for best runs, {controls.prompt('G', 'LB')} for goals", *self.start_lines(),
                f"Difficulty: {self.difficulty} - press {controls.prompt('D', 'Y')} to change",
                *controls.prompt((
                'Arrows or WASD move - Space attacks - Q or 1-5 switch weapon',
                'Shift dodges - E fireball - F thunder - V frost - R heals',
                'P pauses - M mutes - Tab hides the map - F11 fullscreen',
                'H for help - O options - Q quits'), (
                'Left stick moves - A attacks - RB switches weapon',
                'B dodges - X fireball - RT thunder - LT frost - Y heals',
                'Start pauses - LB hides the map - X help - A options')))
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
            self.level.ui.banner('OPTIONS', *(f"{controls.prompt(key, controls.OPTION_BUTTONS[key - 1])}: {text} {'on' if options.on(name) else 'off'}"
                for key, (name, text) in enumerate(options.NAMES.items(), 1)), f"Press {controls.prompt('O', 'Start')} to go back")
        elif self.state == 'paused' and self.leaving:
            self.level.draw()
            key, button, what = {pygame.K_t: ('T', 'Y', 'go to the title screen'), pygame.K_q: ('Q', 'Back', 'quit'), pygame.K_r: ('R', 'RB', 'start it again')}[self.leaving]
            self.level.ui.banner('LEAVE THIS ROUND?', 'You would have to start it again' if self.level.round_number > 1 else 'This game would be over',
                f"Press {controls.prompt(key, button)} again to {what}", f"Press {controls.prompt('P', 'Start')} to continue playing")
        elif self.state == 'paused':
            self.level.draw()
            upgrades = self.level.player.upgrades()
            self.level.ui.banner('PAUSED', *(f'Press {controls.prompt(key, button)} {what}' for key, button, what in (
                ('P', 'Start', 'to continue'), ('H', 'X', 'for help'), ('O', 'A', 'for options'), ('R', 'RB', 'to start this round again'), ('T', 'Y', 'for the title screen'), ('Q', 'Back', 'to quit'))),
                'Sound off - M turns it on' if sound.muted() else f'Volume {sound.level():.0%} - change with - and + (music with , and .)',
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

    def run(self):
        while True:
            for event in pygame.event.get():
                self.handle_event(event)

            self.frame()
            pygame.display.update()
            self.clock.tick(FPS)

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

