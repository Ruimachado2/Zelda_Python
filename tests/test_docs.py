"""Checks that the numbers in docs/GAMEPLAY.md are those of the game."""
import re
from helpers import *
from challenge import CHALLENGES
from goals import GOALS
from level import Level
from rounds import preview

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

class Documentation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(FOLDER, 'docs', 'GAMEPLAY.md'), encoding = 'utf-8') as file:
            cls.text = file.read()

    def table(self, first_column):
        """The rows under the heading that begins with this word, as {first cell: other cells}."""
        after = self.text.split(f'| {first_column} |', 1)[1].split('\n\n')[0]
        rows = [[cell.strip() for cell in line.strip('|').split('|')] for line in after.split('\n')[2:] if line]
        return {row[0]: row[1:] for row in rows}

    def test_monsters(self):
        table = self.table('Monster')
        self.assertEqual(set(table), {name.capitalize() for name in MONSTERS})
        for name, stats in MONSTERS.items():
            self.assertEqual(table[name.capitalize()], [str(stats['health']), str(stats['damage']), str(stats['speed']), str(stats['cooldown']),
                                                        str(stats['score']), f"{stats['drop']:.0%}", str(stats['windup'])], name)

    def test_weapons(self):
        table = self.table('Weapon')
        self.assertEqual(set(table), {name.capitalize() for name in WEAPONS})
        for name, weapon in WEAPONS.items():
            self.assertEqual(table[name.capitalize()][:2], [str(weapon['damage']), str(weapon['cooldown'])], name)

    def test_spells(self):
        costs = {name: int(cells[0]) for name, cells in self.table('Spell').items()}
        self.assertEqual(costs, {'Fireball': FIREBALL_COST, 'Thunder': THUNDER_COST, 'Frost': FROST_COST, 'Heal': HEAL_COST})

    def test_upgrades(self):
        self.assertEqual(set(self.table('Upgrade')), {text for text, _, _ in UPGRADES.values()})

    def test_challenges(self):
        for text, *_ in CHALLENGES:
            self.assertTrue(f'- {text}\n' in self.text, text)

    def test_how_many_goals(self):
        words = {10: 'Ten', 15: 'Fifteen', 20: 'Twenty', 25: 'Twenty-five'}
        self.assertTrue(f'{words[len(GOALS)]} long-term goals' in self.text, len(GOALS))

    def test_links_between_documents_work(self):
        for name in ('README.md', *(f'docs/{name}' for name in os.listdir(os.path.join(FOLDER, 'docs')) if name.endswith('.md'))):
            path = os.path.join(FOLDER, name)
            with open(path, encoding = 'utf-8') as file:
                for target in re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', file.read()):
                    if not target.startswith('http'):
                        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(path), target)), (name, target))

class DocumentedEffects(GameTest):
    """What docs/GAMEPLAY.md says about effects, compared with what happens."""
    def setUp(self):
        super().setUp()
        Documentation.setUpClass()
        self.upgrades = {name: cells[0] for name, cells in Documentation.table(Documentation, 'Upgrade').items()}

    def test_more_damage_also_helps_thunder_and_fire(self):
        def losses():
            self.game.level = Level()
            self.open_ground()
            squid = self.monster('squid', 60, health = 1000)
            squid.health, squid.alert = 1000, True
            self.player.strength = strength
            self.player.thunder = True
            self.level.thunder_hits()
            by_thunder = 1000 - squid.health
            squid.burns_left = 1
            self.level.burn_enemies()
            return by_thunder, 1000 - by_thunder - squid.health
        strength = 1
        self.assertEqual(losses(), (THUNDER_DAMAGE, BURN_DAMAGE))
        strength = 2
        self.assertEqual(losses(), (2 * THUNDER_DAMAGE, 2 * BURN_DAMAGE))
        self.assertIn('all spells, burning', self.upgrades['Damage +20%'])

    def test_more_healing_also_helps_the_spring(self):
        self.player.health = 1
        self.player.mending = 1.4
        self.level.spring.use(self.player)
        self.assertEqual(self.player.health, 1 + round(1.4 * SPRING_HEALING * PLAYER_HEALTH))
        self.assertIn('the spring', self.upgrades['Healing +40%'])

    def test_a_furious_boss_is_as_quick_as_written(self):
        self.assertTrue(f'charges again after {FURIOUS_CHARGE_COOLDOWN / FURIOUS_PACE / 1000:.1f} seconds' in Documentation.text)
        self.assertTrue(f'five circles, every {INK_GAP / FURIOUS_PACE / 1000:g} seconds' in Documentation.text)

    def test_the_preview_is_described_in_full(self):
        for number in (7, 8, 10):
            self.assertIn(preview(number).split(',')[0], Documentation.text.split('The screen tells if the next round has')[1].split('.')[0])

if __name__ == '__main__':
    unittest.main()
