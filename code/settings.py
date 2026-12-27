# game setup
WIDTH    = 1280	
HEIGTH   = 720
FPS      = 60
TILESIZE = 64

# weapons
ATTACK_TIME = 300 # ms, plus the weapon's cooldown
WEAPONS = {
    'sword'  : {'cooldown': 100, 'damage': 15},
    'lance'  : {'cooldown': 400, 'damage': 30},
    'axe'    : {'cooldown': 300, 'damage': 20},
    'rapier' : {'cooldown': 50,  'damage': 8},
    'sai'    : {'cooldown': 80,  'damage': 10},
}
