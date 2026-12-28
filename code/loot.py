"""What defeated monsters leave behind."""
from random import random
from pickup import EnergyStar, HealingLeaf, PowerStar, ShieldStar

# chance in the monster's numbers -> what it leaves; the first that succeeds is the only one
DROPS = (('drop', HealingLeaf), ('star_drop', EnergyStar), ('power_drop', PowerStar), ('shield_drop', ShieldStar))

def leave(enemy, luck, groups):
    x, y = enemy.hitbox.center
    if enemy.golden:
        HealingLeaf((x - 24, y), groups)
        EnergyStar((x + 24, y), groups)
        return
    for chance, kind in DROPS:
        if random() < enemy.stats.get(chance, 0) * luck:
            kind((x, y), groups)
            return
