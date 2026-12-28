from unittest import mock
from helpers import *
from pickup import HealingLeaf
from rounds import growth
from hazards import Hazard
from goals import GOALS
import gameclock
import controls
import options
import particles
import goals
import level as level_module
from challenge import CHALLENGES
from level import Level

class Scores(GameTest):
    def win(self, seconds):
        self.player.hits_taken = 1 # or there would be a bonus
        self.game.level.play_time = seconds
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.level.offers = ['max_health', 'max_energy', 'strength'] # normally random
        return self.level.score

    def test_faster_wins_score_more_and_bonus_counts_once(self):
        first = TIME_BONUS - 100 * TIME_BONUS_LOSS
        self.assertEqual(self.win(100), first)
        self.game.handle_key(pygame.K_1)
        self.level.challenge = None # it would add points too
        self.assertEqual(self.win(9999), first) # carried over, with no bonus for a slow round

    def test_rounds_get_harder_until_the_player_dies(self):
        score = self.win(100)
        self.game.handle_key(pygame.K_1)
        self.assertEqual((self.level.round_number, self.level.score), (2, score))
        enemy = next(e for e in self.level.enemy_sprites if e.name == 'squid' and not e.golden)
        self.assertEqual(enemy.health, round(MONSTERS['squid']['health'] * (1 + ROUND_GROWTH)))
        self.assertEqual(enemy.stats['damage'], round(MONSTERS['squid']['damage'] * (1 + ROUND_DAMAGE_GROWTH)))
        self.assertEqual(MONSTERS['squid']['health'], 100)
        self.player.health = 0
        self.frames()
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual((self.level.round_number, self.level.score), (1, 0))

    def test_later_rounds_are_tougher_and_shuffled(self):
        def monsters(level):
            return sorted((e.name, e.rect.center) for e in level.enemy_sprites)
        first = monsters(self.level)
        self.assertEqual(first, monsters(Level())) # the first round never changes
        home = pygame.math.Vector2(self.player.rect.center)
        for number in (2, 4, 30):
            later = Level(number)
            names = [e.name for e in later.enemy_sprites]
            self.assertEqual(len(names), len(first))
            self.assertGreater(names.count('raccoon'), 2)
            self.assertCountEqual([pos for _, pos in monsters(later)], [pos for _, pos in first])
            if number < 30:
                self.assertTrue(all(home.distance_to(e.rect.center) > RACCOON_DISTANCE - TILESIZE
                                    for e in later.enemy_sprites if e.name in ('raccoon', 'spirit')))

    def test_upgrades_add_up_and_are_lost_on_death(self):
        self.game.handle_key(pygame.K_1)
        self.assertEqual(self.level.round_number, 1) # only after winning
        self.player.weapon_name, self.player.wanted_weapon = 'axe', None
        for key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_KP3):
            self.win(100)
            self.game.handle_key(key)
        self.assertEqual((self.level.round_number, self.player.weapon_name), (5, 'axe'))
        self.assertEqual((self.player.health, self.player.max_health), (PLAYER_HEALTH + 30,) * 2)
        self.assertEqual((self.player.energy, self.player.max_energy), (PLAYER_ENERGY + 20,) * 2)
        self.open_ground()
        enemy = self.monster('squid', 60, speed = 0, attack_radius = 0)
        before = enemy.health
        self.swing()
        self.assertEqual(before - enemy.health, round(WEAPONS['axe']['damage'] * 1.4))
        self.player.health = 1
        self.player.heal(999)
        self.assertEqual(self.player.health, PLAYER_HEALTH + 30)
        self.player.energy = 0
        self.frames(FPS)
        self.assertAlmostEqual(self.player.energy, ENERGY_PER_SECOND * (PLAYER_ENERGY + 20) / PLAYER_ENERGY)
        self.player.health = 0
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual((self.player.max_health, self.player.max_energy, self.player.strength), (PLAYER_HEALTH, PLAYER_ENERGY, 1))

    def restart(self):
        self.game = Game()

    def test_progress_survives_closing_the_game_until_death(self):
        self.restart()
        self.assertIsNone(self.game.saved)
        self.game.handle_key(pygame.K_c)
        self.assertEqual(self.game.state, 'title') # nothing to continue
        self.game.handle_key(pygame.K_RETURN)
        self.player.weapon_name = 'lance'
        score = self.win(100)
        self.game.handle_key(pygame.K_3)
        self.restart()
        self.frames()
        self.game.handle_key(pygame.K_c)
        self.assertEqual((self.level.round_number, self.level.score, self.player.weapon_name), (2, score, 'lance'))
        self.assertAlmostEqual(self.player.strength, 1.2)
        self.player.health = 0
        self.frames()
        self.restart()
        self.assertIsNone(self.game.saved)
        self.assertEqual(highscore.load(), score)

    def test_a_short_new_game_keeps_an_older_saved_round(self):
        self.win(100)
        self.game.handle_key(pygame.K_1)
        self.restart()
        self.game.handle_key(pygame.K_RETURN) # a new game, not the saved one
        self.assertEqual(self.level.round_number, 1)
        self.player.health = 0
        self.frames()
        self.game.handle_key(pygame.K_t)
        self.assertEqual(self.game.saved['round'], 2)

    def test_broken_progress_is_ignored(self):
        good = {'round': 2, 'score': 5, 'weapon': 'axe', 'difficulty': 'Normal', 'upgrades': {'max_health': 100, 'max_energy': 60, 'strength': 1.2}}
        highscore.save_progress(good)
        self.assertEqual({**highscore.load_progress()['upgrades'], **good['upgrades']}, highscore.load_progress()['upgrades'])
        self.assertEqual(highscore.load_progress()['upgrades']['luck'], 1) # an older save without luck
        self.assertEqual({**highscore.load_progress(), 'upgrades': good['upgrades']}, good)
        for change in ({'round': 'two'}, {'round': 1}, {'score': None}, {'weapon': 'spoon'}, {'weapon': []}, {'upgrades': None}, {'upgrades': {'luck': 0}},
                       {'upgrades': {'max_health': float('nan'), 'max_energy': 60, 'strength': 1}}):
            highscore.save_progress({**good, **change})
            self.assertIsNone(highscore.load_progress(), change)
        highscore.save_progress([1])
        self.assertIsNone(highscore.load_progress())

    def test_quick_kills_are_worth_more(self):
        def kill():
            enemy = next(e for e in self.level.enemy_sprites if e.name == 'bamboo')
            before = self.level.score
            self.level.hit_enemy(enemy, 999, object(), (0, 0))
            return (self.level.score - before) / MONSTERS['bamboo']['score']
        self.assertEqual([kill() for _ in range(6)], [1, 1.5, 2, 2.5, 3, 3])
        self.player.take_damage = lambda amount: False
        self.frames(FPS * COMBO_TIME // 1000 + 1)
        self.assertEqual([kill(), kill()], [1, 1.5])

    def test_three_different_upgrades_are_offered_and_do_not_change(self):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames()
        offers = list(self.level.offers)
        self.assertEqual(len(set(offers)), UPGRADES_OFFERED)
        self.frames(UPGRADE_DELAY)
        self.assertEqual(self.level.offers, offers)
        self.game.handle_key(pygame.K_2)
        self.assertAlmostEqual(getattr(self.player, offers[1]), UPGRADES[offers[1]][1] + UPGRADES[offers[1]][2])

    def test_a_new_player_has_the_starting_values(self):
        for name, (_, _, start) in UPGRADES.items():
            self.assertEqual(getattr(self.player, name), start, name)

    def test_speed_dodge_and_luck_upgrades_work(self):
        self.open_ground()
        def walked():
            before = self.player.pos.x
            self.hold(pygame.K_LEFT)
            self.frames(20)
            self.hold()
            self.frames()
            return before - self.player.pos.x
        slow = walked()
        self.player.speed += UPGRADES['speed'][1]
        self.assertGreater(walked(), slow)

        self.player.dodge_rate = 2
        self.player.dodge()
        self.frames(int(FPS * DODGE_COOLDOWN / 2000) + 2)
        self.assertTrue(self.player.can_dodge())

        bamboo = [e for e in self.level.enemy_sprites if e.name == 'bamboo']
        with mock.patch('loot.random', return_value = MONSTERS['bamboo']['drop'] * 1.4):
            self.level.hit_enemy(bamboo[0], 999, object(), (0, 0))
            self.assertFalse(self.level.pickup_sprites)
            self.player.luck += UPGRADES['luck'][1]
            self.level.hit_enemy(bamboo[1], 999, object(), (0, 0))
            self.assertTrue(self.level.pickup_sprites)

    def test_best_score_is_kept(self):
        best = self.win(10)
        self.assertEqual(highscore.load(), best)
        self.assertFalse(highscore.submit(best - 1))
        self.assertEqual(highscore.load(), best)

    def test_broken_save_file_is_ignored(self):
        for text in ('not json', '[]', '{"best_score": null}'):
            with open(highscore.PATH, 'w') as file:
                file.write(text)
            self.assertEqual(highscore.load(), 0)

class ComboTimer(GameTest):
    def test_the_bar_shrinks_until_the_combo_ends(self):
        self.open_ground()
        self.assertEqual(self.level.combo_left(), 0)
        for enemy in self.level.enemy_sprites.sprites()[:2]:
            self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
        self.assertEqual(self.level.combo_left(), 1)
        with mock.patch.object(self.level.ui, 'combo_bar', wraps = self.level.ui.combo_bar) as bar:
            self.frames(FPS)
            shares = [call.args[1] for call in bar.call_args_list]
            self.assertEqual(shares, sorted(shares, reverse = True))
            self.assertAlmostEqual(shares[-1], 1 - 1000 / COMBO_TIME, 1)
            self.game.handle_key(pygame.K_p)
            left = self.level.combo_left()
            self.frames(FPS)
            self.assertEqual(self.level.combo_left(), left) # stands still while paused
            self.game.handle_key(pygame.K_p)
            self.frames(FPS * 5)
            bar.reset_mock()
            self.frames()
            bar.assert_not_called()
        self.assertEqual(self.level.combo_left(), 0)

class ComboEnergy(GameTest):
    def test_only_kills_soon_after_another_give_energy(self):
        self.player.energy = 0
        def kill():
            before = self.player.energy
            self.level.hit_enemy(self.level.enemy_sprites.sprites()[-1], 10 ** 6, object(), (0, 0))
            return self.player.energy - before
        self.assertEqual([kill(), kill(), kill()], [0, COMBO_ENERGY, COMBO_ENERGY])
        self.level.last_kill -= COMBO_TIME
        self.assertEqual(kill(), 0)

class Points(GameTest):
    def test_a_kill_shows_the_points_it_gave(self):
        shown = []
        class Number(particles.FloatingNumber):
            def __init__(number, amount, *rest, **more):
                shown.append(amount)
                super().__init__(amount, *rest, **more)
        self.game.level = Level(1, 0, 'Hard')
        squids = [enemy for enemy in self.level.enemy_sprites if enemy.name == 'squid'][:2]
        with mock.patch('combat.FloatingNumber', Number):
            for squid in squids:
                squid.alert = True
                self.level.hit_enemy(squid, 1, object(), (0, 0))
                before = self.level.score
                self.level.hit_enemy(squid, 10 ** 6, object(), (0, 0))
                self.assertIn(f'+{self.level.score - before}', shown)
        self.assertEqual([text for text in shown if type(text) is str], ['+150', '+225'])

class Challenges(GameTest):
    def start(self, number):
        self.game.level = Level(number)
        self.player.luck = 0
        return self.level

    def win(self):
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.level.finish()
        return self.level.score - round(TIME_BONUS - int(self.level.play_time) * TIME_BONUS_LOSS) - UNTOUCHED_BONUS * (self.player.hits_taken == 0)

    def test_the_first_round_has_none_and_then_they_take_turns(self):
        self.assertIsNone(self.level.challenge)
        texts = [Level(number).challenge.text for number in range(2, 2 + len(CHALLENGES) + 1)]
        self.assertEqual(len(set(texts)), len(CHALLENGES))
        self.assertEqual(texts[0], texts[-1])

    def test_each_can_be_met_and_missed(self):
        def hurt():
            for _ in range(6):
                self.player.hurt_time = None
                self.player.take_damage(1)
        def dodge():
            for _ in range(3):
                self.player.dodge_rewarded = False
                self.player.avoid()
        def defeat():
            for enemy in self.level.enemy_sprites.sprites()[:3]:
                self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
            self.level.score = 0
        def dawdle():
            self.level.play_time = 301
        def finish():
            for swing in range(30): # every third is one
                self.player.start_attack()
                self.player.attack_time += swing # no two at the same moment
                self.player.landed()
                self.player.landed() # a second monster in one swing does not count
                self.assertEqual(self.player.finishers, (swing + 1) // 3)
        def give_back():
            self.player.returned_flames = 3
        for number, change in enumerate((hurt, dodge, lambda: self.player.cast_fireball(), defeat, dawdle, finish, give_back), 2):
            self.start(number)
            before = self.level.challenge.met()
            self.assertEqual(self.win(), CHALLENGE_BONUS * before, number)
            self.start(number)
            change()
            self.assertEqual(self.level.challenge.met(), not before, number)
            self.assertIn('done' if not before else 'missed', self.level.challenge.describe())
            self.assertEqual(self.win(), CHALLENGE_BONUS * (not before), number)

    def test_the_screen_shows_how_it_is_going(self):
        def progress(number, **counts):
            level = self.start(number)
            for name, value in counts.items():
                setattr(level if hasattr(level, name) else self.player, name, value)
            with mock.patch.object(level.ui, 'draw', wraps = level.ui.draw) as draw:
                self.frames()
            return draw.call_args.args[-1]
        self.assertIsNone(progress(1))
        self.assertEqual(progress(2, hits_taken = 5), ('HITS 5 OF 5', 'white'))
        self.assertEqual(progress(2, hits_taken = 6), ('CHALLENGE MISSED', '#777777'))
        self.assertEqual(progress(3, dodged_attacks = 2), ('DODGED 2 OF 3', 'white'))
        self.assertEqual(progress(3, dodged_attacks = 4), ('DODGED 3 OF 3', '#9dff7a'))
        self.assertEqual(progress(4), ('NO SPELLS', 'white'))
        self.assertEqual(progress(5, best_combo = 2), ('QUICK KILLS 0 OF 3', 'white')) # those are over
        self.assertEqual(progress(5, best_combo = 3), ('QUICK KILLS 3 OF 3', '#9dff7a'))
        self.assertEqual(progress(6, play_time = 61.5), ('TIME 3:59', 'white'))
        self.assertEqual(progress(7, finishers = 4), ('FINISHERS 4 OF 10', 'white'))
        self.assertEqual(progress(8, returned_flames = 5), ('RETURNED 3 OF 3', '#9dff7a'))
        self.assertEqual(progress(6, play_time = 300.5), ('CHALLENGE MISSED', '#777777'))

    def test_it_is_shown_while_paused(self):
        self.start(4)
        self.game.handle_key(pygame.K_p)
        with mock.patch.object(self.level.ui, 'banner') as banner:
            self.frames()
        self.assertIn('Challenge: Cast no spells', banner.call_args.args)

class Summary(GameTest):
    def test_it_tells_how_the_round_went_and_fits(self):
        self.player.take_damage(1)
        self.assertEqual(self.level.summary(), ['1 hit taken - 0 attacks dodged - 0 monsters in a row'])
        enemies = self.level.enemy_sprites.sprites()
        for enemy in enemies[:2]:
            self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
        self.player.health = 0
        self.assertEqual(self.level.summary(), [f'{len(enemies) - 2} monsters left in round 1', '1 hit taken - 0 attacks dodged - 2 monsters in a row'])
        self.assertTrue(set(self.level.summary()) <= set(self.level.finish()))

    def test_the_longest_end_screen_fits(self):
        self.game.level = Level(3)
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.level.offers = ['max_health', 'dodge_rate', 'luck']
        with mock.patch.object(controls, 'connected', lambda: True), mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        heading, *lines = banner.call_args.args
        self.assertIn('On a controller: A takes the marked line, X the first, B the third', lines)
        ui = self.level.ui
        height = ui.big_font.get_height() + 16 + sum(ui.small_font.get_height() + 16 for line in lines for part in ui.wrap(line))
        self.assertLess(height, HEIGTH - 40)

class Grades(GameTest):
    def test_hits_time_and_the_challenge_count(self):
        self.game.level = Level(2) # its challenge: at most 5 hits
        for hits, seconds, grade in ((0, 0, 'S'), (2, 240, 'S'), (3, 0, 'A'), (0, 241, 'A'), (3, 241, 'B'), (0, 361, 'B'), (6, 0, 'C'), (50, 900, 'C')):
            self.player.hits_taken, self.level.play_time = hits, seconds
            self.assertEqual(self.level.grade(), grade, (hits, seconds))
        self.game.level = Level(3) # dodge three attacks
        self.assertEqual(self.level.grade(), 'A')
        self.player.dodged_attacks = 3
        self.assertEqual(self.level.grade(), 'S')

    def test_the_first_round_has_no_challenge_to_miss(self):
        self.level.enemy_sprites.empty()
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        self.assertEqual(banner.call_args.args[0], 'VICTORY - GRADE S')

class Preview(GameTest):
    def test_it_matches_the_round_that_follows(self):
        for number in range(1, 13):
            level, text = Level(number), level_module.preview(number)
            self.assertEqual('night' in text, level.night)
            self.assertEqual('rain' in text, level.rain)
            self.assertEqual('fog' in text, level.fog)
            self.assertEqual('giant' in text, bool(level.boss))
            if level.boss:
                self.assertIn(level.boss.name, text)
        self.assertEqual(level_module.preview(2), 'bounty, first barrels and a shrine')
        self.assertEqual(level_module.preview(3), 'giant raccoon')
        self.assertEqual(level_module.preview(12), 'night, giant squid')

    def test_it_is_shown_with_the_upgrades(self):
        self.game.level = Level(2)
        self.level.enemy_sprites.empty()
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames(UPGRADE_DELAY + 1)
        self.assertIn('Choose an upgrade for round 3 (giant raccoon)', banner.call_args.args)

class Swapping(GameTest):
    def win(self, score):
        self.level.score = score
        self.player.hits_taken = 1 # no bonus
        self.level.play_time = 10 ** 6 # nor for time
        self.level.enemy_sprites.empty()
        self.frames(UPGRADE_DELAY + 1)

    def test_it_costs_points_and_works_once(self):
        self.win(SWAP_COST + 5)
        before = list(self.level.offers)
        self.game.handle_key(pygame.K_4)
        self.assertFalse(set(before) & set(self.level.offers))
        self.assertEqual((len(self.level.offers), self.level.score), (UPGRADES_OFFERED, 5))
        self.assertIn('Score 5', self.level.finish())
        self.level.score = 5000
        after = list(self.level.offers)
        self.game.handle_key(pygame.K_4)
        self.assertEqual((self.level.offers, self.level.score), (after, 5000))
        self.game.handle_key(pygame.K_1)
        self.assertEqual((self.level.round_number, self.level.score), (2, 5000))

    def test_it_needs_enough_points(self):
        self.win(SWAP_COST - 1)
        before = list(self.level.offers)
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        self.assertFalse([line for line in banner.call_args.args if 'three others' in line])
        self.game.handle_key(controls.key_for(controls.Y, 'playing', self.level))
        self.assertEqual((self.level.offers, self.level.score), (before, SWAP_COST - 1))

class Difficulty(GameTest):
    def choose(self, name):
        self.game.state = 'title'
        while self.game.difficulty != name:
            self.game.handle_key(pygame.K_d)
        self.game.handle_key(pygame.K_RETURN)

    def test_it_changes_monsters_and_points(self):
        for name, (toughness, reward) in DIFFICULTIES.items():
            self.choose(name)
            squid = next(e for e in self.level.enemy_sprites if e.name == 'squid')
            self.assertEqual(squid.stats['health'], round(100 * toughness), name)
            self.assertEqual(squid.stats['damage'], round(20 * toughness), name)
            self.level.hit_enemy(squid, 999, object(), (0, 0))
            self.assertEqual(self.level.score, round(100 * reward), name)

    def test_it_lasts_through_rounds_restarts_and_deaths(self):
        self.choose('Hard')
        for enemy in list(self.level.enemy_sprites):
            enemy.kill()
        self.frames(UPGRADE_DELAY + 1)
        self.game.handle_key(pygame.K_1)
        self.assertEqual(self.level.difficulty, 'Hard')
        self.game = Game()
        self.assertEqual(self.game.difficulty, 'Hard')
        self.game.handle_key(pygame.K_d) # choosing for a new game leaves the saved one alone
        self.assertEqual(self.game.difficulty, 'Expert')
        self.game.handle_key(pygame.K_c)
        self.assertEqual((self.level.round_number, self.level.difficulty), (2, 'Hard'))
        self.player.health = 0
        self.frames()
        self.game.handle_key(pygame.K_RETURN)
        self.assertEqual((self.level.round_number, self.level.difficulty), (1, 'Hard'))

    def test_unknown_values_are_ignored(self):
        good = {'round': 2, 'score': 5, 'weapon': 'axe', 'upgrades': {}}
        highscore.save_progress(good)
        self.assertEqual(highscore.load_progress()['difficulty'], 'Normal') # an older save
        for value in ('Silly', None, []):
            highscore.save_difficulty(value)
            self.assertEqual(highscore.load_difficulty(), 'Normal')
            highscore.save_progress({**good, 'difficulty': value})
            self.assertIsNone(highscore.load_progress())

class Goals(GameTest):
    def end(self, number = 1, difficulty = 'Normal', won = True, **counts):
        level = self.game.level = Level(number, 0, difficulty)
        counts.setdefault('spells_cast', 1)
        for name, value in counts.items():
            setattr(level if hasattr(level, name) else level.player, name, value)
        if won:
            level.enemy_sprites.empty()
        else:
            level.player.health = 0
        return level.finish()

    def test_each_is_reached_once_by_the_right_round(self):
        self.end(won = False)
        self.assertEqual(goals.reached(), [])
        for options, names in ((dict(hits_taken = 9), {'win'}), (dict(number = 3, hits_taken = 9), {'boss'}), (dict(), {'untouched'}),
                               (dict(number = 2, hits_taken = 1), {'grade'}), (dict(won = False, best_combo = 5), {'combo'}),
                               (dict(won = False, returned_flames = 5), {'flames'}), (dict(number = 5, hits_taken = 9), {'round5'}),
                               (dict(number = 3, difficulty = 'Hard', hits_taken = 9), {'hard'}), (dict(number = 10, hits_taken = 9), {'round10'}),
                               (dict(hits_taken = 9, spells_cast = 0), {'no_spells'}), (dict(won = False, hazard_kills = 1), {'storm'}),
                               (dict(won = False, special_kills = {'icy', 'healing', 'fiery'}), {'special'}),
                               (dict(number = 5, hits_taken = 1, best_combo = 3), {'grade5'}), (dict(number = 15, hits_taken = 9), {'round15'}),
                               (dict(won = False, kills = {'squid': 1000}), {'total'})):
            before = set(goals.reached())
            lines = [line for line in self.end(**options) if line.startswith('Goal reached')]
            self.assertEqual(set(goals.reached()) - before, names)
            self.assertEqual(len(lines), 1)
            self.assertFalse([line for line in self.end(**options) if line.startswith('Goal reached')]) # not again
        others = {'chest', 'thunder', 'squid', 'expert', 'round20'} # in LastGoals
        others |= {'bounty', 'blast', 'dodges', 'shrine', 'series'} # in GoalsOfTheWorld
        self.assertEqual(goals.reached(), [name for name in goals.GOALS if name not in others])

    def test_the_page_opens_from_the_title_and_ignores_broken_lists(self):
        for saved, count in ((None, 0), ('win', 0), ([1, 'silly', 'win'], 1), (list(goals.GOALS), len(goals.GOALS))):
            highscore._write(goals = saved)
            self.game.state = 'title'
            for key in (pygame.K_g, controls.key_for(controls.LB, 'goals', self.level)):
                self.game.handle_key(key)
                self.frames()
                self.assertEqual(len(self.game.goals), count)
            self.assertEqual(self.game.state, 'title')
        for text, _ in goals.GOALS.values():
            self.assertLess(270 + self.level.ui.small_font.size(text)[0], WIDTH)

class FastestWin(GameTest):
    def win(self, seconds, difficulty = 'Normal'):
        self.game.level = Level(1, 0, difficulty)
        self.level.play_time = seconds
        self.level.enemy_sprites.empty()
        return self.level.finish()[0]

    def test_only_a_quicker_win_on_the_same_difficulty_counts(self):
        self.assertEqual(self.win(200.9), 'Time 3:20 - your fastest - bonus 2000')
        self.assertEqual(self.win(200), 'Time 3:20 - bonus 2000')
        self.assertIn('your fastest', self.win(300, 'Hard'))
        self.assertIn('your fastest', self.win(65))
        self.assertEqual(highscore.load_fastest(), {'Normal': 65, 'Hard': 300})
        self.game.state = 'title'
        self.game.handle_key(pygame.K_s)
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames()
        self.assertIn('Fastest win: Normal 1:05 - Hard 5:00', banner.call_args.args)

    def test_dying_sets_no_time(self):
        self.level.play_time = 10
        self.player.health = 0
        self.level.finish()
        self.assertEqual(highscore.load_fastest(), {})

    def test_broken_times_are_ignored(self):
        for times in (None, 'x', [1], {'Normal': 'x'}, {'Normal': -1}, {'Normal': None}, {'Silly': 5}):
            highscore._write(fastest = times)
            self.assertEqual(highscore.load_fastest(), {}, times)

class Runs(GameTest):
    def test_only_the_best_are_kept_in_order(self):
        self.assertEqual(highscore.load_runs(), [])
        self.assertIsNone(highscore.record_run(0, 1, 'Normal'))
        places = [highscore.record_run(score, 1, 'Hard') for score in (300, 500, 100, 500, 200, 50, 400)]
        self.assertEqual(places, [1, 1, 3, 2, 4, None, 3])
        self.assertEqual([run[0] for run in highscore.load_runs()], [500, 500, 400, 300, 200])

    def test_dying_records_a_run_once(self):
        self.level.score = 700
        self.player.health = 0
        self.frames(5)
        self.assertEqual(highscore.load_runs(), [[700, 1, 'Normal']])
        self.assertIn('Number 1 of your best runs', self.level.result)

    def test_page_opens_and_broken_lists_are_ignored(self):
        for runs in (None, 'x', [1], [[1, 2]], [['a', 1, 'Easy']], [[5, 1, 'Silly']], [[5, 1, []]], {'a': 1}):
            highscore._write(runs = runs)
            self.assertEqual(highscore.load_runs(), [], runs)
        self.game.state = 'title'
        for runs in ([], [[5, 1, 'Easy']] * 5):
            highscore._write(runs = runs)
            self.game.handle_key(pygame.K_s)
            self.frames()
            self.assertEqual(self.game.state, 'scores')
            self.game.handle_key(pygame.K_s)
            self.assertEqual(self.game.state, 'title')

class Totals(GameTest):
    def test_kills_add_up_over_games_and_count_once(self):
        for expected in (2, 4):
            for name in ('squid', 'bamboo'):
                enemy = next(e for e in self.level.enemy_sprites if e.name == name)
                self.level.hit_enemy(enemy, 999, object(), (0, 0))
            self.player.health = 0
            self.frames(5)
            totals = highscore.load_totals()
            self.assertEqual((totals['squid'], sum(totals.values())), (expected // 2, expected))
            self.game.handle_key(pygame.K_RETURN)

    def test_leaving_a_round_early_counts_its_kills_once(self):
        def defeat():
            self.level.hit_enemy(next(iter(self.level.enemy_sprites)), 999, object(), (0, 0))
        defeat()
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_t) # asks first
        self.game.handle_key(pygame.K_t)
        self.assertEqual(sum(highscore.load_totals().values()), 1)
        self.game.handle_key(pygame.K_RETURN)
        defeat()
        with mock.patch('pygame.quit'), self.assertRaises(SystemExit):
            self.game.handle_event(pygame.event.Event(pygame.QUIT))
        self.assertEqual(sum(highscore.load_totals().values()), 2)
        self.player.health = 0
        self.frames(3)
        self.assertEqual(sum(highscore.load_totals().values()), 2)

    def test_broken_totals_are_ignored(self):
        for totals in (None, [], {'squid': 'many', 'bamboo': -4}):
            highscore._write(totals = totals)
            self.assertEqual(sum(highscore.load_totals().values()), 0)

class Saving(GameTest):
    def test_a_crash_while_saving_keeps_the_old_file(self):
        highscore.submit(500)
        with mock.patch('json.dump', side_effect = KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            highscore.submit(900)
        self.assertEqual(highscore.load(), 500)
        highscore.submit(900)
        self.assertEqual(highscore.load(), 900)
        self.assertEqual(os.listdir(os.path.dirname(highscore.PATH)), ['savegame.json'])

    def test_a_refused_write_does_not_stop_the_game(self):
        with mock.patch('os.replace', side_effect = PermissionError):
            highscore.submit(500)
        self.assertEqual(highscore.load(), 0)

class SaveFileUse(GameTest):
    def test_no_screen_reads_the_file_every_frame(self):
        self.game.state = 'title'
        for keys in ((), (pygame.K_s,), (pygame.K_s, pygame.K_h), (pygame.K_h, pygame.K_RETURN), (pygame.K_p,)):
            for key in keys:
                self.game.handle_key(key)
            self.frames()
            with mock.patch('highscore._read', side_effect = AssertionError(self.game.state)):
                self.frames(3)

class DeathCause(GameTest):
    def die(self, name, distance, **stats):
        self.open_ground()
        self.player.health = 1
        self.player.hurt_time = None
        enemy = self.monster(name, distance, speed = 0, **stats)
        for _ in range(FPS * 4):
            self.frames()
            if self.level.lost():
                return self.level.summary()[0]
        self.fail('the player survived')

    def test_the_end_screen_names_the_killer(self):
        self.assertTrue(self.die('squid', 50).startswith('Defeated by a squid - '))
        for name, distance in (('spirit', 150), ('raccoon', 250)): # by a flame, and by a charge
            self.game.level = Level()
            self.assertTrue(self.die(name, distance).startswith(f'Defeated by a {name} - '))

    def test_special_ones_have_their_own_name(self):
        level = Level(3)
        self.assertEqual(level.boss.title(), 'a giant raccoon')
        golden = next(enemy for enemy in level.enemy_sprites if enemy.golden)
        self.assertEqual(golden.title(), f'a golden {golden.name}')

class NewChallenges(GameTest):
    def challenge(self, word):
        number = 2 + next(i for i, (text, *_) in enumerate(CHALLENGES) if word in text)
        self.game.level = Level(number)
        self.open_ground()
        self.assertFalse(self.level.challenge.met())
        return self.level.challenge

    def test_surprising_monsters(self):
        challenge = self.challenge('Surprise')
        for enemy in [enemy for enemy in self.level.enemy_sprites if not enemy.boss][:4]:
            self.assertFalse(challenge.met())
            self.level.hit_enemy(enemy, 1, object(), (0, 0))
            self.level.hit_enemy(enemy, 1, object(), (0, 0)) # it knows by now
        self.assertTrue(challenge.met())

    def test_three_weapons(self):
        challenge = self.challenge('different weapons')
        for enemy, weapon in zip(self.level.enemy_sprites.sprites(), ('sword', 'axe', 'sword', 'sai')):
            self.assertFalse(challenge.met())
            self.player.weapon_name = weapon
            self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
        self.assertTrue(challenge.met())

    def test_dash_strikes(self):
        challenge = self.challenge('after a dodge')
        for number in range(5):
            self.player.start_attack()
            self.player.attack_time += number
            self.player.dash_strike = True
            self.player.landed()
        self.assertTrue(challenge.met())

class Untouched(GameTest):
    def test_a_round_without_a_hit_is_worth_more(self):
        def score(hits):
            self.game.level = Level()
            self.player.hits_taken = hits
            for enemy in self.level.enemy_sprites.sprites():
                enemy.kill()
            lines = self.level.finish()
            self.assertEqual(f'Not hit once - bonus {UNTOUCHED_BONUS}' in lines, hits == 0)
            return self.level.score
        self.assertEqual(score(0) - score(1), UNTOUCHED_BONUS)

class Stats(GameTest):
    def test_rounds_and_time_add_up(self):
        self.level.play_time = 100.7
        for enemy in self.level.enemy_sprites.sprites():
            enemy.kill()
        self.level.finish()
        self.level.finish()
        self.assertEqual(highscore.load_stats(), {'rounds': 1, 'seconds': 100, 'bosses': 0, 'furthest': 1})
        self.game.level = Level()
        self.level.play_time = 50
        self.player.health = 0
        self.level.finish()
        self.assertEqual(highscore.load_stats(), {'rounds': 1, 'seconds': 150, 'bosses': 0, 'furthest': 1})
        self.game.state = 'title'
        self.game.handle_key(pygame.K_s)
        with mock.patch.object(self.level.ui, 'banner') as banner:
            self.frames()
        self.assertIn('Rounds won: 1 - time played: 0 h 2 min', banner.call_args.args)

    def test_a_damaged_file_counts_from_zero(self):
        for stats in (None, [], {'rounds': 'x', 'seconds': -1}):
            highscore._write(stats = stats)
            self.assertEqual(highscore.load_stats(), {'rounds': 0, 'seconds': 0, 'bosses': 0, 'furthest': 0})

class Nemesis(GameTest):
    def test_the_records_name_the_most_dangerous_monster(self):
        for cause in ('a squid', 'a raccoon', 'a raccoon', None):
            self.game.level = Level()
            self.player.hurt_by = cause
            self.player.health = 0
            self.level.finish()
        self.assertEqual(highscore.load_deaths(), {'a squid': 1, 'a raccoon': 2})
        self.game.state = 'title'
        self.game.handle_key(pygame.K_s)
        with mock.patch.object(self.level.ui, 'banner') as banner:
            self.frames()
        self.assertIn('Most often defeated by a raccoon (2 of 3)', banner.call_args.args)

    def test_a_damaged_file_is_ignored(self):
        for deaths in (None, [], {'a squid': 'x'}):
            highscore._write(deaths = deaths)
            self.assertEqual(highscore.load_deaths(), {})

class OfferTexts(GameTest):
    def test_each_offer_has_a_line_that_says_what_changes(self):
        self.player.strength += 2 * UPGRADES['strength'][1]
        self.level.enemy_sprites.empty()
        self.level.offers = ['max_health', 'strength', 'luck']
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames(UPGRADE_DELAY + 2)
        lines = banner.call_args.args
        for line in ('1: Health +30 (100 to 130)', '2: Damage +20% (140% to 160%) - chosen 2 of 5 times', '3: Double luck (100% to 200%)'):
            self.assertIn(line, lines)

class Leech(GameTest):
    def test_kills_give_health_once_it_was_chosen(self):
        def health_after_a_kill():
            self.player.health = 50
            self.level.hit_enemy(self.level.enemy_sprites.sprites()[0], 10 ** 6, object(), (0, 0))
            return self.player.health
        self.assertEqual(health_after_a_kill(), 50)
        self.player.leech += UPGRADES['leech'][1]
        self.assertEqual(health_after_a_kill(), 52)
        self.player.health = 0
        self.player.drain()
        self.assertEqual(self.player.health, 0) # too late

    def test_a_save_without_it_and_one_with_it_can_be_used(self):
        gear = self.player.gear()
        for leech in (0, 4):
            gear['upgrades']['leech'] = leech
            highscore.save_progress({'round': 2, 'score': 0, 'difficulty': 'Normal', **gear})
            self.assertEqual(highscore.load_progress()['upgrades']['leech'], leech)
        gear['upgrades']['strength'] = 0
        highscore.save_progress({'round': 2, 'score': 0, 'difficulty': 'Normal', **gear})
        self.assertIsNone(highscore.load_progress())

class UpgradeLimit(GameTest):
    def test_an_upgrade_taken_often_enough_is_not_offered(self):
        self.player.speed += UPGRADE_LIMIT * UPGRADES['speed'][1]
        self.player.luck += (UPGRADE_LIMIT - 1) * UPGRADES['luck'][1]
        self.assertEqual(set(UPGRADES) - set(self.level.open_upgrades()), {'speed'})
        for name, (_, step, _) in UPGRADES.items():
            setattr(self.player, name, getattr(self.player, name) + UPGRADE_LIMIT * step)
        self.assertEqual(self.level.open_upgrades(), list(UPGRADES)) # there is always something to choose

class Restart(GameTest):
    def test_a_later_round_starts_again_as_it_began(self):
        self.player.strength = 1.4
        self.level.score = 700
        self.level.enemy_sprites.empty()
        self.level.finish()
        self.game.level = self.level.next_round('max_health')
        score, strength = self.level.score, self.player.strength
        self.level.hit_enemy(self.level.enemy_sprites.sprites()[0], 10 ** 6, object(), (0, 0))
        self.player.health = 5
        old = self.level
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_r)
        self.assertIs(self.level, old) # asks first
        self.game.handle_key(pygame.K_r)
        self.assertIsNot(self.level, old)
        self.assertEqual((self.level.round_number, self.level.score, self.player.strength, self.player.health, self.game.state),
                         (2, score, strength, self.player.max_health, 'playing'))
        self.assertEqual(len(self.level.enemy_sprites), len(old.enemy_sprites) + 1)
        before = gameclock.now()
        self.frames(3)
        self.assertGreater(gameclock.now(), before) # time runs again

    def test_the_first_round_keeps_its_difficulty(self):
        self.game.level = Level(difficulty = 'Hard')
        self.game.handle_key(pygame.K_p)
        self.game.handle_key(pygame.K_r) # nothing to lose yet, so no question
        self.assertEqual((self.level.round_number, self.level.difficulty, self.game.state), (1, 'Hard', 'playing'))

class DamagedSave(GameTest):
    def test_it_is_put_aside_and_not_overwritten(self):
        for text in ('{"best_score": 900, "runs', '[1, 2]'):
            with open(highscore.PATH, 'w') as file:
                file.write(text)
            self.assertEqual(highscore.load(), 0)
            highscore.submit(5)
            self.assertEqual(highscore.load(), 5)
            with open(highscore.PATH + '.damaged') as file:
                self.assertEqual(file.read(), text)

class MoreGoals(GameTest):
    def test_special_monsters_and_hazards_count(self):
        self.game.level = Level(6)
        self.open_ground()
        special = {enemy.variant: enemy for enemy in self.level.enemy_sprites if enemy.variant}
        self.assertEqual(set(special), {'icy', 'healing', 'fiery'})
        for enemy in special.values():
            self.assertFalse(GOALS['special'][1](self.level))
            self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
        self.assertTrue(GOALS['special'][1](self.level))
        self.assertFalse(GOALS['storm'][1](self.level))
        self.level.hazards.clear()
        victim = self.monster('spirit', 5000, speed = 0)
        self.level.hazards.append(Hazard(victim.pos, 50, 1, 0, 10 ** 6, 'a test', 'thunder'))
        self.frames(2)
        self.assertTrue(GOALS['storm'][1](self.level))

    def test_the_page_fits(self):
        width = max(self.level.ui.small_font.size(text)[0] for text, _ in GOALS.values())
        self.assertLess(270 + width, WIDTH)
        self.assertLess(130 + len(GOALS) * 21, HEIGTH - 60)

class Growth(GameTest):
    def test_late_rounds_get_harder_faster(self):
        self.assertEqual(growth(1), (1, 1))
        steps = [[after - before for before, after in zip(growth(number), growth(number + 1))] for number in range(1, 15)]
        for health, damage in steps[:LATE_ROUND - 1]:
            self.assertAlmostEqual(health, ROUND_GROWTH)
            self.assertAlmostEqual(damage, ROUND_DAMAGE_GROWTH)
        for health, damage in steps[LATE_ROUND - 1:]:
            self.assertAlmostEqual(health, ROUND_GROWTH + LATE_GROWTH)
            self.assertAlmostEqual(damage, ROUND_DAMAGE_GROWTH + LATE_DAMAGE_GROWTH)
        squid = next(enemy for enemy in Level(10).enemy_sprites if enemy.name == 'squid' and not enemy.golden)
        self.assertEqual(squid.stats['damage'], round(MONSTERS['squid']['damage'] * growth(10)[1]))

class BossSeesYou(GameTest):
    def test_it_is_told_once(self):
        self.game.level = Level(3)
        self.open_ground()
        self.level.announce_frames = 0
        with mock.patch.object(self.level.ui, 'announce') as announce:
            self.frames(5)
            self.assertFalse(announce.called)
            self.level.boss.alert = True
            self.level.boss.hunting = True # it stays so
            self.frames(5)
            self.assertEqual(announce.call_args.args[1], ['The giant raccoon has seen you'])
            self.level.boss_frames = 1
            self.frames(3)
            announce.reset_mock()
            self.frames(3)
            self.assertFalse(announce.called)

class FreeSwap(GameTest):
    def test_after_a_boss_it_costs_nothing(self):
        self.game.level = Level(3)
        self.level.play_time, self.player.hits_taken = 10 ** 6, 1
        self.level.enemy_sprites.empty()
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames(UPGRADE_DELAY + 1)
        self.assertIn('Press 4 to see three others for free', banner.call_args.args)
        self.level.score = 0
        before = list(self.level.offers)
        self.game.handle_key(pygame.K_4)
        self.assertEqual(self.level.score, 0)
        self.assertFalse(set(before) & set(self.level.offers))

class Leftovers(GameTest):
    def test_what_was_not_needed_is_worth_points(self):
        level = self.game.level = Level(1, 0, 'Easy')
        self.player.hits_taken, level.play_time = 1, 10 ** 6
        for place in range(3):
            HealingLeaf((100 * place, 0), [level.visible_sprites, level.pickup_sprites])
        level.enemy_sprites.empty()
        self.assertIn('3 leaves and stars not needed - bonus 150', level.finish())
        self.assertEqual(level.score, 150)
        level.finish()
        self.assertEqual(level.score, 150)

class Expert(GameTest):
    def test_it_comes_after_hard_and_counts_for_the_goal(self):
        self.assertEqual(list(DIFFICULTIES), ['Easy', 'Normal', 'Hard', 'Expert'])
        for name, counts in (('Normal', False), ('Hard', True), ('Expert', True)):
            level = Level(3, 0, name)
            level.enemy_sprites.empty()
            self.assertEqual(bool(GOALS['hard'][1](level)), counts)

class Amounts(GameTest):
    def test_every_upgrade_changes_what_is_shown(self):
        for name, (_, step, _) in UPGRADES.items():
            self.assertNotEqual(self.player.amount(name), self.player.amount(name, step), name)
        self.assertEqual((self.player.amount('dodge_rate'), self.player.amount('thrift', 0.25), self.player.amount('leech', 2)), ('0.70 s', '16', '2'))

class LongerCombos(GameTest):
    def test_the_upgrade_gives_more_time(self):
        self.level.combo, self.level.last_kill = 2, gameclock.now() - COMBO_TIME - 100
        self.assertEqual((self.level.current_combo(), self.level.combo_left()), (0, 0))
        self.player.combo_time = UPGRADES['combo_time'][1]
        self.assertEqual(self.level.current_combo(), 2)
        self.assertAlmostEqual(self.level.combo_left(), 1 - (COMBO_TIME + 100) / (COMBO_TIME + 1500))
        self.assertEqual((self.player.amount('combo_time'), self.player.amount('combo_time', 1500)), ('6.5 s', '8 s'))

class FurthestRound(GameTest):
    def test_bosses_and_the_furthest_round_are_counted(self):
        for number, kill in ((3, True), (6, False), (2, False)):
            self.game.level = Level(number)
            if kill:
                self.level.hit_enemy(self.level.boss, 10 ** 6, object(), (0, 0))
            self.player.health = 0
            self.level.finish()
        stats = highscore.load_stats()
        self.assertEqual((stats['bosses'], stats['furthest']), (1, 6))
        self.game.state = 'title'
        self.game.handle_key(pygame.K_s)
        with mock.patch.object(self.level.ui, 'banner') as banner:
            self.frames()
        self.assertIn('Furthest round: 6 - bosses defeated: 1', banner.call_args.args)

class TwoMoreChallenges(NewChallenges):
    test_surprising_monsters = test_three_weapons = test_dash_strikes = None

    def test_the_chest(self):
        challenge = self.challenge('chest')
        self.assertEqual(challenge.progress(), ('FIND THE CHEST', 'white'))
        self.put(self.player, *self.level.chest.rect.center)
        self.frames(2)
        self.assertTrue(challenge.met())

    def test_one_thunder(self):
        challenge = self.challenge('one thunder')
        for count in (2, 3):
            for place in range(count):
                self.put(self.level.enemy_sprites.sprites()[place], self.player.pos.x + 80, self.player.pos.y + 20 * place)
            self.player.thunder = True
            self.level.thunder_hits()
            self.assertEqual(challenge.met(), count == 3)
            self.open_ground()

class DeathTips(GameTest):
    def test_there_is_a_fitting_one_for_everything_that_can_defeat_you(self):
        causes = {'lightning'}
        for number in (1, 3, 6, 7, 9, 12):
            causes |= {enemy.title() for enemy in Level(number).enemy_sprites}
        self.assertGreater(len(causes), 12)
        self.player.health = 0
        for cause in causes:
            self.player.hurt_by = cause
            tip = self.level.summary()[1]
            self.assertTrue(tip.startswith('Tip: '))
            self.assertEqual(self.level.ui.wrap(tip), [tip])
        self.player.hurt_by = 'a giant squid'
        self.assertIn('Keep moving', self.level.summary()[1])

class LastGoals(GameTest):
    def test_the_five_newest(self):
        def met(name, number = 1, difficulty = 'Normal', change = lambda level: None):
            level = Level(number, 0, difficulty)
            before = bool(GOALS[name][1](level))
            change(level)
            return before, bool(GOALS[name][1](level))
        win = lambda level: level.enemy_sprites.empty()
        self.assertEqual(met('chest', change = lambda level: level.chest.open()), (False, True))
        self.assertEqual(met('thunder', change = lambda level: setattr(level, 'best_thunder', 5)), (False, True))
        self.assertEqual(met('squid', 12, change = lambda level: level.boss.kill()), (False, True))
        self.assertEqual(met('squid', 3, change = lambda level: level.boss.kill()), (False, False))
        self.assertEqual(met('expert', 5, 'Expert', win), (False, True))
        self.assertEqual(met('expert', 5, 'Hard', win), (False, False))
        self.assertEqual(met('round20', 20, change = win), (False, True))

class WonAndClosed(GameTest):
    def win(self):
        self.player.weapon_name = 'axe'
        self.level.play_time, self.player.hits_taken = 300, 4 # grade B
        self.level.enemy_sprites.empty()
        self.frames(2)
        return list(self.level.offers), self.level.score

    def go_on(self):
        self.game = Game()
        self.game.handle_key(pygame.K_c)

    def test_the_choice_of_an_upgrade_comes_back(self):
        offers, score = self.win()
        stats, totals = highscore.load_stats(), highscore.load_totals()
        self.go_on()
        self.assertTrue(self.level.won())
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames(UPGRADE_DELAY + 2)
        self.assertEqual(banner.call_args.args[:3], ('VICTORY - GRADE B', 'You won round 1', f'Score {score}'))
        self.assertEqual((self.level.offers, self.level.score, self.player.weapon_name), (offers, score, 'axe'))
        self.assertEqual((highscore.load_stats(), highscore.load_totals()), (stats, totals)) # counted once
        self.game.handle_key(pygame.K_2)
        self.assertEqual((self.level.round_number, self.level.score), (2, score))
        self.assertEqual(self.player.taken(offers[1]), 1)
        self.go_on()
        self.assertFalse(self.level.finished()) # the second round itself now

    def test_others_can_be_bought_only_once(self):
        self.level.score = 5000
        self.win()
        self.frames(UPGRADE_DELAY)
        self.game.handle_key(pygame.K_4)
        offers, score = list(self.level.offers), self.level.score
        self.go_on()
        self.frames(UPGRADE_DELAY + 1)
        self.game.handle_key(pygame.K_4)
        self.assertEqual((self.level.offers, self.level.score), (offers, score))

    def test_a_damaged_choice_starts_the_round(self):
        self.win()
        good = highscore.load_progress()
        for change in ({'offers': 'x'}, {'offers': [1, 2, 3]}, {'offers': []}, {'grade': 'SA'}, {'grade': None}, {'swapped': 'no'}):
            highscore.save_progress({**good, **change})
            self.go_on()
            self.assertEqual((self.level.round_number, self.level.finished()), (2, False), change)
        highscore.save_progress({**good, 'round': 10 ** 400})
        self.assertIsNone(highscore.load_progress())

class GoalsAtOnce(GameTest):
    def test_one_that_needs_no_win_is_told_and_saved_during_the_round(self):
        self.open_ground()
        self.level.announce_frames = 0
        self.level.chest.open()
        with mock.patch.object(self.level.ui, 'announce') as announce:
            self.frames(FPS + 2)
            self.assertEqual(announce.call_args.args[1], ['Goal reached: Find a hidden chest'])
            self.assertEqual(goals.reached(), ['chest'])
            self.frames(ANNOUNCE_FRAMES)
            announce.reset_mock()
            self.frames(FPS + 2)
            self.assertFalse(announce.called) # once
        self.player.health = 0
        self.assertIn('Goal reached: Find a hidden chest', self.level.finish()) # and in the summary

    def test_leaving_the_round_keeps_them(self):
        self.level.best_combo = 5
        self.level.kills = {'squid': 1000}
        self.game.handle_key(pygame.K_p)
        for _ in range(2): # it asks first
            self.game.handle_key(pygame.K_t)
        self.assertEqual(goals.reached(), ['combo', 'total'])

    def test_two_at_once_are_both_told(self):
        self.level.chest.open()
        self.level.special_kills = {'icy', 'healing', 'fiery'}
        self.frames(FPS + 1)
        text = ' '.join(self.level.goal_lines)
        for name in ('chest', 'special'):
            self.assertIn(f'Goal reached: {GOALS[name][0]}', text)
        for line in self.level.goal_lines:
            self.assertLess(self.level.ui.small_font.size(line)[0], WIDTH)

class BestOnEachDifficulty(GameTest):
    def end(self, score, difficulty):
        self.game.level = Level(1, score, difficulty)
        self.player.health = 0
        return self.level.finish()[-1]

    def test_each_has_its_own(self):
        self.assertEqual(self.end(900, 'Hard'), 'New best score!')
        self.assertEqual(self.end(500, 'Easy'), 'New best score on easy!')
        self.assertEqual(self.end(400, 'Easy'), 'Best on easy 500')
        self.assertEqual((highscore.load(), highscore.load_bests()), (900, {'Easy': 500, 'Hard': 900}))
        highscore._write(runs = []) # they are remembered without the list
        for difficulty, best in (('Easy', 500), ('Normal', 0), ('Hard', 900)):
            self.assertEqual(Level(1, 0, difficulty).best_before, best)

    def test_an_older_save_is_understood(self):
        for runs, wanted in (([[800, 3, 'Expert'], [300, 2, 'Easy'], [200, 1, 'Easy']], {'Easy': 300, 'Expert': 800}), (None, {'Normal': 800})):
            highscore._write(best_score = 800, runs = runs)
            self.assertEqual(highscore.load_bests(), wanted)
        for broken in ({'Easy': 'x', 'Silly': 4, 'Hard': -1}, {}):
            highscore._write(bests = broken)
            self.assertEqual(highscore.load_bests(), {})

    def test_the_fullest_page_fits(self):
        ui = self.level.ui
        with mock.patch.object(ui, 'banner') as banner:
            ui.scores([[999999, 20, 'Expert']] * RUNS_KEPT, {name: 9999 for name in MONSTERS}, {name: 599 for name in DIFFICULTIES},
                      {'rounds': 999, 'seconds': 99999, 'bosses': 99, 'furthest': 99}, {'a giant raccoon': 99}, {name: 999999 for name in DIFFICULTIES})
        lines = banner.call_args.args[1:]
        self.assertIn('Best score: Easy 999999 - Normal 999999 - Hard 999999 - Expert 999999', lines)
        height = ui.big_font.get_height() + 16 + sum(ui.small_font.get_height() + 16 for line in lines for part in ui.wrap(line))
        self.assertLess(height, HEIGTH - 20)

class Bounty(GameTest):
    def test_it_comes_every_fourth_round_and_marks_an_ordinary_monster(self):
        self.assertEqual([number for number in range(1, 12) if Level(number).bounty], [2, 6, 10])
        marked = Level(6).bounty
        self.assertFalse(marked.boss or marked.golden or marked.variant)
        self.assertTrue(any(line.startswith('Bounty: 2000 points') for line in Level(2, 0, 'Expert').news()))

    def defeat(self, enemy):
        before = self.level.score
        self.level.hit_enemy(enemy, 10 ** 6, object(), (0, 0))
        return self.level.score - before

    def test_only_the_first_kill_wins_it(self):
        level = self.game.level = Level(2, 0, 'Hard')
        marked = level.bounty
        points = marked.stats['score']
        self.assertEqual(self.defeat(marked), round(points * 1.5) + round(BOUNTY_SCORE * 1.5))
        self.assertTrue(level.bounty_won)
        level = self.game.level = Level(2)
        marked = level.bounty
        self.defeat(next(enemy for enemy in level.enemy_sprites if enemy is not marked))
        self.assertIsNone(level.bounty)
        self.assertIsNone(Level.resume({'round': 3, 'score': 0, 'difficulty': 'Normal', **level.player.gear(), 'offers': list(UPGRADES)[:3], 'swapped': False, 'grade': 'S'}).bounty)
        self.assertEqual(self.defeat(marked), round(marked.stats['score'] * 1.5)) # only for the second in a row
        self.assertFalse(level.bounty_won)

    def test_a_target_or_an_arrow_shows_where_it_is(self):
        self.game.level = Level(2)
        self.open_ground()
        for place, mark, arrow in ((200, True, False), (3000, False, True)):
            self.put(self.level.bounty, self.player.pos.x + place, self.player.pos.y)
            with mock.patch.object(self.level.ui, 'bounty_mark') as target, mock.patch.object(self.level.ui, 'arrow') as arrows:
                self.level.draw()
            self.assertEqual(target.called, mark)
            self.assertEqual(any(BOUNTY_COLOUR in call.args for call in arrows.call_args_list), arrow)
        for line in self.level.news():
            self.assertEqual(self.level.ui.wrap(line), [line])

class ChallengeSeries(GameTest):
    def play(self, met):
        """Win the round and go on to the next. Returns what the challenge gave."""
        self.level.challenge.check = lambda level: met
        self.player.hits_taken, self.level.play_time = 1, 10 ** 6 # no other bonus
        before = self.level.score
        self.level.enemy_sprites.empty()
        self.frames(UPGRADE_DELAY + 1)
        gained = self.level.score - before
        self.game.handle_key(pygame.K_1)
        return gained

    def test_each_in_a_row_is_worth_more(self):
        self.game.level = Level(2)
        most = CHALLENGE_BONUS + (SERIES_LIMIT - 1) * SERIES_BONUS
        self.assertEqual([self.play(met) for met in (True, True, True, True, True, False, True)], [1500, 2000, 2500, most, most, 0, 1500])
        self.assertIn('1 challenge met in a row - the next is worth 2000 points', self.level.news())
        for line in self.level.news():
            self.assertEqual(self.level.ui.wrap(line), [line])

    def test_it_is_saved_and_restarting_a_round_keeps_it(self):
        self.game.level = Level(2)
        self.play(True)
        self.assertEqual((self.level.series, self.level.again().series, highscore.load_progress()['series']), (1, 1, 1))
        self.level.challenge.check = lambda level: True
        self.level.enemy_sprites.empty()
        self.frames(2)
        self.game = Game()
        self.game.handle_key(pygame.K_c) # back to the choice of an upgrade
        self.frames(UPGRADE_DELAY + 1)
        self.game.handle_key(pygame.K_1)
        self.assertEqual((self.level.round_number, self.level.series), (4, 2))
        for broken in ('x', -1, None):
            highscore.save_progress({**highscore.load_progress(), 'series': broken})
            self.assertEqual(Level.resume(highscore.load_progress()).series, 0)

class WherePointsComeFrom(GameTest):
    def test_the_end_screen_tells_it_and_it_adds_up(self):
        level = self.game.level = Level(2, 0, 'Hard')
        self.open_ground()
        self.level.hit_enemy(level.bounty, 10 ** 6, object(), (0, 0))
        self.level.hit_enemy(level.enemy_sprites.sprites()[0], 10 ** 6, object(), (0, 0))
        self.put(self.player, *level.chest.rect.center)
        level.visit_chest()
        self.assertTrue(all(level.earned.values()), level.earned)
        self.assertEqual(sum(level.earned.values()), level.score)
        self.player.health = 0
        parts = ' - '.join(f'{what} {points}' for what, points in level.earned.items())
        self.assertIn(f'Points for {parts}', level.finish())

    def test_nothing_is_said_about_nothing(self):
        self.player.health = 0
        self.assertFalse([line for line in self.level.finish() if line.startswith('Points')])

    def test_even_the_longest_list_stays_on_the_screen(self):
        for count in (3, 13, 15, 16, 20):
            self.game.screen.fill('white')
            self.level.ui.banner('VICTORY', *['XXXX'] * count)
            rows = [y for y in range(HEIGTH) if any(self.game.screen.get_at((x, y))[0] > 150 for x in range(WIDTH // 2 - 30, WIDTH // 2 + 30))]
            self.assertTrue(4 <= rows[0] and rows[-1] < HEIGTH - 4, (count, rows[0], rows[-1]))

class FourMoreChallenges(GameTest):
    def challenge(self, word):
        number = 2 + next(i for i, (text, *_) in enumerate(CHALLENGES) if word in text)
        self.game.level = Level(number)
        self.open_ground()
        self.level.hazards.clear()
        return self.level.challenge

    def test_knocking_monsters_into_scenery(self):
        challenge = self.challenge('into scenery')
        for enemy in self.level.enemy_sprites.sprites()[:5]:
            self.assertFalse(challenge.met())
            enemy.slammed = True
            self.level.slam_enemies()
        self.assertTrue(challenge.met())

    def test_keeping_health_up(self):
        challenge = self.challenge('30%')
        self.assertEqual(challenge.progress(), ('LOWEST HEALTH 100%', 'white'))
        for health, met in ((30, True), (29, False), (100, False)): # healing does not help any more
            self.player.health = health
            self.frames()
            self.assertEqual(challenge.met(), met, health)
        self.assertEqual(challenge.progress()[0], 'CHALLENGE MISSED')

    def test_explosions(self):
        challenge = self.challenge('explosions')
        self.assertTrue(self.level.barrel_sprites) # so it can be met in any round
        for enemy in self.level.enemy_sprites.sprites()[:2]:
            self.assertFalse(challenge.met())
            self.level.hit_enemy(enemy, 10 ** 6, Hazard((0, 0), 1, 1, 1, 1, 'a test', 'thunder'), (0, 0), own = False)
        self.assertTrue(challenge.met())

    def test_staying_out_of_the_pool(self):
        challenge = self.challenge('healing pool')
        self.assertTrue(challenge.met())
        self.level.spring.use(self.player)
        self.assertFalse(challenge.met())

class GoalsOfTheWorld(GameTest):
    def new(self):
        """What the round so far would reach, without the goals of any win."""
        return {name for name, (_, met) in GOALS.items() if met(self.level)} & {'bounty', 'blast', 'dodges', 'shrine', 'series'}

    def test_each_is_reached_by_what_it_says(self):
        self.game.level = Level(2)
        self.level.hit_enemy(self.level.bounty, 10 ** 6, object(), (0, 0))
        self.assertEqual(self.new(), {'bounty'})
        self.game.level = Level(2)
        blast, other = (Hazard((0, 0), 1, 1, 1, 1, 'a test', 'thunder') for _ in range(2))
        victims = [enemy for enemy in self.level.enemy_sprites if enemy is not self.level.bounty]
        for enemy, cause in zip(victims, (blast, blast, other, blast)):
            self.assertEqual(self.new(), set())
            self.level.hit_enemy(enemy, 10 ** 6, cause, (0, 0), own = False)
        self.assertEqual(self.new(), {'blast'})
        self.game.level = Level(2)
        self.player.dodged_attacks = 10
        self.assertEqual(self.new(), {'dodges'})
        self.game.level = Level(2)
        self.level.blessing = SHRINE_DAMAGE
        self.assertEqual(self.new(), set())
        self.level.enemy_sprites.empty()
        self.assertEqual(self.new(), {'shrine'})

    def test_four_challenges_in_a_row(self):
        for before, reached in ((2, False), (3, True)):
            self.game.level = Level(2) # few hits: met
            self.level.series = before
            self.level.enemy_sprites.empty()
            self.level.finish()
            self.assertEqual('series' in goals.reached(), reached)


class LockedSave(GameTest):
    """Another program, such as a virus scanner, holds the save file for a moment."""
    def lock(self, times):
        real, left = open, [times]
        def locked(path, *args):
            if path == highscore.PATH and left[0]:
                left[0] -= 1
                raise PermissionError
            return real(path, *args)
        return mock.patch('builtins.open', locked)

    def test_nothing_saved_before_is_lost(self):
        highscore.submit(900)
        highscore.record_run(900, 4, 'Hard')
        with self.lock(100):
            self.assertEqual(highscore.load(), 0) # and the game goes on
            highscore.save_volume(0.5)
        self.assertEqual((highscore.load(), highscore.load_runs()), (900, [[900, 4, 'Hard']]))

    def test_a_short_lock_is_waited_for(self):
        highscore.record_run(900, 4, 'Hard')
        with self.lock(1):
            self.assertEqual(highscore.record_run(500, 2, 'Easy'), 2)
        self.assertEqual(highscore.load_runs(), [[900, 4, 'Hard'], [500, 2, 'Easy']])

class HugeNumbers(GameTest):
    def test_a_saved_round_with_impossible_numbers_does_not_stop_the_game(self):
        good = {'round': 2, 'score': 5, 'difficulty': 'Normal', **self.player.gear(), 'last_weapon': 'lance'}
        highscore.save_progress(good)
        self.assertEqual(highscore.load_progress(), good)
        for number in (10 ** 400, 1e308, float('inf'), float('nan'), -1):
            for name in ('round', 'score'):
                highscore.save_progress({**good, name: number})
                self.assertIsNone(highscore.load_progress(), (name, number))
            for name in UPGRADES:
                highscore.save_progress({**good, 'upgrades': {**good['upgrades'], name: number}})
                self.assertIsNone(highscore.load_progress(), (name, number))
        self.game.go_to_title()
        self.frames()
        self.assertIsNone(self.game.saved)

class FirstTimes(GameTest):
    def test_what_is_new_is_explained_in_its_first_round_only(self):
        for number in range(1, 12):
            level = Level(number)
            new = [line for line in level.news() if line.startswith('New: ')]
            powers = {enemy.variant for enemy in level.enemy_sprites if enemy.variant and VARIANTS[enemy.name][1] == number}
            self.assertEqual(len(new), 3 if number == 2 else len(powers), number)
            for power in powers:
                self.assertIn(power, new[0])
                self.assertIn(f'first {power}', level_module.preview(number))
            self.assertEqual('bounty' in level_module.preview(number), bool(level.bounty))

    def test_the_texts_fit(self):
        wrap = self.level.ui.wrap
        for number in range(1, 40):
            for line in (*Level(number, 0, 'Expert').news(), f'Choose an upgrade for round {number} ({level_module.preview(number)})'):
                self.assertEqual(wrap(line), [line])

    def test_more_news_stay_longer(self):
        for number in (1, 2):
            level = self.game.level = Level(number)
            lines = len(level.news())
            shown = []
            level.ui.announce = lambda title, lines, strength: shown.append(strength)
            self.frames(ANNOUNCE_FRAMES + 6 * NEWS_FRAMES)
            self.assertEqual(len(shown), ANNOUNCE_FRAMES + NEWS_FRAMES * max(0, lines - 2))
            self.assertEqual(shown[len(shown) - ANNOUNCE_FRAMES // 2 - 1], 1)
        self.assertEqual(lines, 5)

class FallingStars(GameTest):
    def start(self, number = 11):
        self.game.level = Level(number)
        for enemy in self.level.enemy_sprites:
            self.put(enemy, 20000, 20000)
        self.level.next_star = 0
        self.frames()

    def test_they_come_in_rounds_that_have_nothing_else(self):
        numbers = [number for number in range(1, 24) if Level(number).stars_fall]
        self.assertEqual(numbers, [11, 13, 17, 19, 23])
        for number in range(1, 24):
            level = Level(number)
            special = level.night or level.rain or level.fog or level.boss or level.bounty or number == 1
            self.assertEqual(level.stars_fall, not special)
            self.assertEqual('falling stars' in level_module.preview(number), level.stars_fall)
            self.assertEqual(any('Stars are falling' in line for line in level.news()), level.stars_fall)

    def test_one_lands_within_reach_and_fades(self):
        self.start()
        self.level.next_star = gameclock.now() + 10 ** 6
        self.assertEqual((len(self.level.number_sprites), len(self.level.pickup_sprites)), (1, 0))
        self.frames(FPS * STARFALL_TIME // 1000 + 2)
        star = self.level.pickup_sprites.sprites()[0]
        place = pygame.math.Vector2(star.rect.center)
        self.assertTrue(STARFALL_DISTANCE[0] <= self.player.pos.distance_to(place) <= STARFALL_DISTANCE[1])
        self.assertFalse(self.level.obstacle_sprites.touching(star.hitbox))
        self.assertTrue(self.level.in_sight(star.rect))
        self.assertFalse([sprite for sprite in self.level.obstacle_sprites if sprite.rect.collidepoint(place)])
        shared = star.picture()
        self.frames(FPS * STARFALL_STAYS // 1000 - 60)
        self.assertLess(star.image.get_alpha(), 100)
        self.assertEqual(shared.get_alpha(), 255)
        self.frames(65)
        self.assertFalse(star.alive())

    def test_it_can_be_picked_up_and_other_stars_stay(self):
        self.start()
        self.frames(FPS * STARFALL_TIME // 1000 + 2)
        star = self.level.pickup_sprites.sprites()[0]
        self.player.energy = 0
        self.put(self.player, *star.rect.center)
        self.frames(2)
        self.assertFalse(star.alive())
        leaf = HealingLeaf((0, 0), [self.level.visible_sprites, self.level.pickup_sprites])
        self.level.stars_fall = False
        self.frames(FPS * STARFALL_STAYS // 1000 + 60)
        self.assertTrue(leaf.alive())

    def test_none_fall_in_other_rounds(self):
        self.start(2)
        self.assertFalse(self.level.number_sprites)

class TimesChosen(GameTest):
    def test_only_upgrades_chosen_before_tell_how_often(self):
        for name, (_, step, start) in UPGRADES.items():
            for taken in range(UPGRADE_LIMIT + 1):
                setattr(self.player, name, start + taken * step)
                line = self.level.describe_offer(name)
                self.assertEqual(line.endswith(f' - chosen {taken} of {UPGRADE_LIMIT} times'), 0 < taken < UPGRADE_LIMIT, line)
                self.assertEqual(len(self.level.ui.wrap('1: ' + line)), 1, line)

class WholeGame(GameTest):
    def win(self, seconds, kills):
        self.level.play_time, self.level.kills = seconds, {'squid': kills}
        self.level.enemy_sprites.empty()
        self.level.fade_frames = 0
        self.frames(UPGRADE_DELAY + 2)

    def die(self):
        self.player.health = 0
        with mock.patch.object(self.level.ui, 'banner', wraps = self.level.ui.banner) as banner:
            self.frames(2)
        return [line for line in banner.call_args.args if line.startswith('The whole game')]

    def test_the_rounds_are_added_up(self):
        self.win(100, 35)
        self.game.handle_key(pygame.K_1)
        self.assertEqual(self.level.earlier, {'seconds': 100, 'kills': 35})
        self.win(61, 30)
        self.game.saved = highscore.load_progress()
        self.game.level = Level.resume(self.game.saved) # the game was closed before the choice
        self.frames(UPGRADE_DELAY + 2)
        self.game.handle_key(pygame.K_1)
        self.assertEqual((self.level.round_number, self.level.earlier), (3, {'seconds': 161, 'kills': 65}))
        self.assertEqual(self.level.again().earlier, self.level.earlier)
        self.level.play_time, self.level.kills = 20, {'raccoon': 2}
        self.assertEqual(self.die(), ['The whole game: 2 rounds won - 67 monsters defeated - 3:01 played'])

    def test_not_after_a_first_round_or_an_older_save(self):
        self.assertEqual(self.die(), [])
        progress = {'round': 4, 'score': 5, 'weapon': 'sword', 'upgrades': {}}
        for so_far in (None, 3, {}, {'seconds': 5}, {'seconds': -1, 'kills': 2}, {'seconds': 1.5, 'kills': 2}, {'seconds': 1, 'kills': 10 ** 12}):
            highscore.save_progress({**progress, 'so_far': so_far})
            self.game.level = Level.resume(highscore.load_progress())
            self.assertIsNone(self.level.earlier)
            self.assertIsNone(self.level.whole_game())
        self.level.fade_frames = 0
        self.assertEqual(self.die(), [])

if __name__ == '__main__':
    unittest.main()
