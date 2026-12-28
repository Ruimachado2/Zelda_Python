import pygame
import controls
import gameclock
import options
import sound
from settings import *
from support import import_folder
from entity import Entity
from weapon import Weapon
from particles import Effect, Ghost
from magic import Fireball, Wave, DIRECTIONS

# keys of the moves that are remembered when pressed a moment too early
MOVE_KEYS = {'attack': (pygame.K_SPACE,), 'dodge': (pygame.K_LSHIFT, pygame.K_RSHIFT),
             'fire': (pygame.K_e,), 'thunder': (pygame.K_f,), 'frost': (pygame.K_v,), 'heal': (pygame.K_r,)}
SPELLS = {'fire', 'thunder', 'frost', 'heal'}

class Player(Entity):
    def __init__(self, pos, groups, obstacle_sprites):
        super().__init__(groups, obstacle_sprites)
        self.import_animations()
        self.facing = 'down'
        self.status = 'down_idle'
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect(topleft = pos)
        self.set_hitbox(20, 26) # narrower than a tile, to fit through one-tile gaps
        self.cast_shadow()

        self.speed = PLAYER_SPEED
        self.dodge_rate = 1
        self.luck = 1
        self.thrift = 1
        self.mending = 1
        self.leech = 0
        self.spell_reach = 1
        self.thorns = 0
        self.pierce = 0
        self.dodge_hit = 0
        self.combo_time = 0 # ms
        self.attackers = [] # that have just hurt the player from nearby
        self.dodge_time = -DODGE_COOLDOWN # ready straight away
        self.ghost_wait = 0 # frames since the last shape left behind
        self.dodge_rewarded = True # has this dodge already avoided an attack?

        self.max_health = PLAYER_HEALTH
        self.max_energy = PLAYER_ENERGY
        self.strength = 1 # multiplies all damage dealt
        self.power_end = 0 # when the extra damage of a red star runs out
        self.health = self.max_health
        self.shield = False # stops the next hit
        self.hurt_time = None
        self.chilled_until = 0
        self.energy = self.max_energy
        self.refused_time = -REFUSED_TIME # when a spell last cost too much
        self.moves_held = set()
        self.spell_held = False
        self.ignore_held() # such as the button that chose an upgrade
        self.pressed = None # the last move asked for and not yet made
        self.pressed_time = 0
        self.fire_reach = 1 # less in the rain
        self.thunder = False # cast this frame, and not yet handled by the level
        self.frost = False # the same
        self.tried = set() # moves used so far, so hints for them can stop
        self.spell_sprites = pygame.sprite.Group()
        # counted for the round's challenge
        self.hits_taken = 0
        self.hurt_by = None # what hit last, as text
        self.hurt_from = None # where that came from
        self.last_hurt = -HURT_SIDE_TIME
        self.dodged_attacks = 0
        self.riposte_end = 0 # until when the next swing is a finishing blow
        self.spells_cast = 0
        self.returned_flames = 0
        self.finishers = 0
        self.sneak_attacks = 0
        self.dash_strikes = 0

        self.weapon_name = 'sword'
        self.wanted_weapon = None # chosen during a swing, taken up after it
        self.last_weapon = None # the one before this
        self.weapon = None
        self.attacking = False
        self.switch_held = controls.Held()[pygame.K_q] # RB also starts a round again
        self.attack_time = 0
        self.streak = 0 # swings in a row that hit something
        self.streak_time = -FINISHER_TIME # when the last of them did
        self.finisher = False # is this swing a finishing blow?
        self.dash_strike = False # did it follow a dodge?
        self.attack_sound = sound.load('./audio/sword.wav')
        self.heal_sound = sound.load('./audio/heal.wav')
        self.fire_sound = sound.load('./audio/Fire.wav')

    def gear(self):
        """What the player keeps from one round to the next."""
        weapon = self.wanted_weapon or self.weapon_name # also one chosen during the last swing
        last = self.last_weapon if weapon == self.weapon_name else self.weapon_name
        return {'weapon': weapon, 'last_weapon': last, 'upgrades': {name: getattr(self, name) for name in UPGRADES}}

    def taken(self, upgrade):
        """How often this upgrade was chosen."""
        _, step, start = UPGRADES[upgrade]
        return round((getattr(self, upgrade) - start) / step)

    def amount(self, name, extra = 0):
        """What one of the upgraded numbers means in play, as text."""
        value = getattr(self, name) + extra
        if name == 'dodge_rate':
            return f'{DODGE_COOLDOWN / value / 1000:.2f} s'
        if name == 'thrift':
            return f'{round(FIREBALL_COST / value)}' # for a fireball
        if name == 'combo_time':
            return f'{(COMBO_TIME + value) / 1000:g} s'
        if name in ('max_health', 'max_energy', 'leech', 'thorns', 'pierce', 'dodge_hit'):
            return f'{round(value)}'
        return f'{value / UPGRADES[name][2]:.0%}'

    def upgrades(self):
        """The upgrades taken so far, as text."""
        taken = []
        for name, (text, _, _) in UPGRADES.items():
            count = self.taken(name)
            if count:
                taken.append(text if count == 1 else f'{text} (x{count})')
        return ', '.join(taken)

    def equip(self, gear):
        self.weapon_name = gear['weapon']
        self.last_weapon = gear.get('last_weapon') # older saves have none
        for name in UPGRADES:
            setattr(self, name, gear['upgrades'][name])
        self.health = self.max_health
        self.energy = self.max_energy

    def import_animations(self):
        names = [d + s for d in ('up', 'down', 'left', 'right') for s in ('', '_idle', '_attack')]
        self.animations = {name: import_folder('./graphics/player/' + name) for name in names}

    def update_status(self):
        if self.direction.x > 0: self.facing = 'right'
        elif self.direction.x < 0: self.facing = 'left'
        elif self.direction.y > 0: self.facing = 'down'
        elif self.direction.y < 0: self.facing = 'up'

        if self.attacking:
            self.status = self.facing + '_attack'
        elif self.direction.magnitude() != 0:
            self.status = self.facing
        else:
            self.status = self.facing + '_idle'

    def animate(self):
        self.animate_frames(self.animations[self.status])

    def dodging(self):
        return gameclock.now() - self.dodge_time < DODGE_TIME

    def ready(self):
        """The moves on the screen's list, and whether each would work now."""
        return {'Dodge': self.can_dodge(),
                'Fire': self.energy >= self.cost(FIREBALL_COST),
                'Thunder': self.energy >= self.cost(THUNDER_COST),
                'Frost': self.energy >= self.cost(FROST_COST),
                'Heal': self.energy >= self.cost(HEAL_COST) and self.health < self.max_health}

    def recharged(self):
        """How far each of these moves is on its way to working again, from 0 to 1."""
        shares = {name: min(1, self.energy / self.cost(energy)) for name, energy in
                  (('Fire', FIREBALL_COST), ('Thunder', THUNDER_COST), ('Frost', FROST_COST), ('Heal', HEAL_COST))}
        if self.health >= self.max_health:
            shares['Heal'] = 0 # nothing to heal
        return {'Dodge': min(1, (gameclock.now() - self.dodge_time) * self.dodge_rate / DODGE_COOLDOWN), **shares}

    def can_dodge(self):
        return gameclock.now() - self.dodge_time >= DODGE_COOLDOWN / self.dodge_rate

    def dodge(self):
        if not self.can_dodge():
            return
        self.end_attack() # a dodge may interrupt a swing
        self.dodge_time = gameclock.now()
        self.tried.add('dodge')
        self.dodge_rewarded = False
        if self.direction.magnitude() == 0:
            self.direction.update(DIRECTIONS[self.facing])
        Effect('smoke', self.rect.center, self.groups()[0])

    def read_direction(self, keys):
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.direction.y = -1
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.direction.y = 1
        else:
            self.direction.y = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.direction.x = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.direction.x = 1
        else:
            self.direction.x = 0

    @staticmethod
    def held_moves(keys):
        return {move for move, names in MOVE_KEYS.items() if any(keys[key] for key in names)}

    def ignore_held(self):
        """A button still down from a menu is no move, until it is let go and pressed again."""
        self.leftover = self.held_moves(controls.Held())

    def remember_presses(self, keys):
        held = self.held_moves(keys)
        self.leftover &= held
        held -= self.leftover
        for move in MOVE_KEYS:
            if move in held and move not in self.moves_held:
                self.pressed = move
                self.pressed_time = gameclock.now()
        self.moves_held = held

    def wants(self, move):
        """Was this move asked for a moment ago, and not made since?"""
        return self.pressed == move and gameclock.now() - self.pressed_time < PRESS_MEMORY

    def input(self):
        keys = controls.Held()
        self.remember_presses(keys)
        # switch once per key press, not every frame the key is down; a tap during a swing or dodge counts after it
        if keys[pygame.K_q] and not self.switch_held:
            self.next_weapon()
        self.switch_held = keys[pygame.K_q]
        if self.dodging():
            return # carry on in the same direction

        if self.wants('dodge') and self.can_dodge():
            self.pressed = None
            self.read_direction(keys)
            self.dodge()
        if self.dodging():
            return
        if self.attacking:
            self.read_direction(keys)
            self.turn_swing()
            self.direction.update(0, 0)
            return

        self.read_direction(keys)
        if self.direction.magnitude():
            self.tried.add('move')

        if self.wanted_weapon:
            if self.wanted_weapon != self.weapon_name:
                self.last_weapon = self.weapon_name
            self.weapon_name = self.wanted_weapon
            self.wanted_weapon = None

        # one spell per key press
        for move, cast in (('fire', self.cast_fireball), ('thunder', self.cast_thunder), ('frost', self.cast_frost), ('heal', self.cast_heal)):
            if self.wants(move) or move in self.moves_held and not self.spell_held:
                self.pressed = None
                cast()
                break
        self.spell_held = bool(self.moves_held & SPELLS)

        if 'attack' in self.moves_held or self.wants('attack'):
            self.pressed = None
            self.start_attack()

    def next_weapon(self, step = 1):
        names = list(WEAPONS)
        self.wanted_weapon = names[(names.index(self.wanted_weapon or self.weapon_name) + step) % len(names)]

    def cost(self, energy):
        """What a spell that normally costs this much costs now."""
        return round(energy / self.thrift)

    def spend(self, energy):
        energy = self.cost(energy)
        if self.energy < energy:
            self.refused_time = gameclock.now()
            return False
        self.energy -= energy
        self.spells_cast += 1
        return True

    def short_of_energy(self):
        """Was a spell refused a moment ago?"""
        return gameclock.now() - self.refused_time < REFUSED_TIME

    def power_up(self):
        self.power_end = gameclock.now() + POWER_TIME

    def power_left(self):
        """How long extra damage lasts, in ms."""
        return max(0, self.power_end - gameclock.now())

    def damage_factor(self):
        return self.strength * (POWER_DAMAGE if self.power_left() else 1)

    def gain_energy(self, amount):
        self.energy = min(self.energy + amount, self.max_energy)

    def cast_fireball(self):
        if self.spend(FIREBALL_COST):
            self.tried.add('fire')
            self.update_status() # face the way we are heading before casting
            Fireball(self, [self.groups()[0], self.spell_sprites])
            sound.play(self.fire_sound)

    def cast_thunder(self):
        if self.spend(THUNDER_COST):
            self.thunder = True
            self.tried.add('thunder')
            Effect('nova', self.rect.center, self.groups()[0])
            sound.play(self.fire_sound)

    def cast_frost(self):
        if self.spend(FROST_COST):
            self.frost = True
            self.tried.add('frost')
            Effect('nova', self.rect.center, self.groups()[0])
            sound.play(self.fire_sound)

    def cast_heal(self):
        # do not waste energy at full health
        if self.health < self.max_health and self.spend(HEAL_COST):
            self.tried.add('heal')
            self.heal(self.healing(HEAL_AMOUNT))
            Effect('aura', self.rect.center, self.groups()[0])

    def start_attack(self):
        self.update_status() # face the way we are heading before swinging
        self.attacking = True
        self.tried.add('attack')
        self.attack_time = gameclock.now()
        self.direction.update(0, 0)
        if gameclock.now() - self.streak_time >= FINISHER_TIME:
            self.streak = 0
        self.finisher = self.streak == FINISHER_HITS - 1 or gameclock.now() < self.riposte_end
        self.riposte_end = 0
        self.dash_strike = 0 <= gameclock.now() - self.dodge_time - DODGE_TIME < DASH_STRIKE_TIME
        self.bring_out_weapon()
        sound.play(self.attack_sound)

    def bring_out_weapon(self):
        """Show the weapon on the side the player faces, with what it sends out."""
        self.weapon = Weapon(self, self.weapon_name, self.groups()[0])
        if self.finisher and 'pierces' in WEAPONS[self.weapon_name]:
            self.weapon.lengthen(WEAPONS[self.weapon_name]['pierces'])
        if self.finisher or self.dash_strike:
            self.weapon.glow()
        if self.finisher and self.weapon_name == 'sword' and self.health >= self.max_health:
            Wave(self, [self.groups()[0], self.spell_sprites])

    def turn_swing(self):
        """A direction pressed just after the attack button still counts, unless the swing has hit something."""
        if gameclock.now() - self.attack_time > TURN_TIME or self.streak_time == self.attack_time:
            return
        before = self.facing
        self.update_status()
        if self.facing != before:
            self.weapon.kill()
            for spell in self.spell_sprites.sprites():
                if spell.mark == self.attack_time:
                    spell.kill() # its wave turns too
            self.bring_out_weapon()

    def hits_in_a_row(self):
        """How many count towards the next finishing blow now."""
        if gameclock.now() < self.riposte_end:
            return FINISHER_HITS - 1
        return self.streak if gameclock.now() - self.streak_time < FINISHER_TIME else 0

    def landed(self):
        """This swing hit something; it counts once, however many monsters it touches. Returns True that once."""
        first = self.streak_time != self.attack_time
        if first:
            self.streak_time = self.attack_time
            self.finishers += self.finisher
            self.dash_strikes += bool(self.dash_strike)
            self.streak = 0 if self.finisher else self.streak + 1
        return first

    def avoid(self):
        """An attack would have landed but for the dodge; it counts once per dodge."""
        if not self.dodge_rewarded:
            self.dodge_rewarded = True
            self.dodged_attacks += 1
            self.riposte_end = gameclock.now() + RIPOSTE_TIME
            self.gain_energy(PERFECT_DODGE_ENERGY)
            Effect('sparkle', self.rect.center, self.groups()[0])

    def hurt_side(self):
        """The way the last hit came from, for a moment, and how strongly to show it."""
        left = 1 - (gameclock.now() - self.last_hurt) / HURT_SIDE_TIME
        way = self.hurt_from - self.pos if self.hurt_from and left > 0 else None
        return (way, left) if way else None

    def remember_hit(self, cause, source):
        self.hurt_by = cause
        self.hurt_from = pygame.math.Vector2(source)
        self.last_hurt = gameclock.now()

    def take_damage(self, amount):
        if self.dodging():
            self.avoid()
        if self.hurt_time is not None or self.dodging():
            return False
        self.hurt_time = gameclock.now()
        if self.shield:
            self.shield = False
            Effect('nova', self.rect.center, self.groups()[0])
            return False
        self.hits_taken += 1
        self.health = max(self.health - min(amount, round(self.max_health * MOST_DAMAGE)), 0)
        return True

    def healing(self, share):
        """How much health this share of full health gives back."""
        return share * self.max_health * self.mending

    def heal(self, amount):
        if self.health <= 0:
            return # too late, even if it happens in the same frame
        self.health = min(self.health + round(amount), self.max_health)
        self.heal_sound.play()
        Effect('heal/frames', self.rect.center, self.groups()[0])

    def chilled(self):
        return self.chill_left() > 0

    def chill_left(self):
        """How long the player stays slow, in ms."""
        return max(0, self.chilled_until - gameclock.now())

    def drain(self):
        """Health from a kill, without the show of a real healing."""
        if self.health > 0:
            self.health = min(self.health + self.leech, self.max_health)

    def flicker(self):
        if self.hurt_time is None:
            return
        now = gameclock.now()
        self.image = self.image.copy()
        self.image.set_alpha(150 if not options.on('flashing') else 80 if (now // 60) % 2 else 255)
        if now - self.hurt_time >= INVULNERABLE_TIME:
            self.hurt_time = None

    def cooldowns(self):
        duration = ATTACK_TIME + WEAPONS[self.weapon_name]['cooldown']
        if self.attacking and gameclock.now() - self.attack_time >= duration:
            self.end_attack()

    def end_attack(self):
        self.attacking = False
        if self.weapon:
            self.weapon.kill()
            self.weapon = None

    def update(self):
        # update and draw the game
        refill = ENERGY_PER_SECOND / FPS * self.max_energy / PLAYER_ENERGY
        self.gain_energy(refill)
        self.cooldowns()
        self.input()
        self.update_status()
        self.move(DODGE_SPEED if self.dodging() else self.speed * (CHILL_PACE if self.chilled() else 1))
        self.animate()
        if self.chilled():
            self.image = self.image.copy()
            self.image.fill(FROST_TINT, special_flags = pygame.BLEND_RGB_ADD)
        if self.dodging():
            self.image = self.image.copy()
            self.image.set_alpha(140)
            self.ghost_wait = (self.ghost_wait + 1) % 3
            if self.ghost_wait == 0:
                Ghost(self, [self.groups()[0]])
        self.flicker()


