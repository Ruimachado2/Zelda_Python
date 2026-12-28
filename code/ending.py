"""How a round ends: bonuses, grade, upgrades and what is saved."""
import goals
import highscore
from settings import *
from support import clock_time
from random import sample

class Ending:
    """A part of Level, which has all the attributes used here."""
    def can_upgrade(self):
        # number keys also choose weapons, so ignore them for a moment after the win
        return self.won() and self.won_frames >= UPGRADE_DELAY

    def swap_cost(self):
        return 0 if self.boss else SWAP_COST # a gift after a boss

    def can_swap(self):
        return self.can_upgrade() and not self.swapped and self.score >= self.swap_cost()

    def swap_offers(self):
        """Three other upgrades, for points."""
        self.swapped = True
        self.score -= self.swap_cost()
        self.result = [f'Score {self.score}' if line.startswith('Score ') else line for line in self.result]
        self.offers = sample([name for name in self.open_upgrades() if name not in self.offers], UPGRADES_OFFERED)
        self.keep_win()

    def open_upgrades(self):
        """Those that can still be chosen; all of them once too few are left."""
        left = [name for name in UPGRADES if self.player.taken(name) < UPGRADE_LIMIT]
        return left if len(left) >= 2 * UPGRADES_OFFERED else list(UPGRADES)

    def describe_offer(self, name):
        text, step, _ = UPGRADES[name]
        taken = self.player.taken(name)
        already = f' - chosen {taken} of {UPGRADE_LIMIT} times' if 0 < taken < UPGRADE_LIMIT else ''
        return f'{text} ({self.player.amount(name)} to {self.player.amount(name, step)}){already}'

    def next_round(self, upgrade):
        progress = {'round': self.round_number + 1, 'score': self.score, 'difficulty': self.difficulty, 'series': self.series, 'so_far': self.whole_game(), **self.player.gear()}
        progress['upgrades'][upgrade] += UPGRADES[upgrade][1]
        highscore.save_progress(progress)
        return type(self).resume(progress)

    @classmethod
    def resume(cls, progress):
        """Start the round described by the save file."""
        if progress.get('offers'):
            return cls.back_to_win(progress)
        level = cls(progress['round'], progress['score'], progress['difficulty'])
        level.player.equip(progress)
        level.series = progress.get('series', 0) # none in older saves
        level.earlier = progress.get('so_far') # nor this
        level.announce_frames = level.news_frames() # one line more after a met challenge
        level.beginning = progress
        return level

    def keep_win(self):
        """Save a won round, so that closing the game before choosing an upgrade loses nothing."""
        highscore.save_progress({'round': self.round_number + 1, 'score': self.score, 'difficulty': self.difficulty, 'series': self.series, 'so_far': self.whole_game(), **self.player.gear(),
                                 'offers': self.offers, 'swapped': self.swapped, 'grade': self.grade()})

    @classmethod
    def back_to_win(cls, progress):
        """The end of a won round, where an upgrade is still to be chosen."""
        level = cls(progress['round'] - 1, progress['score'], progress['difficulty'])
        level.player.equip(progress)
        level.series = progress.get('series', 0) # with that round
        level.earlier = progress.get('so_far') # also with it
        for enemy in level.enemy_sprites.sprites():
            enemy.kill()
        level.bounty = None # settled before
        level.offers, level.swapped, level.kept_grade = progress['offers'], progress['swapped'], progress['grade']
        level.result = [f'You won round {level.round_number}', f'Score {level.score}'] # settled before
        return level

    def again(self):
        """The same round from its start."""
        return type(self).resume(self.beginning) if self.beginning else type(self)(difficulty = self.difficulty)

    def finish(self):
        """Settle the score once, and return the lines for the end screen."""
        if self.result is None:
            self.result = []
            highscore.add_totals(self.kills)
            highscore.add_stats(self.won(), self.play_time, self.round_number, self.boss and not self.boss.alive())
            if self.won():
                bonus = round(max(0, TIME_BONUS - int(self.play_time) * TIME_BONUS_LOSS) * self.reward)
                self.score += bonus
                record = ' - your fastest' if highscore.submit_time(int(self.play_time), self.difficulty) else ''
                self.result.append(f'Time {clock_time(self.play_time)}{record} - bonus {bonus}')
                left = len(self.pickup_sprites)
                if left:
                    bonus = round(LEFTOVER_BONUS * self.reward) * left
                    self.score += bonus
                    self.result.append(f'{left} {"leaf or star" if left == 1 else "leaves and stars"} not needed - bonus {bonus}')
                if self.player.hits_taken == 0:
                    bonus = round(UNTOUCHED_BONUS * self.reward)
                    self.score += bonus
                    self.result.append(f'Not hit once - bonus {bonus}')
                if self.challenge:
                    met = self.challenge.met()
                    bonus = self.challenge_bonus() if met else 0
                    self.series = self.series + 1 if met else 0
                    self.score += bonus
                    self.result.append(f'{self.challenge.text} - bonus {bonus}' if met else f'Challenge missed: {self.challenge.text}')
            else:
                if self.round_number > 1: # a new game that ends in round 1 leaves an older saved round alone
                    highscore.save_progress(None)
                if self.player.hurt_by:
                    highscore.add_death(self.player.hurt_by)
                place = highscore.record_run(self.score, self.round_number, self.difficulty)
                if place:
                    self.result.append(f'Number {place} of your best runs')
            self.result += self.summary()
            if self.lost() and self.round_number > 1 and self.earlier:
                self.result.append(self.whole_game_line())
            parts = [f'{what} {points}' for what, points in self.earned.items() if points]
            if parts:
                self.result.append(f"Points for {' - '.join(parts)}")
            self.result.append(f'Score {self.score}')
            new = self.goals_reached + goals.check(self)
            if new:
                self.result.append(f'Goal reached: {", ".join(new)}')
            on = f'on {self.difficulty.lower()}'
            self.result.append('New best score!' if highscore.submit(self.score, self.difficulty)
                               else f'New best score {on}!' if self.score > self.best_before else f'Best {on} {self.best_before}')
        return self.result

    def whole_game(self):
        """Time played and monsters defeated since round 1, or None if the save did not tell."""
        return self.earlier and {'seconds': self.earlier['seconds'] + int(self.play_time), 'kills': self.earlier['kills'] + sum(self.kills.values())}

    def whole_game_line(self):
        total, won = self.whole_game(), self.round_number - 1
        return f"The whole game: {won} {'round' if won == 1 else 'rounds'} won - {total['kills']} monsters defeated - {clock_time(total['seconds'])} played"

    def challenge_bonus(self):
        """What this round's challenge is worth; more after others were met."""
        return round((CHALLENGE_BONUS + SERIES_BONUS * min(self.series, SERIES_LIMIT - 1)) * self.reward)

    def grade(self):
        """How well the round was won, as a letter."""
        if self.kept_grade:
            return self.kept_grade
        steps = self.player.hits_taken // GRADE_HITS + sum(self.play_time > limit for limit in GRADE_TIMES)
        if self.challenge and not self.challenge.met():
            steps += 1
        return GRADES[min(steps, len(GRADES) - 1)]

    def so_far(self):
        """For the pause screen: how the round is going."""
        hits = self.player.hits_taken
        return f"Time {clock_time(self.play_time)} - {hits} {'hit' if hits == 1 else 'hits'} taken - grade {self.grade()} so far"

    def summary(self):
        """How the round went, as lines of text."""
        def count(number, one, many):
            return f'{number} {one if number == 1 else many}'
        player = self.player
        lines = [' - '.join((count(player.hits_taken, 'hit taken', 'hits taken'),
                             count(player.dodged_attacks, 'attack dodged', 'attacks dodged'),
                             count(self.best_combo, 'monster in a row', 'monsters in a row')))]
        if self.lost():
            by = f'Defeated by {player.hurt_by} - ' if player.hurt_by else ''
            lines.insert(0, f'{by}{count(len(self.enemy_sprites), "monster", "monsters")} left in round {self.round_number}')
            if player.hurt_by:
                lines.insert(1, 'Tip: ' + next(tip for words, tip in DEATH_TIPS.items() if words in player.hurt_by))
        return lines

    def leave(self):
        """Count the monsters defeated in a round that is left before its end."""
        if self.result is None and self.kills:
            highscore.add_totals(self.kills)
            highscore.add_stats(False, self.play_time, self.round_number, self.boss and not self.boss.alive())
            self.kills = {}
        if self.result is None:
            goals.check(self)
