"""Checks that the numbers in docs/GAMEPLAY.md are those of the game."""
import re
from helpers import *
from challenge import CHALLENGES
from goals import GOALS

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

if __name__ == '__main__':
    unittest.main()
