# Change log: PRs 1–26, 28–38, 40–45, 47–50, 52–56, 58–61, 63–67, 69–72, 74–76, 78–80, 82–83, 85–88, 90–91, 93–94, 96–97, 99–100, 102–103, 105–107, 109–110, 112, 114–115, 117, 119, 121, 123, 125, 127, 129, 131, 133, 135–136, 138, 140, 142, 144, 146, 148, 150, 152, 154, 156–165 and 167–356

This describes each code change made on top of the original project (commit `4d28b63`, "v0"), oldest first.
There are 320 commits in 315 pull requests. Most PRs have one commit.
PRs 27, 39, 46, 51, 57, 62, 68, 73, 77, 81, 84, 89, 92, 95, 98, 101, 104, 108, 111, 113, 116, 118, 120, 122, 124, 126, 128, 130, 132, 134, 137, 139, 141, 143, 145, 147, 149, 151, 153, 155 and 166 only changed this documentation. The merge commits of PRs 1–26 are listed at the end.

- [Part 1: Fixes and tidying (PRs 1–7)](#part-1-fixes-and-tidying-prs-17)
- [Part 2: Animation and attacks (PRs 8–10)](#part-2-animation-and-attacks-prs-810)
- [Part 3: Monsters and combat (PRs 11–14)](#part-3-monsters-and-combat-prs-1114)
- [Part 4: Game feel (PRs 15–18)](#part-4-game-feel-prs-1518)
- [Part 5: Monster behaviour (PRs 19–21)](#part-5-monster-behaviour-prs-1921)
- [Part 6: Game loop and speed (PRs 22–26)](#part-6-game-loop-and-speed-prs-2226)
- [Part 7: Tests and fairness (PRs 28–32)](#part-7-tests-and-fairness-prs-2832)
- [Part 8: Healing and magic (PRs 33–35)](#part-8-healing-and-magic-prs-3335)
- [Part 9: Feedback and polish (PRs 36–38)](#part-9-feedback-and-polish-prs-3638)
- [Part 10: Fair combat and rounds (PRs 40–45)](#part-10-fair-combat-and-rounds-prs-4045)
- [Part 11: Comfort and upgrades (PRs 47–50)](#part-11-comfort-and-upgrades-prs-4750)
- [Part 12: Spirits, line-ups and saves (PRs 52–56)](#part-12-spirits-line-ups-and-saves-prs-5256)
- [Part 13: Weapons, sound and controllers (PRs 58–61)](#part-13-weapons-sound-and-controllers-prs-5861)
- [Part 14: Automatic tests, charges and combos (PRs 63–67)](#part-14-automatic-tests-charges-and-combos-prs-6367)
- [Part 15: Playtest tool, boss and feedback (PRs 69–72)](#part-15-playtest-tool-boss-and-feedback-prs-6972)
- [Part 16: More upgrades and a map (PRs 74–76)](#part-16-more-upgrades-and-a-map-prs-7476)
- [Part 17: Bug hunt (PRs 78–80)](#part-17-bug-hunt-prs-7880)
- [Part 18: Difficulty (PRs 82–83)](#part-18-difficulty-prs-8283)
- [Part 19: Monster behaviour (PRs 85–88)](#part-19-monster-behaviour-prs-8588)
- [Part 20: Help for new players (PRs 90–91)](#part-20-help-for-new-players-prs-9091)
- [Part 21: Thunder (PRs 93–94)](#part-21-thunder-prs-9394)
- [Part 22: Best runs and totals (PRs 96–97)](#part-22-best-runs-and-totals-prs-9697)
- [Part 23: Loading and saving (PRs 99–100)](#part-23-loading-and-saving-prs-99100)
- [Part 24: Feedback (PRs 102–103)](#part-24-feedback-prs-102103)
- [Part 25: Later rounds (PRs 105–107)](#part-25-later-rounds-prs-105107)
- [Part 26: Back to the title screen (PRs 109–110)](#part-26-back-to-the-title-screen-prs-109110)
- [Part 27: Freeze while pausing (PR 112)](#part-27-freeze-while-pausing-pr-112)
- [Part 28: Second review (PRs 114–115)](#part-28-second-review-prs-114115)
- [Part 29: Angry squids (PR 117)](#part-29-angry-squids-pr-117)
- [Part 30: Energy stars (PR 119)](#part-30-energy-stars-pr-119)
- [Part 31: Well-timed dodges (PR 121)](#part-31-well-timed-dodges-pr-121)
- [Part 32: Options (PR 123)](#part-32-options-pr-123)
- [Part 33: Controller prompts (PR 125)](#part-33-controller-prompts-pr-125)
- [Part 34: Upgrades on the pause screen (PR 127)](#part-34-upgrades-on-the-pause-screen-pr-127)
- [Part 35: Night rounds (PR 129)](#part-35-night-rounds-pr-129)
- [Part 36: Spirits take turns (PR 131)](#part-36-spirits-take-turns-pr-131)
- [Part 37: Screenshot (PR 133)](#part-37-screenshot-pr-133)
- [Part 38: Saved rounds and totals (PRs 135–136)](#part-38-saved-rounds-and-totals-prs-135136)
- [Part 39: Finishing blows (PR 138)](#part-39-finishing-blows-pr-138)
- [Part 40: Orange stars (PR 140)](#part-40-orange-stars-pr-140)
- [Part 41: Golden monsters (PR 142)](#part-41-golden-monsters-pr-142)
- [Part 42: Challenges (PR 144)](#part-42-challenges-pr-144)
- [Part 43: Round summary (PR 146)](#part-43-round-summary-pr-146)
- [Part 44: Rain (PR 148)](#part-44-rain-pr-148)
- [Part 45: Music option (PR 150)](#part-45-music-option-pr-150)
- [Part 46: A third boss (PR 152)](#part-46-a-third-boss-pr-152)
- [Part 47: Fair late rounds (PR 154)](#part-47-fair-late-rounds-pr-154)
- [Part 48: Early presses (PR 156)](#part-48-early-presses-pr-156)
- [Part 49: Diagonal fireballs (PR 157)](#part-49-diagonal-fireballs-pr-157)
- [Part 50: Returned flames (PR 158)](#part-50-returned-flames-pr-158)
- [Part 51: Combo timer (PR 159)](#part-51-combo-timer-pr-159)
- [Part 52: Challenge progress (PR 160)](#part-52-challenge-progress-pr-160)
- [Part 53: Cheaper spells (PR 161)](#part-53-cheaper-spells-pr-161)
- [Part 54: More challenges (PR 162)](#part-54-more-challenges-pr-162)
- [Part 55: Fastest win (PR 163)](#part-55-fastest-win-pr-163)
- [Part 56: Stunned monsters (PR 164)](#part-56-stunned-monsters-pr-164)
- [Part 57: Drifting leaves and stars (PR 165)](#part-57-drifting-leaves-and-stars-pr-165)
- [Part 58: Sneak attacks (PR 167)](#part-58-sneak-attacks-pr-167)
- [Part 59: Warning marks (PR 168)](#part-59-warning-marks-pr-168)
- [Part 60: Points on screen (PR 169)](#part-60-points-on-screen-pr-169)
- [Part 61: Asking before leaving (PR 170)](#part-61-asking-before-leaving-pr-170)
- [Part 62: What comes next (PR 171)](#part-62-what-comes-next-pr-171)
- [Part 63: Dash strikes (PR 172)](#part-63-dash-strikes-pr-172)
- [Part 64: Burning monsters (PR 173)](#part-64-burning-monsters-pr-173)
- [Part 65: Thunder interrupts (PR 174)](#part-65-thunder-interrupts-pr-174)
- [Part 66: A trait for each weapon (PR 175)](#part-66-a-trait-for-each-weapon-pr-175)
- [Part 67: Energy for quick kills (PR 176)](#part-67-energy-for-quick-kills-pr-176)
- [Part 68: Purple stars (PR 177)](#part-68-purple-stars-pr-177)
- [Part 69: Leaves in the grass (PR 178)](#part-69-leaves-in-the-grass-pr-178)
- [Part 70: Better healing (PR 179)](#part-70-better-healing-pr-179)
- [Part 71: Other upgrades (PR 180)](#part-71-other-upgrades-pr-180)
- [Part 72: Fog (PR 181)](#part-72-fog-pr-181)
- [Part 73: Grades (PR 182)](#part-73-grades-pr-182)
- [Part 74: Goals (PR 183)](#part-74-goals-pr-183)
- [Part 75: Window icon and pointer (PR 184)](#part-75-window-icon-and-pointer-pr-184)
- [Part 76: Second help page (PR 185)](#part-76-second-help-page-pr-185)
- [Part 77: Furious bosses (PR 186)](#part-77-furious-bosses-pr-186)
- [Part 78: Tests by subject (PR 187)](#part-78-tests-by-subject-pr-187)
- [Part 79: Rounds and loot apart (PR 188)](#part-79-rounds-and-loot-apart-pr-188)
- [Part 80: The last monsters (PR 189)](#part-80-the-last-monsters-pr-189)
- [Part 81: What defeated you (PR 190)](#part-81-what-defeated-you-pr-190)
- [Part 82: Wandering monsters (PR 191)](#part-82-wandering-monsters-pr-191)
- [Part 83: Giving up (PR 192)](#part-83-giving-up-pr-192)
- [Part 84: Into the scenery (PR 193)](#part-84-into-the-scenery-pr-193)
- [Part 85: Trampling (PR 194)](#part-85-trampling-pr-194)
- [Part 86: Numbers on the bars (PR 195)](#part-86-numbers-on-the-bars-pr-195)
- [Part 87: Trailing bars (PR 196)](#part-87-trailing-bars-pr-196)
- [Part 88: Frost (PR 197)](#part-88-frost-pr-197)
- [Part 89: A spring (PR 198)](#part-89-a-spring-pr-198)
- [Part 90: Grass fires (PR 199)](#part-90-grass-fires-pr-199)
- [Part 91: Lightning (PR 200)](#part-91-lightning-pr-200)
- [Part 92: Icy spirits (PR 201)](#part-92-icy-spirits-pr-201)
- [Part 93: Healing bamboo (PR 202)](#part-93-healing-bamboo-pr-202)
- [Part 94: Fiery squids (PR 203)](#part-94-fiery-squids-pr-203)
- [Part 95: Three more challenges (PR 204)](#part-95-three-more-challenges-pr-204)
- [Part 96: Untouched (PR 205)](#part-96-untouched-pr-205)
- [Part 97: Where a hit came from (PR 206)](#part-97-where-a-hit-came-from-pr-206)
- [Part 98: Damage numbers (PR 207)](#part-98-damage-numbers-pr-207)
- [Part 99: Fullscreen is remembered (PR 208)](#part-99-fullscreen-is-remembered-pr-208)
- [Part 100: Rounds and time (PR 209)](#part-100-rounds-and-time-pr-209)
- [Part 101: The most dangerous monster (PR 210)](#part-101-the-most-dangerous-monster-pr-210)
- [Part 102: Back to the last weapon (PR 211)](#part-102-back-to-the-last-weapon-pr-211)
- [Part 103: The view on the map (PR 212)](#part-103-the-view-on-the-map-pr-212)
- [Part 104: Shadows (PR 213)](#part-104-shadows-pr-213)
- [Part 105: Fading in (PR 214)](#part-105-fading-in-pr-214)
- [Part 106: The volume on screen (PR 215)](#part-106-the-volume-on-screen-pr-215)
- [Part 107: Golden sparkles (PR 216)](#part-107-golden-sparkles-pr-216)
- [Part 108: Upgrades line by line (PR 217)](#part-108-upgrades-line-by-line-pr-217)
- [Part 109: Health per kill (PR 218)](#part-109-health-per-kill-pr-218)
- [Part 110: Spells reach further (PR 219)](#part-110-spells-reach-further-pr-219)
- [Part 111: A limit for each upgrade (PR 220)](#part-111-a-limit-for-each-upgrade-pr-220)
- [Part 112: Rumble (PR 221)](#part-112-rumble-pr-221)
- [Part 113: Hints for groups (PR 222)](#part-113-hints-for-groups-pr-222)
- [Part 114: A third help page (PR 223)](#part-114-a-third-help-page-pr-223)
- [Part 115: Quitting from the title screen (PR 224)](#part-115-quitting-from-the-title-screen-pr-224)
- [Part 116: Starting a round again (PR 225)](#part-116-starting-a-round-again-pr-225)
- [Part 117: A damaged save file (PR 226)](#part-117-a-damaged-save-file-pr-226)
- [Part 118: Documentation is checked (PR 227)](#part-118-documentation-is-checked-pr-227)
- [Part 119: Late rounds under test (PR 228)](#part-119-late-rounds-under-test-pr-228)
- [Part 120: Sounds from afar (PR 229)](#part-120-sounds-from-afar-pr-229)
- [Part 121: Five more goals (PR 230)](#part-121-five-more-goals-pr-230)
- [Part 122: Title screen lines (PR 231)](#part-122-title-screen-lines-pr-231)
- [Part 123: Evening (PR 232)](#part-123-evening-pr-232)
- [Part 124: How the round is going (PR 233)](#part-124-how-the-round-is-going-pr-233)
- [Part 125: Controllers on Linux (PR 234)](#part-125-controllers-on-linux-pr-234)
- [Part 126: Harder late rounds (PR 235)](#part-126-harder-late-rounds-pr-235)
- [Part 127: README (PR 236)](#part-127-readme-pr-236)
- [Part 128: Nothing left over (PR 237)](#part-128-nothing-left-over-pr-237)
- [Part 129: The camera in its own file (PR 238)](#part-129-the-camera-in-its-own-file-pr-238)
- [Part 130: Playtests add up (PR 239)](#part-130-playtests-add-up-pr-239)
- [Part 131: Spirits back off as long as they wait (PR 240)](#part-131-spirits-back-off-as-long-as-they-wait-pr-240)
- [Part 132: Fire melts frost (PR 241)](#part-132-fire-melts-frost-pr-241)
- [Part 133: Striking back (PR 242)](#part-133-striking-back-pr-242)
- [Part 134: The axe stuns (PR 243)](#part-134-the-axe-stuns-pr-243)
- [Part 135: Sword waves (PR 244)](#part-135-sword-waves-pr-244)
- [Part 136: Furious bosses do more (PR 245)](#part-136-furious-bosses-do-more-pr-245)
- [Part 137: A giant squid (PR 246)](#part-137-a-giant-squid-pr-246)
- [Part 138: The boss announces itself (PR 247)](#part-138-the-boss-announces-itself-pr-247)
- [Part 139: A gift after a boss (PR 248)](#part-139-a-gift-after-a-boss-pr-248)
- [Part 140: Stony raccoons (PR 249)](#part-140-stony-raccoons-pr-249)
- [Part 141: Special monsters on the map (PR 250)](#part-141-special-monsters-on-the-map-pr-250)
- [Part 142: Sleepers at night (PR 251)](#part-142-sleepers-at-night-pr-251)
- [Part 143: More golden monsters (PR 252)](#part-143-more-golden-monsters-pr-252)
- [Part 144: A hidden chest (PR 253)](#part-144-a-hidden-chest-pr-253)
- [Part 145: Nothing is wasted (PR 254)](#part-145-nothing-is-wasted-pr-254)
- [Part 146: Expert (PR 255)](#part-146-expert-pr-255)
- [Part 147: What an upgrade changes (PR 256)](#part-147-what-an-upgrade-changes-pr-256)
- [Part 148: Thorns (PR 257)](#part-148-thorns-pr-257)
- [Part 149: Longer combos (PR 258)](#part-149-longer-combos-pr-258)
- [Part 150: How far you got (PR 259)](#part-150-how-far-you-got-pr-259)
- [Part 151: Two more challenges (PR 260)](#part-151-two-more-challenges-pr-260)
- [Part 152: Beating your best (PR 261)](#part-152-beating-your-best-pr-261)
- [Part 153: A clock (PR 262)](#part-153-a-clock-pr-262)
- [Part 154: A large map (PR 263)](#part-154-a-large-map-pr-263)
- [Part 155: What the arrow points to (PR 264)](#part-155-what-the-arrow-points-to-pr-264)
- [Part 156: The way to the pool (PR 265)](#part-156-the-way-to-the-pool-pr-265)
- [Part 157: Keys next to the moves (PR 266)](#part-157-keys-next-to-the-moves-pr-266)
- [Part 158: The other weapon (PR 267)](#part-158-the-other-weapon-pr-267)
- [Part 159: Counting to the finishing blow (PR 268)](#part-159-counting-to-the-finishing-blow-pr-268)
- [Part 160: How long you are slow (PR 269)](#part-160-how-long-you-are-slow-pr-269)
- [Part 161: Healing in numbers (PR 270)](#part-161-healing-in-numbers-pr-270)
- [Part 162: Strong hits look strong (PR 271)](#part-162-strong-hits-look-strong-pr-271)
- [Part 163: Mouse buttons (PR 272)](#part-163-mouse-buttons-pr-272)
- [Part 164: Pictures (PR 273)](#part-164-pictures-pr-273)
- [Part 165: What you would continue (PR 274)](#part-165-what-you-would-continue-pr-274)
- [Part 166: A tip after dying (PR 275)](#part-166-a-tip-after-dying-pr-275)
- [Part 167: Fire lights the night (PR 276)](#part-167-fire-lights-the-night-pr-276)
- [Part 168: Dodges leave a trail (PR 277)](#part-168-dodges-leave-a-trail-pr-277)
- [Part 169: The volume of the music (PR 278)](#part-169-the-volume-of-the-music-pr-278)
- [Part 170: Twenty goals (PR 279)](#part-170-twenty-goals-pr-279)
- [Part 171: Help about bosses (PR 280)](#part-171-help-about-bosses-pr-280)
- [Part 172: Clearer circles (PR 281)](#part-172-clearer-circles-pr-281)
- [Part 173: Trying a round (PR 282)](#part-173-trying-a-round-pr-282)
- [Part 174: Random play further on (PR 283)](#part-174-random-play-further-on-pr-283)
- [Part 175: Quicker frames (PR 284)](#part-175-quicker-frames-pr-284)
- [Part 176: No single blow decides (PR 285)](#part-176-no-single-blow-decides-pr-285)
- [Part 177: README again (PR 286)](#part-177-readme-again-pr-286)
- [Part 178: Long lists fit (PR 287)](#part-178-long-lists-fit-pr-287)
- [Part 179: Keys or buttons (PR 288)](#part-179-keys-or-buttons-pr-288)
- [Part 180: A cursor in the menus (PR 289)](#part-180-a-cursor-in-the-menus-pr-289)
- [Part 181: Options with a cursor (PR 290)](#part-181-options-with-a-cursor-pr-290)
- [Part 182: Upgrades with arrows or mouse (PR 291)](#part-182-upgrades-with-arrows-or-mouse-pr-291)
- [Part 183: Shapes on the map (PR 292)](#part-183-shapes-on-the-map-pr-292)
- [Part 184: Outlines around monsters (PR 293)](#part-184-outlines-around-monsters-pr-293)
- [Part 185: Keys of your choice (PR 294)](#part-185-keys-of-your-choice-pr-294)
- [Part 186: Sounds at different pitches (PR 295)](#part-186-sounds-at-different-pitches-pr-295)
- [Part 187: Finishing blows are felt (PR 296)](#part-187-finishing-blows-are-felt-pr-296)
- [Part 188: A win is saved at once (PR 297)](#part-188-a-win-is-saved-at-once-pr-297)
- [Part 189: Goals during the round (PR 298)](#part-189-goals-during-the-round-pr-298)
- [Part 190: A best score for each difficulty (PR 299)](#part-190-a-best-score-for-each-difficulty-pr-299)
- [Part 191: A bounty on one monster (PR 300)](#part-191-a-bounty-on-one-monster-pr-300)
- [Part 192: Barrels (PR 301)](#part-192-barrels-pr-301)
- [Part 193: The shrine (PR 302)](#part-193-the-shrine-pr-302)
- [Part 194: Challenges in a row (PR 303)](#part-194-challenges-in-a-row-pr-303)
- [Part 195: Where the points came from (PR 304)](#part-195-where-the-points-came-from-pr-304)
- [Part 196: Sixteen challenges (PR 305)](#part-196-sixteen-challenges-pr-305)
- [Part 197: Twenty-five goals (PR 306)](#part-197-twenty-five-goals-pr-306)
- [Part 198: Changing weapon during a swing (PR 307)](#part-198-changing-weapon-during-a-swing-pr-307)
- [Part 199: Waves along walls (PR 308)](#part-199-waves-along-walls-pr-308)
- [Part 200: A wave counts as its swing (PR 309)](#part-200-a-wave-counts-as-its-swing-pr-309)
- [Part 201: Burning is no surprise (PR 310)](#part-201-burning-is-no-surprise-pr-310)
- [Part 202: Both weapons stay (PR 311)](#part-202-both-weapons-stay-pr-311)
- [Part 203: Turning a swing (PR 312)](#part-203-turning-a-swing-pr-312)
- [Part 204: A finishing blow for each weapon (PR 313)](#part-204-a-finishing-blow-for-each-weapon-pr-313)
- [Part 205: Frost against flames (PR 314)](#part-205-frost-against-flames-pr-314)
- [Part 206: Thunder jumps from slowed monsters (PR 315)](#part-206-thunder-jumps-from-slowed-monsters-pr-315)
- [Part 207: Fire that goes through, and dodges that hurt (PR 316)](#part-207-fire-that-goes-through-and-dodges-that-hurt-pr-316)
- [Part 208: A locked save file is not emptied (PR 317)](#part-208-a-locked-save-file-is-not-emptied-pr-317)
- [Part 209: A damaged saved round no longer stops the start (PR 318)](#part-209-a-damaged-saved-round-no-longer-stops-the-start-pr-318)
- [Part 210: The weapon stays when a round starts again (PR 319)](#part-210-the-weapon-stays-when-a-round-starts-again-pr-319)
- [Part 211: The guide matches the game (PR 320)](#part-211-the-guide-matches-the-game-pr-320)
- [Part 212: Quick pictures no longer replace each other (PR 321)](#part-212-quick-pictures-no-longer-replace-each-other-pr-321)
- [Part 213: The scripted player knows more moves (PR 322)](#part-213-the-scripted-player-knows-more-moves-pr-322)
- [Part 214: The scripted player compares two versions (PR 323)](#part-214-the-scripted-player-compares-two-versions-pr-323)
- [Part 215: Hits from far away (PR 324)](#part-215-hits-from-far-away-pr-324)
- [Part 216: Charges that hit at an angle (PR 325)](#part-216-charges-that-hit-at-an-angle-pr-325)
- [Part 217: Frost and charges (PR 326)](#part-217-frost-and-charges-pr-326)
- [Part 218: Helpers in the last hunt (PR 327)](#part-218-helpers-in-the-last-hunt-pr-327)
- [Part 219: After the death of a giant (PR 328)](#part-219-after-the-death-of-a-giant-pr-328)
- [Part 220: Bosses rest after big attacks (PR 329)](#part-220-bosses-rest-after-big-attacks-pr-329)
- [Part 221: The giant spirit's ring of flames (PR 330)](#part-221-the-giant-spirits-ring-of-flames-pr-330)
- [Part 222: Spirits on the move (PR 331)](#part-222-spirits-on-the-move-pr-331)
- [Part 223: Healing monsters stay behind (PR 332)](#part-223-healing-monsters-stay-behind-pr-332)
- [Part 224: Bamboo monsters fetch help (PR 333)](#part-224-bamboo-monsters-fetch-help-pr-333)
- [Part 225: News on a dark band (PR 334)](#part-225-news-on-a-dark-band-pr-334)
- [Part 226: A fifth help page (PR 335)](#part-226-a-fifth-help-page-pr-335)
- [Part 227: `level.py` in three parts (PR 336)](#part-227-levelpy-in-three-parts-pr-336)
- [Part 228: A takes the marked upgrade (PR 337)](#part-228-a-takes-the-marked-upgrade-pr-337)
- [Part 229: No swing from a menu (PR 338)](#part-229-no-swing-from-a-menu-pr-338)
- [Part 230: Best runs in columns (PR 339)](#part-230-best-runs-in-columns-pr-339)
- [Part 231: Large hints and news (PR 340)](#part-231-large-hints-and-news-pr-340)
- [Part 232: Moves that recharge (PR 341)](#part-232-moves-that-recharge-pr-341)
- [Part 233: Barrels and words on the large map (PR 342)](#part-233-barrels-and-words-on-the-large-map-pr-342)
- [Part 234: Arrows at night and in fog (PR 343)](#part-234-arrows-at-night-and-in-fog-pr-343)
- [Part 235: Stopped charges (PR 344)](#part-235-stopped-charges-pr-344)
- [Part 236: Rustling grass (PR 345)](#part-236-rustling-grass-pr-345)
- [Part 237: What is new in a round (PR 346)](#part-237-what-is-new-in-a-round-pr-346)
- [Part 238: Monsters lose heart (PR 347)](#part-238-monsters-lose-heart-pr-347)
- [Part 239: Falling stars (PR 348)](#part-239-falling-stars-pr-348)
- [Part 240: Times an upgrade was chosen (PR 349)](#part-240-times-an-upgrade-was-chosen-pr-349)
- [Part 241: The whole game in one line (PR 350)](#part-241-the-whole-game-in-one-line-pr-350)
- [Part 242: A slower game (PR 351)](#part-242-a-slower-game-pr-351)
- [Part 243: Outlines leave the monster as it is (PR 352)](#part-243-outlines-leave-the-monster-as-it-is-pr-352)
- [Part 244: Both Shift keys (PR 353)](#part-244-both-shift-keys-pr-353)
- [Part 245: Barrels that do not blink (PR 354)](#part-245-barrels-that-do-not-blink-pr-354)
- [Part 246: Quicker nights with fires (PR 355)](#part-246-quicker-nights-with-fires-pr-355)
- [Part 247: Quicker tests and menus (PR 356)](#part-247-quicker-tests-and-menus-pr-356)

Code described in an earlier entry may have been changed by a later one. The entry says so where it matters.

## Part 1: Fixes and tidying (PRs 1–7)

### PR 1 · `c057b41` · Stop tracking generated and duplicate files

**Why:** compiled Python files were committed, and the squid attack folder held four copies of one image.

| File | Change |
| --- | --- |
| `.gitignore` | New. Ignores `__pycache__/`, `*.pyc` and `.venv/`. |
| `code/__pycache__/*.pyc` | Six files removed from the repository (`debug`, `level`, `player`, `settings`, `support`, `tile`). |
| `graphics/monsters/squid/attack/0 - Copy*.png` | Three byte-identical copies of `0.png` removed. |

### PR 2 · `b4a7dba` · Remove leftover and unused code

| File | Change |
| --- | --- |
| `code/debug.py` | Deleted. Its `debug()` helper was imported but never called. |
| `code/level.py` | Removed the `debug` import, a `print(graphics)` call and the commented-out code that built the old text map. |
| `code/main.py` | Removed the `debug` import. |
| `code/settings.py` | Removed `WORLD_MAP`, a 20×20 text map replaced by the CSV maps. |

### PR 3 · `9090648` · Allow running the game from any folder

**Problem:** asset paths are relative (`./graphics/...`), so the game crashed unless it was started from the project root.

`code/main.py`: `Game.__init__` now calls `os.chdir()` to the folder above `code/` before loading anything. `import pygame, sys` became `import os, sys` and `import pygame`.

### PR 4 · `93256e9` · Load images in a fixed order

**Problem:** `os.walk` does not promise any file order, but the object layer of the map picks images by their position in the list.

`code/support.py`: `import_folder` loops over `sorted(img_files)`. Animation frames depend on the same ordering.

### PR 5 · `ae6adba` · Collide against obstacle hitboxes

**Problem:** every tile defined a smaller `hitbox`, but the player collided with the full image `rect`.

`code/player.py`: the eight uses of `sprite.rect` in `Player.collision` became `sprite.hitbox`. Tile hitboxes are 5 px shorter at the top and bottom, so the player can now overlap scenery slightly.

### PR 6 · `ce47a1e` · Make diagonal movement the same speed in all directions

**Problem:** `Rect` stores whole numbers, so the fractions from a normalised diagonal were lost differently depending on the direction.

`code/player.py`:
- Added `self.pos`, a `Vector2` holding the exact position.
- `move` adds to `pos`, rounds it into the hitbox, and copies the hitbox edge back into `pos` after a collision.
- `collision` was rewritten as one loop that skips non-overlapping obstacles and returns `True` when it moved the hitbox.

**Checked:** all four diagonals covered 354 px on each axis over 100 frames.

### PR 7 · `0d154f1` · Add requirements and run instructions

| File | Change |
| --- | --- |
| `requirements.txt` | New. Pins `pygame-ce==2.5.9`. |
| `README.md` | Added setup and run commands and a controls table. |

## Part 2: Animation and attacks (PRs 8–10)

### PR 8 · `d3c0f5f` · Animate the player

| File | Change |
| --- | --- |
| `code/player.py` | `import_animations` loads the walk, idle and attack folders for four directions. `update_status` sets `facing` and `status` from the movement. `animate` advances frames at 0.15 per game frame. |
| `graphics/test/player.png` | Removed. It was the static placeholder. |

Horizontal movement takes priority over vertical when choosing which way to face.

### PR 9 · `550c464` · Add sword attacks

| File | Change |
| --- | --- |
| `code/weapon.py` | New. `Weapon` is a sprite placed against the side of the player that they face, using `graphics/weapons/<name>/<direction>.png`. |
| `code/player.py` | `start_attack` stops the player, creates the weapon and plays `sword.wav`. `cooldowns` removes it after `ATTACK_TIME` plus the weapon's cooldown. `input` ignores keys during a swing. `update_status` picks the `_attack` pose. |
| `code/settings.py` | Added `ATTACK_TIME = 300` and the `WEAPONS` table (cooldown and damage for five weapons). |
| `README.md` | Added Space to the controls. |

### PR 10 · `da3ed85` · Switch between the five weapons with Q

`code/player.py`: Q moves to the next entry in `WEAPONS`. `switch_held` makes it change once per press instead of every frame. `README.md` lists the key.

## Part 3: Monsters and combat (PRs 11–14)

### PR 11 · `94e9dde` · Spawn monsters that chase the player

| File | Change |
| --- | --- |
| `code/entity.py` | New. `Entity` holds the movement, collision and animation code shared by the player and monsters. |
| `code/enemy.py` | New. `Enemy` loads idle, move and attack animations. `think` picks a state from the distance to the player; `update` moves and animates. |
| `code/player.py` | Now extends `Entity`; its own `move` and `collision` were removed. |
| `code/settings.py` | Added `PLAYER_ID`, `MONSTER_IDS` (map codes) and the `MONSTERS` stats table. |
| `code/level.py` | Only the `Enemy` import. |

**This commit was incomplete.** An editing step failed, so nothing spawned monsters yet. The next two commits finished it.

### PR 11 · `df4d6aa` · Spawn player and monsters from the entity map

`code/level.py`: loads `map/map_Entities.csv`, places the player and 35 monsters from it (replacing the hard-coded player position `(2000, 1400)`), adds the `enemy_sprites` group and calls `think` on each monster every frame. It also added a duplicate `from enemy import Enemy` line.

### PR 11 · `ad4b887` · Remove duplicate import

`code/level.py`: removes that duplicate line.

### PR 12 · `edba070` · Let weapons damage and kill monsters

| File | Change |
| --- | --- |
| `code/enemy.py` | Added `health` and `take_damage(amount, swing)`. A swing counts once per monster. A hit plays a sound and makes the monster flicker on a copy of its image; at zero health it dies with a sound. |
| `code/level.py` | `player_attack` damages every monster touching the weapon, using `attack_time` to identify the swing. |
| `code/settings.py` | Added `HIT_TIME = 300`. |

### PR 13 · `3557ce3` · Monsters hurt the player

| File | Change |
| --- | --- |
| `code/player.py` | Added `health`, `take_damage` (returns `False` while invulnerable) and `flicker`. |
| `code/enemy.py` | A monster in range damages the player and plays its attack sound. |
| `code/level.py` | At zero health the world freezes and "YOU DIED" is shown. `game_over` reports when to restart. |
| `code/main.py` | Builds a new `Level` when `game_over` is true. |
| `code/settings.py` | Added `PLAYER_HEALTH`, `INVULNERABLE_TIME`, `DEATH_SCREEN_TIME`, `ATTACK_SOUNDS`. |

### PR 14 · `e340da3` · Show health and current weapon

`code/ui.py` is new: a health bar at the top left and the equipped weapon's icon at the bottom left. `code/level.py` creates and draws it.

## Part 4: Game feel (PRs 15–18)

### PR 15 · `97586fb` · Play background music

| File | Change |
| --- | --- |
| `code/main.py` | Loops `audio/main.ogg`; M mutes and unmutes. |
| `code/settings.py` | Added `MUSIC_VOLUME = 0.2`. |
| `README.md` | Added M to the controls. |

### PR 16 · `db59eee` · Knock monsters back when hit

| File | Change |
| --- | --- |
| `code/enemy.py` | `take_damage` takes the attacker's position and sets a `knockback` vector. While it is longer than 1 px it replaces walking and shrinks by 20% per frame. |
| `code/level.py` | Passes the player's position to `take_damage`. |
| `code/settings.py` | Added a `knockback` strength per monster; the raccoon's is smallest. |

### PR 17 · `386c481` · Add attack and death effects

| File | Change |
| --- | --- |
| `code/particles.py` | New. `Effect` plays a particle animation once and removes itself. Frames are loaded once and cached. |
| `code/enemy.py` | Creates an effect when an attack lands and when a monster dies. |
| `code/settings.py` | Added `ATTACK_EFFECTS` and `DEATH_EFFECTS`. |

### PR 18 · `be3fce4` · Let the player cut grass

`code/level.py`: grass tiles also join a `grass_sprites` group. `cut_grass` removes any grass the weapon touches and plays one of six leaf effects. Cut grass no longer blocks movement.

## Part 5: Monster behaviour (PRs 19–21)

### PR 19 · `5b0123f` · Give monsters an attack cooldown

**Problem:** a monster in range hit again as soon as the player's invulnerability ended.

| File | Change |
| --- | --- |
| `code/enemy.py` | New `attack` method: strikes only when the cooldown has passed and the monster is not being knocked back. The attack pose lasts `ATTACK_POSE_TIME`. |
| `code/settings.py` | Added a `cooldown` per monster and `ATTACK_POSE_TIME = 300`. |

**Checked:** over 3 seconds of contact a squid hit three times, 1.2 s apart.

### PR 20 · `bf19eea` · Stop monsters stacking on each other

| File | Change |
| --- | --- |
| `code/entity.py` | Added `shove`, which moves a sprite (with collision) without changing its heading. |
| `code/level.py` | `separate_enemies` pushes overlapping pairs apart, at most 3 px each per frame. |
| `code/settings.py` | Added a `size` per monster, used as its personal space. |

### PR 21 · `310e3ab` · Make monsters walk around obstacles

| File | Change |
| --- | --- |
| `code/navigation.py` | New. `Navigator` runs a breadth-first search outward from the player's tile, up to 16 steps. It repeats only when the player changes tile or grass is cut. `next_point` returns the player if the way is clear, otherwise the neighbouring tile closest to the player. |
| `code/enemy.py` | Monsters are centred on their map tile and have a 56×48 movement hitbox (`MONSTER_BODY`). Weapon hits still use the image rectangle. |
| `code/level.py` | Updates the navigator each frame and passes it to `think`. |
| `code/settings.py` | Added `MONSTER_BODY`. |

**Checked:** from 40 random spots 4–10 tiles away a squid reached the player 40 times, against 26 walking straight.

## Part 6: Game loop and speed (PRs 22–26)

### PR 22 · `3ec5650` · Add a title screen

| File | Change |
| --- | --- |
| `code/main.py` | Added a `state` (`title` or `playing`), `handle_key` and `frame`. The game waits for Enter. |
| `code/ui.py` | Added `banner`: a dimmed screen with a heading and smaller lines. |
| `code/level.py` | Split drawing into `draw`, so a frozen level can sit behind a banner. The death screen uses `banner`. |
| `README.md` | Added Enter to the controls. |

### PR 23 · `b3d52b6` · Add pause

| File | Change |
| --- | --- |
| `code/gameclock.py` | New. `now()` is a clock that stops while paused. |
| `code/player.py`, `code/enemy.py`, `code/level.py` | All timers use `gameclock.now()` instead of `pygame.time.get_ticks()`. |
| `code/main.py` | P or Esc switches between `playing` and `paused`. |
| `README.md` | Added P and Esc. |

Music keeps playing while paused.

### PR 24 · `56aa196` · Keep score

| File | Change |
| --- | --- |
| `code/enemy.py` | `take_damage` returns the monster's score if the hit killed it, otherwise 0. |
| `code/level.py` | Adds up `score` and shows it on the death screen. |
| `code/ui.py` | Shows the score at the top right. |
| `code/settings.py` | Added a `score` per monster. |

### PR 25 · `69dfd21` · Win by defeating every monster

| File | Change |
| --- | --- |
| `code/level.py` | `won` is true when no monsters remain and the player is alive. The world freezes behind a "VICTORY" banner while the last effect finishes. |
| `code/main.py` | Enter on the victory screen starts a new game. |
| `README.md` | States the goal and the Enter key. |

### PR 26 · `3901890` · Speed up obstacle checks

**Problem:** movement and line-of-sight checks looped over every obstacle in Python.

| File | Change |
| --- | --- |
| `code/obstacles.py` | New. `ObstacleGroup.touching(area)` uses pygame's `collidelistall` to return only nearby hitboxes. |
| `code/entity.py` | `collision` checks only those. |
| `code/navigation.py` | `clear_line` checks only obstacles near the line. |
| `code/level.py` | Uses `ObstacleGroup` for obstacles. |

**Checked:** a headless frame with 12 monsters chasing went from 14.6 ms to 7.7 ms on the development machine.

## Part 7: Tests and fairness (PRs 28–32)

From here on, each gameplay change also adds tests to `tests/test_game.py`.

### PR 28 · `c5e05a1` · Add an automated test suite

| File | Change |
| --- | --- |
| `tests/helpers.py` | New. Runs the real game without a window, on a fake clock and fake keyboard, with helpers to place monsters and swing. |
| `tests/test_game.py` | New. 12 tests for movement, combat, monster behaviour and the game loop. |
| `docs/DEVELOPMENT.md` | Explains how to run them. |

### PR 29 · `8102294` · Only count hits that touch the artwork

`code/level.py`: `player_attack` also requires `collide_mask`, so the drawn pixels must touch. Before, a swing at an empty corner of an image counted.

### PR 30 · `0f436a0` · Monsters must see the player first

| File | Change |
| --- | --- |
| `code/enemy.py` | Added `alert` and `notice`. A monster notices the player in range with a clear view, or when hit. It then chases, also round corners, until the player is far enough away. |
| `code/settings.py` | Added `LOSE_INTEREST = 1.5`, a multiple of the notice radius. |

### PR 31 · `651c4f9` · Keep the camera on the map

`code/level.py`: `custom_draw` limits the camera offset to the floor image, so no black area shows at the edges.

### PR 32 · `8281d93` · Wait for Enter after dying

| File | Change |
| --- | --- |
| `code/level.py` | `game_over` and its timer were replaced by `lost` and `finished`. Winning puts the weapon away. |
| `code/main.py` | Enter restarts from either end screen, and end screens cannot be paused. |
| `code/player.py` | `end_attack` split out of `cooldowns`. |
| `code/settings.py` | Removed `DEATH_SCREEN_TIME`. |
| `README.md` | Updated the Enter key. |

## Part 8: Healing and magic (PRs 33–35)

### PR 33 · `c7f5567` · Monsters can drop healing leaves

| File | Change |
| --- | --- |
| `code/pickup.py` | New. `HealingLeaf`, a sprite lying on the ground. |
| `code/level.py` | `hit_enemy` now handles damage, score and drops in one place. `collect_pickups` uses a leaf only when the player is hurt. |
| `code/player.py` | Added `heal`, with sound and effect. |
| `code/settings.py` | Added a `drop` chance per monster and `LEAF_HEALING = 25`. |

### PR 34 · `a914d82` · Cast fireballs with E

| File | Change |
| --- | --- |
| `code/magic.py` | New. `Fireball` flies straight until its range runs out. |
| `code/player.py` | Added `energy`, which refills over time, `spend` and `cast_fireball`. One spell per key press. |
| `code/level.py` | `spell_hits` damages what a fireball touches and removes the fireball. `cut_grass` takes the sprite that cuts, so fireballs burn grass. |
| `code/ui.py` | Added the energy bar; both bars share a new `bar` method. |
| `code/settings.py` | Added the energy and fireball numbers. |
| `code/main.py`, `README.md` | List the key. |

### PR 35 · `215e17d` · Heal with R

`code/player.py`: `cast_heal` trades `HEAL_COST` energy for `HEAL_AMOUNT` health, and does nothing at full health. The two numbers are in `code/settings.py`; `code/main.py` and `README.md` list the key.

## Part 9: Feedback and polish (PRs 36–38)

### PR 36 · `7a1e31a` · Show monster health and how many are left

`code/ui.py`: `monster_bar` draws a small bar above a monster, and `draw` shows the number left under the score. `code/level.py` draws bars only for hurt monsters.

### PR 37 · `1e52af0` · Reward fast wins and remember the best score

**Problem:** a win needs every monster, so every win had the same score.

| File | Change |
| --- | --- |
| `code/highscore.py` | New. Loads and saves the best score in `savegame.json`; a missing or damaged file counts as 0. |
| `code/level.py` | Counts `play_time`. `finish` settles the time bonus and best score once and builds the end screen lines. |
| `code/main.py` | Shows the best score on the title screen. |
| `code/settings.py` | Added `TIME_BONUS` and `TIME_BONUS_LOSS`. |
| `.gitignore` | Ignores `savegame.json`. |
| `tests/helpers.py` | Tests use a temporary save file. |

### PR 38 · `aa22e33` · Move with WASD too

`code/player.py`: each direction accepts its arrow key or W, A, S, D. `code/main.py` and `README.md` list them.

## Part 10: Fair combat and rounds (PRs 40–45)

These came from letting a simple scripted player ("bot") play whole games, which showed problems that single checks had missed.

### PR 40 · `e95a367` · Let swings hit monsters pressed against the player

**Problem:** the blade starts at the edge of the player, so a monster standing diagonally against the player could never be hit. The bot died within 21 seconds without a kill in 12 of 12 games.

`code/weapon.py`: `Weapon.swing` covers the blade and the half of the player facing it. `code/level.py`: `player_attack` uses it.

### PR 41 · `99c3aa6` · Let the player fit through one-tile gaps

**Problem:** the player was exactly one tile wide, so gaps needed pixel-perfect alignment.

`code/entity.py`: `set_hitbox` takes a width and a height reduction. `code/player.py`: the hitbox is 44×38 instead of 64×38.

### PR 42 · `18b6fc4` · Monsters wind up before they strike

| File | Change |
| --- | --- |
| `code/enemy.py` | `attack` starts a wind-up, during which the monster glows red. `strike` deals the damage only if the player is still in reach and in view (`in_reach`). |
| `code/settings.py` | Added a `windup` per monster and `STRIKE_REACH`. |

### PR 43 · `bb966cc` · Dodge with Shift

| File | Change |
| --- | --- |
| `code/player.py` | `dodge` starts a fast move that cannot be hurt and may interrupt a swing. Reading the direction keys moved to `read_direction`. |
| `code/settings.py` | Added `DODGE_TIME`, `DODGE_SPEED`, `DODGE_COOLDOWN`. |
| `code/main.py`, `README.md` | List the key. |

### PR 44 · `323cdcc` · Cut any grass that blocks the player

`code/level.py`: swings cut grass with the same area as monsters. The blade alone missed 9–20% of the time, depending on the weapon.

### PR 45 · `7dfbf10` · Play on through harder rounds

| File | Change |
| --- | --- |
| `code/level.py` | Takes a round number and starting score. `next` returns a harder round after a win or a new game after a death. |
| `code/enemy.py` | Health and damage are multiplied by the round's strength, on a copy of the stats. |
| `code/ui.py` | Shows the round. |
| `code/settings.py` | Added `ROUND_GROWTH = 0.25`. |
| `code/main.py`, `README.md` | Enter plays the next level. |

## Part 11: Comfort and upgrades (PRs 47–50)

### PR 47 · `9a398ed` · Pause the music and pause when the window loses focus

`code/main.py`: `pause` and `resume` also stop and restart the music and sounds. Events moved from `run` to `handle_event`, which pauses a running game when the window loses focus.

### PR 48 · `e3f87bd` · Fullscreen with F11 and a resizable window

`code/main.py`: the window uses `pygame.SCALED` and `pygame.RESIZABLE`, so the picture scales to fit. F11 switches to fullscreen, or does nothing where the display cannot. Q quits while paused.

### PR 49 · `2ed2288` · Point to the nearest monster when none is on screen

| File | Change |
| --- | --- |
| `code/level.py` | `hidden_target` finds the nearest monster if none is visible. |
| `code/ui.py` | `arrow` draws a small arrow next to the player. |

### PR 50 · `ee135f5`, `5c485f6` · Choose an upgrade after each round

| File | Change |
| --- | --- |
| `code/settings.py` | Added `UPGRADES`. |
| `code/player.py` | `max_health`, `max_energy` and `strength` replace fixed values. `carry_over` keeps them and the weapon for the next round. |
| `code/level.py` | `next_round` replaces `next`. Damage is multiplied by the player's strength. |
| `code/main.py` | 1, 2 and 3 choose an upgrade after a win. Enter only starts again after dying. |
| `code/ui.py` | The bars grow with the upgrades. |

The second commit raised the health upgrade from 20 to 30 and made energy upgrades refill faster, because scripted games showed both were much weaker than damage.

## Part 12: Spirits, line-ups and saves (PRs 52–56)

### PR 52 · `2e52182` · Make the tests start faster

`tests/helpers.py`: tests open a plain window. The scaled one from PR 48 takes seconds to open on the simulated display.

### PR 53 · `cad84f2` · Spirits throw fire from a distance

| File | Change |
| --- | --- |
| `code/magic.py` | The flying part of `Fireball` became `Flame`. `MonsterFlame` flies towards where the player was standing. |
| `code/enemy.py` | Monsters with `throws` send a flame instead of striking. |
| `code/level.py` | `flame_hits` burns the player, lets a dodge pass through, and stops flames at obstacles. |
| `code/settings.py` | New spirit numbers, and `FLAME_SPEED`, `FLAME_RANGE`, `FLAME_BODY`. |

### PR 54 · `28d3ec2` · Tougher and different monsters in later rounds

| File | Change |
| --- | --- |
| `code/level.py` | `line_up` swaps and shuffles the monsters from round 2 on. |
| `code/settings.py` | Added `PROMOTIONS` and `RACCOON_DISTANCE`. |

### PR 55 · `b01baee` · Show damage numbers

`code/particles.py`: `FloatingNumber`. `code/level.py`: shows one for each hit, drawn on top of the world.

### PR 56 · `5637763` · Continue a saved round after closing the game

| File | Change |
| --- | --- |
| `code/highscore.py` | Also saves the round, and checks it before use. |
| `code/player.py` | `gear` and `equip` replace `carry_over`. |
| `code/level.py` | `next_round` saves, `resume` starts a saved round, and dying clears it. |
| `code/main.py`, `README.md` | C on the title screen continues. |

## Part 13: Weapons, sound and controllers (PRs 58–61)

### PR 58 · `65432e9` · Balance the weapons

`code/settings.py`: lance 30 → 23, axe 20 → 25, rapier 8 → 12 and sai 10 → 16 damage. The shorter the reach, the more damage per second.

### PR 59 · `4a4fbcf` · Choose a weapon with 1 to 5

| File | Change |
| --- | --- |
| `code/main.py` | `WEAPON_KEYS` next to `UPGRADE_KEYS`. |
| `code/player.py` | `wanted_weapon` holds a choice made during a swing until it ends. |
| `code/level.py`, `code/settings.py` | `can_upgrade` waits `UPGRADE_DELAY` after a win, because upgrades use the same keys. |
| `code/ui.py` | Shows the weapon's number. |

### PR 60 · `98b199a` · Control the volume of everything

| File | Change |
| --- | --- |
| `code/sound.py` | New. Loads each sound once and applies one volume and mute to all of them and the music. |
| `code/player.py`, `code/enemy.py`, `code/level.py` | Load sounds through it. |
| `code/main.py` | Keys for the volume, shown on the pause screen. M used to mute only the music. |
| `code/highscore.py` | Remembers the volume. |

### PR 61 · `984720b` · Play with a controller

| File | Change |
| --- | --- |
| `code/controls.py` | New. Translates buttons, stick and D-pad into the keys the game already uses. |
| `code/player.py` | Reads input through `controls.Held`. |
| `code/main.py` | Handles buttons, plugging in and unplugging. Unplugging pauses the game. |

## Part 14: Automatic tests, charges and combos (PRs 63–67)

### PR 63 · `2cd0dd3`, `a8c6ca3` · Run the tests on GitHub

| File | Change |
| --- | --- |
| `.github/workflows/tests.yml` | New. Runs the suite on Windows and Linux for pull requests and changes to `main`. |
| `tests/helpers.py` | Every test starts with a running game clock. Two tests left it paused, so the suite failed when run as a whole. |

### PR 64 · `521cb33` · Find energy in cut grass

`code/level.py`: cut grass sometimes calls the player's new `gain_energy` and shows a sparkle. `code/settings.py`: `GRASS_ENERGY` and its chance.

### PR 65 · `28dbb3b` · Raccoons charge

| File | Change |
| --- | --- |
| `code/enemy.py` | `can_charge`, `prepare_charge` and `charge`. Hitting scenery ends the charge and stuns the monster. |
| `code/settings.py` | `charges` for the raccoon and the `CHARGE_` numbers. |

### PR 66 · `c5743b0` · Spirits pause longer between flames

`code/settings.py`: 1600 → 2400 ms. In scripted games almost all damage came from spirits.

### PR 67 · `60b5af7` · Reward quick kills with combos

| File | Change |
| --- | --- |
| `code/level.py` | Counts kills in quick succession and multiplies their score. |
| `code/ui.py` | Shows the multiplier. |
| `code/settings.py` | Added `COMBO_TIME`, `COMBO_STEP` and `COMBO_LIMIT`. |

## Part 15: Playtest tool, boss and feedback (PRs 69–72)

### PR 69 · `9b97c45` · Add the scripted player as a tool

`tools/playtest.py`: new. It uses each weapon's real reach; earlier versions swung the axe and sai from too far away.

### PR 70 · `ec60db0` · A boss every third round

| File | Change |
| --- | --- |
| `code/enemy.py` | `boss` multiplies the raccoon's numbers and artwork. |
| `code/level.py` | Makes the first raccoon the boss, and restores the player's health when it dies. |
| `code/ui.py` | `boss_bar`. |
| `code/settings.py` | The `BOSS_` numbers. |

### PR 71 · `2149382` · Make getting hurt clearer

`code/level.py`: the camera shakes briefly. `code/ui.py`: the screen edge pulses red at low health.

### PR 72 · `0206147` · Show which moves are ready

`code/player.py`: `ready` lists dodge, fire and heal. `code/ui.py`: shows them under the bars, grey when they would not work.

## Part 16: More upgrades and a map (PRs 74–76)

### PR 74 · `6254127` · Scale healing with full health

`LEAF_HEALING` and `HEAL_AMOUNT` in `code/settings.py` are now shares of full health.

### PR 75 · `26e40ed` · Offer three of six upgrades

| File | Change |
| --- | --- |
| `code/settings.py` | `UPGRADES` gained speed, dodge rate and luck, and lists each starting value. |
| `code/level.py` | `offers` holds three picked at random after a win. Luck changes the chance of leaves and energy. |
| `code/player.py` | `dodge_rate` and `luck`. |
| `code/highscore.py` | Older saves start new upgrades at their normal value. |
| `tools/playtest.py` | Letters for the new upgrades. |

### PR 76 · `67615b2` · Add a small map

| File | Change |
| --- | --- |
| `code/minimap.py` | New. Draws scenery once, and a dot for the player, every monster and every leaf. |
| `code/main.py`, `code/controls.py` | Tab or LB hides or shows it. |
| `code/settings.py` | `MAP_SCALE` and `MAP_COLOURS`. |

## Part 17: Bug hunt (PRs 78–80)

### PR 78 · `f08ed95` · Healing cannot undo death

`code/player.py`, `code/level.py`: beating a boss or touching a leaf in the frame you died brought you back to life.

### PR 79 · `bb4001c` · Raccoons finish a strike before charging

`code/enemy.py`: a charge could begin during the warning of a strike, which then landed later without a warning.

### PR 80 · `2274fec` · Start without an audio device

`code/main.py`: falls back to silent audio. The game used to crash on a computer without speakers.

## Part 18: Difficulty (PRs 82–83)

### PR 82 · `1a8e476` · Add easy and hard difficulty

| File | Change |
| --- | --- |
| `code/settings.py` | `DIFFICULTIES`: monster toughness and score factors. |
| `code/level.py` | `difficulty` changes monsters, points and the time bonus, and carries over between rounds. |
| `code/main.py`, `code/controls.py` | D or Y on the title screen changes it. |
| `code/highscore.py` | Remembers the choice, and stores it with a saved round. Older saves count as normal. |
| `code/ui.py` | Shows easy or hard under the round number. |
| `tools/playtest.py` | `--difficulty`. |

### PR 83 · `a33be2a` · Make playtest results repeatable

`tools/playtest.py`: one process per game. The clock used to carry over from one game to the next, which could change the result.

## Part 19: Monster behaviour (PRs 85–88)

### PR 85 · `1c37b6c` · Start every scripted game at the same time

`tools/playtest.py`: sets the clock to zero, so games also repeat exactly when several run in one process.

### PR 86 · `4299b4b` · Spirits back away between throws

`code/enemy.py`: `backing_off` moves a spirit away while it waits for its next throw and you are within 140 px (`keeps_away` in `code/settings.py`).

### PR 87 · `6158376` · Bamboo monsters call each other

| File | Change |
| --- | --- |
| `code/enemy.py` | `calling` is set when a bamboo monster sees the player by itself. |
| `code/level.py` | `answer_calls` alerts others of its kind nearby, with an exclamation mark over each. Calls are not passed on. |
| `code/settings.py` | `calls`: how far a call reaches. |

### PR 88 · `654f1a8` · Keep the scripted player from getting stuck

`tools/playtest.py`: after five seconds of walking without getting anywhere, it walks one way for a moment.

## Part 20: Help for new players (PRs 90–91)

### PR 90 · `f7e8745` · Show hints in the first round

| File | Change |
| --- | --- |
| `code/level.py` | `hint` picks the most useful move not tried yet. |
| `code/player.py` | `tried` records which moves have been used. |
| `code/controls.py` | `NAMES` holds what each move is called on the keyboard and a controller. |
| `code/ui.py`, `code/settings.py` | Drawing, and `HINT_DISTANCE`. |

### PR 91 · `9c0d8ef` · Add a help page

| File | Change |
| --- | --- |
| `code/main.py` | A `help` state, opened with H from the title or pause screen. |
| `code/ui.py`, `code/settings.py` | The page, and `MONSTER_TIPS`. |
| `code/controls.py` | X opens and closes it. |

## Part 21: Thunder (PRs 93–94)

### PR 93 · `10ed9f8` · Add a thunder spell

| File | Change |
| --- | --- |
| `code/player.py` | `cast_thunder` on F. |
| `code/level.py` | `thunder_hits` hurts and pushes every monster in range, once per cast. |
| `code/controls.py` | The right trigger casts it. |
| `code/settings.py` | `THUNDER_COST`, `THUNDER_DAMAGE` and `THUNDER_RANGE`. |

### PR 94 · `1638296` · Let the scripted player use thunder

`tools/playtest.py`: casts it when three or more monsters are close and it does not need the energy to heal.

## Part 22: Best runs and totals (PRs 96–97)

### PR 96 · `b95f2c0` · Keep a list of the best runs

| File | Change |
| --- | --- |
| `code/highscore.py` | `load_runs` and `record_run` keep the five best finished games. |
| `code/level.py` | Records the game when the player dies, and shows its place. |
| `code/main.py`, `code/controls.py`, `code/ui.py` | A page opened with S or RB on the title screen. |

### PR 97 · `319da16` · Count defeated monsters

| File | Change |
| --- | --- |
| `code/level.py` | `kills` counts each kind during a round. |
| `code/highscore.py` | `load_totals` and `add_totals`, saved at the end of a round. |
| `code/ui.py` | Shown under the best runs. |

## Part 23: Loading and saving (PRs 99–100)

### PR 99 · `a860574` · Read each image only once

| File | Change |
| --- | --- |
| `code/support.py` | `load_image` and `import_folder` remember what they have read. |
| `code/level.py` | `load_floor` does the same for the ground. |
| `code/ui.py`, `code/weapon.py`, `code/pickup.py`, `code/particles.py` | Use them. |

A new round now takes about 13 ms to start instead of 370 (one computer, no window).

### PR 100 · `b857ffd` · Save without risking the old file

`code/highscore.py`: writes a new file and then swaps it in, so a crash while saving no longer loses the scores.

## Part 24: Feedback (PRs 102–103)

### PR 102 · `b39dc03` · Announce each round

`code/level.py`, `code/ui.py`: the round number and what to expect, fading out over two seconds (`ANNOUNCE_FRAMES`). The game keeps running underneath.

### PR 103 · `f89a6fd` · Flash the energy bar when a spell costs too much

`code/player.py`: `short_of_energy` is true for a moment after a refused spell. `code/ui.py` draws a yellow frame around the bar.

## Part 25: Later rounds (PRs 105–107)

### PR 105 · `724d422` · Start later rounds with spirits far away

`code/level.py`: spirits get far starting places like raccoons, so nothing throws at you in the first second.

### PR 106 · `c1b3bdf` · Let monster damage grow more slowly

`code/settings.py`: `ROUND_DAMAGE_GROWTH` is 12% per round; health still grows by 25%. `code/enemy.py` takes the two factors separately.

### PR 107 · `2dbad90` · Add a giant spirit boss

| File | Change |
| --- | --- |
| `code/settings.py` | `BOSSES` lists each boss with its health and size factors, `BOSS_FLAMES` the directions it throws in, `BOSS_REACH` its attack radius. |
| `code/level.py` | Bosses take turns: raccoon in round 3, spirit in round 6, and so on. |
| `code/enemy.py`, `code/magic.py` | A throwing boss throws three flames. |
| `code/ui.py` | The bar and the announcement name the boss. |

## Part 26: Back to the title screen (PRs 109–110)

### PR 109 · `b228cfb` · Return to the title screen

`code/main.py`: `go_to_title`, with T while paused or after dying. `code/controls.py`: Y while paused, Back after dying. The best score and the saved round are read again.

### PR 110 · `87e5cb2` · Test the game with random input

`tests/test_game.py`: 1500 frames of random keys through every screen.

## Part 27: Freeze while pausing (PR 112)

### PR 112 · `59ebf28` · Fix a rare freeze when pausing

`code/sound.py`: `pause` and `resume` stop all sound effects before touching the music. pygame could lock up if an effect ended at that moment. `code/main.py` uses them.

## Part 28: Second review (PRs 114–115)

### PR 114 · `c0b499a` · Stop quick weapons from pinning a boss

`code/settings.py`, `code/enemy.py`: `BOSS_KNOCKBACK` makes bosses hard to push, so they keep attacking.

### PR 115 · `3863a1a` · Read the best runs once per visit

`code/main.py`: `records` is read when the page opens instead of every frame.

## Part 29: Angry squids (PR 117)

### PR 117 · `a29ea24` · Make badly hurt squids faster

`code/enemy.py`: `pace` speeds up walking and recovery for monsters with `angers` in `code/settings.py`.

## Part 30: Energy stars (PR 119)

### PR 119 · `a34ccdd` · Let spirits drop energy stars

| File | Change |
| --- | --- |
| `code/pickup.py` | `Pickup` is shared by `HealingLeaf` and the new `EnergyStar`; each knows how it is used. |
| `code/level.py` | Drops them, and collects either kind. |
| `code/minimap.py`, `code/settings.py` | A blue dot, `STAR_ENERGY` and `star_drop`. |

## Part 31: Well-timed dodges (PR 121)

### PR 121 · `b6989cb` · Reward a well-timed dodge

`code/player.py`: `avoid` rewards the first attack that a dodge avoids. `code/level.py` calls it for flames.

## Part 32: Options (PR 123)

### PR 123 · `c0c51b1` · Add an options page

| File | Change |
| --- | --- |
| `code/options.py` | New. Which options are on. |
| `code/highscore.py` | Saves them. |
| `code/main.py`, `code/controls.py` | The page. |
| `code/level.py`, `code/player.py`, `code/enemy.py`, `code/ui.py` | Respect them. |

## Part 33: Controller prompts (PR 125)

### PR 125 · `86b9c7a` · Name controller buttons on screen

`code/controls.py`: `prompt` picks the keyboard or the controller text; `code/main.py`, `code/level.py` and `code/ui.py` use it.

## Part 34: Upgrades on the pause screen (PR 127)

### PR 127 · `930fe90` · List your upgrades on the pause screen

`code/player.py`: `upgrades` puts them into words. `code/ui.py`: `wrap` splits long lines, and `banner` moves up when it needs the room.

## Part 35: Night rounds (PR 129)

### PR 129 · `d0156b5` · Make every fourth round a night round

| File | Change |
| --- | --- |
| `code/level.py` | `night` darkens the round and shortens how far monsters see. |
| `code/ui.py` | `draw_darkness` makes the shade once. |
| `code/settings.py` | `NIGHT_EVERY`, `NIGHT_SIGHT`, `NIGHT_LIGHT` and `NIGHT_DARKNESS`. |

## Part 36: Spirits take turns (PR 131)

### PR 131 · `5f51544` · Let spirits take turns throwing

`code/enemy.py`: `my_turn` makes a throwing monster wait until `THROW_GAP` has passed since another one began. `code/level.py` keeps the time.

## Part 37: Screenshot (PR 133)

### PR 133 · `b4fe30d` · Show a screenshot in the README

`README.md`, `docs/screenshot.png`: a picture and a short list of features.

## Part 38: Saved rounds and totals (PRs 135–136)

### PR 135 · `ea73404` · Keep the saved round when a new game ends early

`code/level.py`: dying in round 1 no longer clears the saved round, since that round cannot belong to it.

### PR 136 · `4fc68ed` · Count monsters defeated in rounds left early

`code/level.py`: `leave` adds them to the totals. `code/main.py` calls it on the way to the title screen and when the game closes.

## Part 39: Finishing blows (PR 138)

### PR 138 · `096b537` · Make every third hit in a row a finishing blow

| File | Change |
| --- | --- |
| `code/player.py` | Counts swings that hit, once per swing. |
| `code/weapon.py` | `glow` marks a finishing blow. |
| `code/level.py`, `code/enemy.py` | More damage and a harder push. |

## Part 40: Orange stars (PR 140)

### PR 140 · `875fea0` · Let squids drop stars that add damage

| File | Change |
| --- | --- |
| `code/pickup.py` | `PowerStar`. |
| `code/player.py` | `power_up`, and `damage_factor` for weapons and spells. |
| `code/ui.py` | Shows the seconds left; the help page explains all stars. |

## Part 41: Golden monsters (PR 142)

### PR 142 · `1b22db9` · Hide a golden monster in every later round

| File | Change |
| --- | --- |
| `code/enemy.py` | `golden` colours copies of the pictures and raises health and score. |
| `code/level.py` | Picks one, never the boss; `news` collects the lines of the announcement. |
| `code/minimap.py` | Its own dot. |

## Part 42: Challenges (PR 144)

### PR 144 · `7df759f` · Give each later round a challenge

| File | Change |
| --- | --- |
| `code/challenge.py` | New. The five goals and how each is checked. |
| `code/player.py`, `code/level.py` | Count hits, dodged attacks, spells and the longest run of quick kills; pay the bonus. |
| `code/main.py` | Shows it on the pause screen. |

## Part 43: Round summary (PR 146)

### PR 146 · `b07f49e` · Tell how a round went on the end screens

`code/level.py`: `summary` puts the counts into words for `finish`.

## Part 44: Rain (PR 148)

### PR 148 · `cc3302f` · Make every fifth round a rainy one

| File | Change |
| --- | --- |
| `code/level.py` | `rain` sets how far fire and thunder reach. |
| `code/magic.py` | Fire uses `fire_reach` of whoever threw it. |
| `code/ui.py` | `rain` draws the drops from the game clock, so they stop while paused. |

## Part 45: Music option (PR 150)

### PR 150 · `49a887d` · Allow switching off only the music

| File | Change |
| --- | --- |
| `code/options.py`, `code/sound.py` | The new option. |
| `code/main.py`, `code/controls.py` | Y changes it on a controller. |

## Part 46: A third boss (PR 152)

### PR 152 · `834bffb` · Add a giant bamboo boss that brings helpers

| File | Change |
| --- | --- |
| `code/settings.py` | `BOSSES` has a third entry, and damage per boss instead of `BOSS_DAMAGE`; `HELPERS` and its limits. |
| `code/enemy.py` | `wants_helpers`. |
| `code/level.py` | `bring_helpers` puts them on free ground beside the boss; `add_enemy` is shared with the start of a round. |
| `tools/playtest.py` | Counts only the monsters that were there at the start. |

## Part 47: Fair late rounds (PR 154)

### PR 154 · `290ade0` · Keep every kind of monster in late rounds

`code/settings.py`, `code/level.py`: `PROMOTED_ROUNDS` limits the swapping. `tools/playtest.py`: a longer time limit.

## Part 48: Early presses (PR 156)

### PR 156 · `2ba028d` · Remember buttons pressed a moment too early

| File | Change |
| --- | --- |
| `code/player.py` | `remember_presses` notes each new press, and `wants` lets it count for `PRESS_MEMORY` after it. Buttons already down when a round starts are ignored, so choosing an upgrade with a controller no longer casts a spell or dodges. |

## Part 49: Diagonal fireballs (PR 157)

### PR 157 · `9304d0e` · Aim fireballs in eight directions

`code/magic.py`: `Fireball` follows the direction the player walks, and the way they face when standing still.

## Part 50: Returned flames (PR 158)

### PR 158 · `4ee9b50` · Send flames back with a well-timed swing

| File | Change |
| --- | --- |
| `code/level.py` | `return_flames`: the start of a swing turns a flame it touches around. |
| `code/magic.py` | `ReturnedFlame`; each spell carries its own damage. |

## Part 51: Combo timer (PR 159)

### PR 159 · `1383a96` · Show how long a combo lasts

`code/level.py`, `code/ui.py`: `combo_left` and `combo_bar`, a shrinking line under the combo.

## Part 52: Challenge progress (PR 160)

### PR 160 · `a93f951` · Show the challenge's progress during the round

`code/challenge.py`, `code/ui.py`: each challenge has a short state, shown under the round number: white while open, green once met, grey when missed.

## Part 53: Cheaper spells (PR 161)

### PR 161 · `b0bcd22` · Offer cheaper spells as an upgrade

`code/settings.py`, `code/player.py`: a seventh upgrade, `thrift`, which divides what spells cost. `tools/playtest.py` knows it as `c`.

## Part 54: More challenges (PR 162)

### PR 162 · `da21832` · Add challenges for finishing blows and returned flames

`code/challenge.py`, `code/player.py`: two more challenges, for finishing blows and for flames hit back.

## Part 55: Fastest win (PR 163)

### PR 163 · `8e7287d` · Remember the fastest win on each difficulty

| File | Change |
| --- | --- |
| `code/highscore.py` | `submit_time` and `load_fastest`, one time per difficulty. |
| `code/level.py`, `code/ui.py`, `code/main.py` | Told after a win and on the page of best runs. |
| `code/support.py` | `clock_time` writes seconds as minutes and seconds. |

## Part 56: Stunned monsters (PR 164)

### PR 164 · `cf821bd` · Make hits on stunned monsters count for more

`code/level.py`, `code/enemy.py`, `code/ui.py`: hits on a stunned monster do `STUNNED_DAMAGE` times as much, and stars circle above it.

## Part 57: Drifting leaves and stars (PR 165)

### PR 165 · `0f1f002` · Let leaves and stars drift to the player

`code/pickup.py`, `code/level.py`: items within `PICKUP_PULL` move to the player when `wanted`, which means that nothing of them would be wasted. `needed` and `give` replace `use`.

## Part 58: Sneak attacks (PR 167)

### PR 167 · `1147aba` · Reward hits on monsters that have not noticed the player

`code/level.py`, `code/enemy.py`: hits on a monster that is not `alert` do `SNEAK_DAMAGE` times as much. Monsters that have the player in reach now count as alert too.

## Part 59: Warning marks (PR 168)

### PR 168 · `cde50eb` · Mark monsters that are about to strike

`code/ui.py`, `code/level.py`: `warning_mark` shows an exclamation mark above a monster for as long as it glows red.

## Part 60: Points on screen (PR 169)

### PR 169 · `5bf594c` · Show the points for each kill

`code/level.py`, `code/particles.py`: the points for a kill float up in green, with the combo and difficulty included.

## Part 61: Asking before leaving (PR 170)

### PR 170 · `2930dbc` · Ask before leaving a round

`code/main.py`: T and Q on the pause screen have to be pressed twice once a monster has been defeated in the round.

## Part 62: What comes next (PR 171)

### PR 171 · `cd4a151` · Tell what the next round brings

`code/level.py`: `preview` names the night, rain or boss of a round, and the victory screen shows it for the next one. `is_night`, `is_rainy` and `boss_of` decide it in one place.

## Part 63: Dash strikes (PR 172)

### PR 172 · `02100e5` · Make a swing right after a dodge hit harder

`code/player.py`, `code/level.py`: a swing begun within `DASH_STRIKE_TIME` after a dodge glows and does `DASH_STRIKE_DAMAGE` times as much.

## Part 64: Burning monsters (PR 173)

### PR 173 · `5cb5d54` · Let fireballs set monsters on fire

`code/enemy.py`, `code/level.py`, `code/magic.py`: a fireball sets a monster on fire, which hurts it `BURN_TIMES` more times without pushing it. Rain puts it out. Monsters remember their last few hits in `recent_hits`, because a burn or fireball during a swing could let that swing hit twice.

## Part 65: Thunder interrupts (PR 174)

### PR 174 · `94992ad` · Let thunder stop attacks being prepared

`code/enemy.py`, `code/level.py`: `interrupt` breaks off a strike, throw or charge that is being prepared, unless it is a boss.

## Part 66: A trait for each weapon (PR 175)

### PR 175 · `650c11b` · Give each weapon its own strength

`code/settings.py`, `code/level.py`, `code/player.py`: `WEAPONS` has one extra number per weapon, and `WEAPON_TRAITS` says what it does.

## Part 67: Energy for quick kills (PR 176)

### PR 176 · `b38fcd1` · Give energy for quick kills

`code/level.py`: each kill in a combo after the first gives `COMBO_ENERGY`.

## Part 68: Purple stars (PR 177)

### PR 177 · `f0b104d` · Let bamboo monsters drop shields

| File | Change |
| --- | --- |
| `code/pickup.py` | `ShieldStar`, left by bamboo monsters. |
| `code/player.py` | `shield` stops one hit, which then does not count as taken. |
| `code/ui.py` | `shield_ring` around the player. |

## Part 69: Leaves in the grass (PR 178)

### PR 178 · `8327759` · Hide healing leaves in the grass

`code/level.py`: cut grass can hide a healing leaf while the player is hurt (`GRASS_LEAF_CHANCE`).

## Part 70: Better healing (PR 179)

### PR 179 · `d654119` · Offer better healing as an upgrade

`code/settings.py`, `code/player.py`, `code/pickup.py`: an eighth upgrade, `mending`, for leaves and the heal spell. `tools/playtest.py` knows it as `m`.

## Part 71: Other upgrades (PR 180)

### PR 180 · `fdb970a` · Let points buy other upgrades to choose from

`code/level.py`, `code/main.py`, `code/controls.py`: 4 (Y on a controller) swaps the three upgrades on offer for three others, once per round, for `SWAP_COST` points. The best score is saved before that.

## Part 72: Fog (PR 181)

### PR 181 · `b6b5aac` · Make every seventh round a foggy one

| File | Change |
| --- | --- |
| `code/level.py` | Every seventh round is foggy: monsters notice the player from half the distance. |
| `code/ui.py` | `draw_shade` draws both night and fog. |

## Part 73: Grades (PR 182)

### PR 182 · `2ff5c89` · Grade every won round

`code/level.py`: `grade` rates a won round from S to C by hits taken, time and the challenge.

## Part 74: Goals (PR 183)

### PR 183 · `f734de2` · Add long-term goals

| File | Change |
| --- | --- |
| `code/goals.py` | Ten long-term goals, checked when a round ends. |
| `code/highscore.py` | Saves the ones reached. |
| `code/main.py`, `code/ui.py`, `code/controls.py` | A page for them, under G or LB on the title screen. |

## Part 75: Window icon and pointer (PR 184)

### PR 184 · `fe75f6f` · Give the window an icon and hide the pointer while playing

`code/main.py`: the window shows the player as its icon, and the mouse pointer is hidden while playing.

## Part 76: Second help page (PR 185)

### PR 185 · `e5e860a` · Explain weapons and moves on a second help page

`code/ui.py`, `code/main.py`, `code/settings.py`: H on the help page turns to a second one, about the weapons and the less obvious moves.

## Part 77: Furious bosses (PR 186)

### PR 186 · `65f875a` · Make badly hurt bosses furious

`code/enemy.py`, `code/ui.py`: below `FURIOUS_HEALTH` a boss moves and attacks `FURIOUS_PACE` times as fast, and its bar turns red.

## Part 78: Tests by subject (PR 187)

### PR 187 · `1f8a0fc` · Split the tests by subject and run them in parallel

| File | Change |
| --- | --- |
| `tests/` | `test_game.py` is split into seven files by subject, with the same tests. |
| `tools/run_tests.py` | Runs them in several processes. |
| `tests/helpers.py` | `without_drawing`, for long tests that check nothing on the screen. |
| `code/gameclock.py`, `tools/playtest.py` | `reset`: the scripted player failed when tests before it had paused the game. |

## Part 79: Rounds and loot apart (PR 188)

### PR 188 · `539ce63` · Move round rules and loot out of the level

`code/rounds.py` decides what a round brings, and `code/loot.py` what monsters leave. Both were part of `code/level.py`. Nothing changes in the game.

## Part 80: The last monsters (PR 189)

### PR 189 · `e340a75` · Let the last monsters come to the player

`code/level.py`, `code/enemy.py`, `code/navigation.py`: once `HUNTERS` or fewer are left they find the player from anywhere on the map.

## Part 81: What defeated you (PR 190)

### PR 190 · `bacfe81` · Tell what defeated the player

`code/enemy.py`, `code/level.py`: the player remembers in `hurt_by` what hit last, and the end screen names it.

## Part 82: Wandering monsters (PR 191)

### PR 191 · `db29f19` · Let monsters stroll about until they notice the player

`code/enemy.py`: `wander` makes monsters that have not noticed the player stroll around their place.

## Part 83: Giving up (PR 192)

### PR 192 · `3371c3e` · Show when a monster loses the player

`code/enemy.py`, `code/level.py`: a question mark floats up from a monster that loses the player.

## Part 84: Into the scenery (PR 193)

### PR 193 · `0e8e40c` · Hurt monsters that are knocked into scenery

`code/enemy.py`, `code/level.py`: a monster knocked into scenery at `WALL_SPEED` or faster takes `WALL_DAMAGE`, at most once per `WALL_GAP`.

## Part 85: Trampling (PR 194)

### PR 194 · `6962c67` · Let charging raccoons trample other monsters

`code/level.py`: `trample` lets a charging raccoon hurt every other monster in its way, except a boss, once per charge. The player gets the points.

## Part 86: Numbers on the bars (PR 195)

### PR 195 · `8095ec8` · Write health and energy as numbers

`code/ui.py`: health and energy are also written as numbers.

## Part 87: Trailing bars (PR 196)

### PR 196 · `e57ee13` · Let lost health fade from the bars

`code/ui.py`: what a hit took from the health bar, or the bar of a boss, stays pale for a moment.

## Part 88: Frost (PR 197)

### PR 197 · `3e4834b` · Add a frost spell

`code/player.py`, `code/enemy.py`, `code/level.py`, `code/controls.py`: a fourth spell, on V or the left trigger. `Enemy.pace` is lower while a monster is chilled.

## Part 89: A spring (PR 198)

### PR 198 · `365950d` · Add a healing spring to every round

`code/spring.py`: a pool that heals the player once per round. It stands where a monster starts, so it can always be reached, and in another place each round.

## Part 90: Grass fires (PR 199)

### PR 199 · `b9bfdb0` · Let fireballs set neighbouring grass on fire

`code/level.py`: `set_fire` and `burn_grass` let the fire of a fireball jump up to `GRASS_FIRE_STEPS` pieces of grass further.

## Part 91: Lightning (PR 200)

### PR 200 · `9926a3b` · Add lightning to rainy rounds

`code/hazards.py`: a marked place that hurts everyone in it after a moment. In the rain, `Level.storm` adds one near the player every few seconds.

## Part 92: Icy spirits (PR 201)

### PR 201 · `4b62be4` · Add icy spirits

`VARIANTS` in `code/settings.py` lists monsters with a special power, `code/rounds.py` says how many a round has, and `Enemy.become_special` gives one its power and colours.

## Part 93: Healing bamboo (PR 202)

### PR 202 · `52a6892` · Add healing bamboo monsters

`code/level.py`: `heal_monsters` lets healing bamboo monsters that have noticed the player help the others around them.

## Part 94: Fiery squids (PR 203)

### PR 203 · `ad66490` · Add fiery squids

`code/level.py`: a fiery squid leaves a marked place that explodes a moment later.

## Part 95: Three more challenges (PR 204)

### PR 204 · `d8001f6` · Add three more challenges

`code/challenge.py`: surprise monsters, use several weapons, and strike after dodges.

## Part 96: Untouched (PR 205)

### PR 205 · `1b8dfba` · Reward a round won without being hit

`code/level.py`: a round won without being hit gives `UNTOUCHED_BONUS` points.

## Part 97: Where a hit came from (PR 206)

### PR 206 · `7b3fa82` · Show which side a hit came from

`code/player.py` remembers the place, and `code/ui.py` draws a red arc on that side of the player for a moment.

## Part 98: Damage numbers (PR 207)

### PR 207 · `85547c9` · Add an option to hide damage numbers

`code/options.py`: a fifth option hides the numbers that hits show. On a controller it is LB.

## Part 99: Fullscreen is remembered (PR 208)

### PR 208 · `199eb0d` · Remember fullscreen

`code/main.py`, `code/highscore.py`: the game starts in fullscreen if it was left that way.

## Part 100: Rounds and time (PR 209)

### PR 209 · `227e095` · Show rounds won and time played

`code/highscore.py`: the page of best runs also shows how many rounds were won and how long was played.

## Part 101: The most dangerous monster (PR 210)

### PR 210 · `f7d7028` · Show what defeats the player most often

`code/highscore.py` counts what defeated the player, and the page of best runs names the most frequent one.

## Part 102: Back to the last weapon (PR 211)

### PR 211 · `d286225` · Add a key for the last weapon

`code/player.py`, `code/main.py`: X, or pressing the right stick, takes the weapon used before.

## Part 103: The view on the map (PR 212)

### PR 212 · `40beb9f` · Outline the visible part on the map

`code/minimap.py`: a thin frame shows which part of the world is on screen.

## Part 104: Shadows (PR 213)

### PR 213 · `f646a72` · Give the player and monsters shadows

`code/entity.py`: the player and monsters cast a small shadow, sized by their picture.

## Part 105: Fading in (PR 214)

### PR 214 · `457dbdc` · Fade in at the start of a round

`code/level.py`, `code/ui.py`: a round starts dark and gets bright within `FADE_FRAMES`.

## Part 106: The volume on screen (PR 215)

### PR 215 · `a58df5e` · Show the volume when it changes

`code/main.py`, `code/ui.py`: changing the volume or muting shows the new state at the top for a moment.

## Part 107: Golden sparkles (PR 216)

### PR 216 · `55db6fd` · Let the golden monster sparkle

`code/enemy.py`: the golden monster sparkles, so it stands out more than by its colour alone.

## Part 108: Upgrades line by line (PR 217)

### PR 217 · `ccc2a51` · List offered upgrades line by line

`code/level.py`: each offered upgrade has its own line, which also says how many of it the player has.

## Part 109: Health per kill (PR 218)

### PR 218 · `0d00974` · Add an upgrade for health per kill

`leech` in `UPGRADES`: a ninth upgrade. It is the first that starts at 0, so `code/highscore.py` accepts that in a save.

## Part 110: Spells reach further (PR 219)

### PR 219 · `6041847` · Add an upgrade for the reach of spells

`spell_reach` in `UPGRADES`: a tenth upgrade, for fireball, thunder and frost.

## Part 111: A limit for each upgrade (PR 220)

### PR 220 · `56983c6` · Limit each upgrade to five

`UPGRADE_LIMIT` in `code/settings.py`: no upgrade is offered a sixth time, unless too few others are left.

## Part 112: Rumble (PR 221)

### PR 221 · `fd953d9` · Let controllers rumble when the player is hurt

`code/controls.py`: a controller with motors rumbles when the player is hurt. The option for screen shake switches it off too.

## Part 113: Hints for groups (PR 222)

### PR 222 · `6618e1e` · Hint at spells for groups of monsters

`code/level.py`: with two monsters or more nearby, the first round also suggests thunder and frost.

## Part 114: A third help page (PR 223)

### PR 223 · `5e64801` · Add a third help page

`code/ui.py`: explains the monsters with a special power, the marked places, the spring and grass fires. `tinted` moved to `code/support.py`, as the page uses it too.

## Part 115: Quitting from the title screen (PR 224)

### PR 224 · `eae71f4` · Let Q quit from the title screen

`code/main.py`: Q works there too. In fullscreen there was no way to leave without starting a round first.

## Part 116: Starting a round again (PR 225)

### PR 225 · `60e2881` · Let the player start a round again

`code/main.py`, `code/level.py`: R on the pause screen, or RB, starts the round again as it began. It asks first, like leaving.

## Part 117: A damaged save file (PR 226)

### PR 226 · `fb146ad` · Keep a damaged save file

`code/highscore.py`: a save file that cannot be read is renamed to `savegame.json.damaged`. Before, the next save replaced it.

## Part 118: Documentation is checked (PR 227)

### PR 227 · `a39a628` · Check the documentation against the game

`tests/test_docs.py` compares the tables in `docs/GAMEPLAY.md` with the game, and checks the links between documents.

## Part 119: Late rounds under test (PR 228)

### PR 228 · `a54b1c2` · Test late rounds with random play

`tests/test_whole_game.py`: random play in rounds 2 to 12, with every kind of weather, boss and special monster.

## Part 120: Sounds from afar (PR 229)

### PR 229 · `ad17370` · Make distant monsters quieter

`code/sound.py`: `play_at` makes the sounds of monsters quieter with their distance from the player.

## Part 121: Five more goals (PR 230)

### PR 230 · `0a9374b` · Add five more long-term goals

`code/goals.py`: for the special monsters, lightning, winning without spells, a good grade in a late round, and round 15.

## Part 122: Title screen lines (PR 231)

### PR 231 · `c30e3d8` · Keep every line of the title screen whole

`code/main.py`: the list of keys had grown too wide and broke in the middle of a line. A test now checks every line.

## Part 123: Evening (PR 232)

### PR 232 · `e9bcd7e` · Add an evening before each night

`code/rounds.py`, `code/ui.py`: the round before a night has a warm light, as a sign of what comes next.

## Part 124: How the round is going (PR 233)

### PR 233 · `294e10c` · Show how the round is going while paused

`code/level.py`: the pause screen shows the time, the hits taken and the grade so far.

## Part 125: Controllers on Linux (PR 234)

### PR 234 · `f48dac3` · Fix the left trigger of controllers on Linux

`code/controls.py`: the left trigger and the pressed right stick have other numbers with the Linux driver. There, moving the right stick would have cast frost.

## Part 126: Harder late rounds (PR 235)

### PR 235 · `ddf7e4c` · Make late rounds harder

`growth` in `code/rounds.py`: from round 8 on, monsters gain more health and damage per round. For the scripted player the game had become easier the longer it went on.

## Part 127: README (PR 236)

### PR 236 · `55c76ca` · Show the game as it is now in the README

`README.md` and `docs/screenshot.png` show the game as it is now.

## Part 128: Nothing left over (PR 237)

### PR 237 · `e314c09` · Check that nothing unused is left over

`tests/test_tidy.py` fails when an import, a setting or a function is no longer used. Two unused imports are gone.

## Part 129: The camera in its own file (PR 238)

### PR 238 · `5da0bc7` · Move the camera to its own file

`YSortCameraGroup` moved from `code/level.py` to `code/camera.py`, unchanged.

## Part 130: Playtests add up (PR 239)

### PR 239 · `830c7d3` · Add up the games in playtests

`tools/playtest.py` ends with the number of games won in each round.

## Part 131: Spirits back off as long as they wait (PR 240)

### PR 240 · `70a4673` · Let spirits back off exactly as long as they wait

`backing_off` in `code/enemy.py` ignored frost and fury: a slowed spirit stood still next to the player, and a furious one ran away although it was ready to throw.

## Part 132: Fire melts frost (PR 241)

### PR 241 · `d14e8e5` · Let fire melt frost for extra damage

`spell_hits` in `code/level.py`: a fireball does one and a half times the damage to a monster slowed by frost, and thaws it.

## Part 133: Striking back (PR 242)

### PR 242 · `b521efd` · Make the swing after dodging an attack a finishing blow

`code/player.py`: after dodging through an attack, the next swing within 1.5 seconds is a finishing blow.

## Part 134: The axe stuns (PR 243)

### PR 243 · `41a6c37` · Let finishing blows of the axe stun

`stun` in `code/enemy.py`: a finishing blow of the axe stuns any monster but a boss for 0.9 seconds.

## Part 135: Sword waves (PR 244)

### PR 244 · `a7d3526` · Send out a wave from the sword at full health

`Wave` in `code/magic.py`: at full health, a finishing blow of the sword sends a wave ahead. It belongs to the swing, so no monster is hit by both.

## Part 136: Furious bosses do more (PR 245)

### PR 245 · `0d95963` · Give furious bosses more to do

`code/enemy.py`: below 40% health the spirit throws five flames, the bamboo monster brings three helpers and the raccoon charges again sooner.

## Part 137: A giant squid (PR 246)

### PR 246 · `8060177` · Add a giant squid as the fourth boss

A fourth boss, in round 12 and then every twelve rounds. `spit_ink` in `code/level.py`: circles at the player and around them, using the hazards that lightning uses.

## Part 138: The boss announces itself (PR 247)

### PR 247 · `146835d` · Tell when the boss has seen you

A line on the screen when the boss first sees the player, and a mark on its bar where it becomes furious.

## Part 139: A gift after a boss (PR 248)

### PR 248 · `acd7e7d` · Offer other upgrades for free after a boss

`swap_cost` in `code/level.py`: seeing three other upgrades is free after a boss round.

## Part 140: Stony raccoons (PR 249)

### PR 249 · `b14da45` · Add stony raccoons

A special monster of the fourth kind, from round 7. The goal about special monsters still asks for the other three.

## Part 141: Special monsters on the map (PR 250)

### PR 250 · `82cc0b0` · Show special monsters on the map

`code/minimap.py`: monsters with a special power are pink dots.

## Part 142: Sleepers at night (PR 251)

### PR 251 · `816ac1e` · Let some monsters sleep at night

One in three ordinary monsters is asleep at night, with rising letters z. It wakes up within 110 px of the player or when hit.

## Part 143: More golden monsters (PR 252)

### PR 252 · `8c517d2` · Add more golden monsters in later rounds

`golden_ones` in `code/rounds.py`: two from round 7 and three from round 13.

## Part 144: A hidden chest (PR 253)

### PR 253 · `9dfd601` · Hide a chest in each round

`code/chest.py`: one per round, at a place where a monster starts, so it can be reached. It is not on the map but sparkles.

## Part 145: Nothing is wasted (PR 254)

### PR 254 · `9777af9` · Give points for leaves and stars that were not needed

`finish` in `code/level.py`: leaves and stars still on the ground when a round is won are worth 100 points each.

## Part 146: Expert (PR 255)

### PR 255 · `7afbf8b` · Add an expert difficulty

A fourth difficulty: monsters with 160% health and damage, for double points.

## Part 147: What an upgrade changes (PR 256)

### PR 256 · `48fcfd1` · Show what an upgrade changes

`amount` in `code/player.py`: each offered upgrade shows the number before and after it.

## Part 148: Thorns (PR 257)

### PR 257 · `5039b96` · Add an upgrade that hurts attackers

A new upgrade: a monster that hits the player from nearby takes 15 damage, `thorn_hits` in `code/level.py`.

## Part 149: Longer combos (PR 258)

### PR 258 · `c6f6e43` · Add an upgrade for longer combos

A new upgrade that gives 1.5 seconds more for the next quick kill.

## Part 150: How far you got (PR 259)

### PR 259 · `7bf5400` · Count bosses and the furthest round

`code/highscore.py`: the furthest round and the bosses defeated, on the page with the best runs.

## Part 151: Two more challenges (PR 260)

### PR 260 · `c17cf30` · Add two more challenges

`code/challenge.py`: find the hidden chest, and strike three monsters with one thunder.

## Part 152: Beating your best (PR 261)

### PR 261 · `95bafb5` · Turn the score gold beyond the best

The score on the screen turns gold as soon as it is higher than the best one so far.

## Part 153: A clock (PR 262)

### PR 262 · `3e2aeee` · Show the time in this round

The time in this round is on the screen, since it counts for the bonus and the grade. The sixth option hides it.

## Part 154: A large map (PR 263)

### PR 263 · `297672f` · Add a large map

`code/minimap.py`: Tab first shows the map large in the middle of the screen, and then hides it.

## Part 155: What the arrow points to (PR 264)

### PR 264 · `16d6838` · Colour the arrow by what it points to

The arrow has the colour that the monster has on the map, so a boss can be told from others.

## Part 156: The way to the pool (PR 265)

### PR 265 · `1bcc4ee` · Point to the healing pool when badly hurt

Below 30% health a light blue arrow points to the healing pool, until it is on the screen or used.

## Part 157: Keys next to the moves (PR 266)

### PR 266 · `11aa838` · Show the keys next to the moves

The list of moves at the top left shows the key or button of each.

## Part 158: The other weapon (PR 267)

### PR 267 · `41002fe` · Show the weapon used before

The weapon that X brings back is shown small beside the current one.

## Part 159: Counting to the finishing blow (PR 268)

### PR 268 · `1af3d55` · Count the hits to a finishing blow on screen

Three dots above the weapon fill up with each hit in a row, and turn gold when the next is a finishing blow.

## Part 160: How long you are slow (PR 269)

### PR 269 · `fd68564` · Count down how long you are slowed

Next to the seconds of extra damage, the screen counts the seconds that an icy flame slows you.

## Part 161: Healing in numbers (PR 270)

### PR 270 · `83f529c` · Show healing in numbers

Health gained floats up from the player in green, like damage does in red.

## Part 162: Strong hits look strong (PR 271)

### PR 271 · `615af2a` · Make the numbers of strong hits larger

Finishing blows and hits on stunned or unaware monsters show larger numbers.

## Part 163: Mouse buttons (PR 272)

### PR 272 · `ba2dfa7` · Let the mouse attack, dodge and change weapons

`code/controls.py`: the left button attacks, the right one dodges, and the wheel changes the weapon. The cursor still does nothing.

## Part 164: Pictures (PR 273)

### PR 273 · `638c5fc` · Save a picture of the screen with F12

F12 saves the screen as a PNG file in `screenshots`, which git ignores.

## Part 165: What you would continue (PR 274)

### PR 274 · `3e75e67` · Describe the saved round on the title screen

The title screen shows the difficulty and score of the saved round.

## Part 166: A tip after dying (PR 275)

### PR 275 · `a8a4684` · Give a tip after dying

`DEATH_TIPS` in `code/settings.py`: the end screen gives advice about what defeated the player.

## Part 167: Fire lights the night (PR 276)

### PR 276 · `a16dd91` · Let fire light the night

`night` in `code/ui.py`: fireballs, flames, burning grass and burning monsters give light. The darkness is only copied and changed while something burns.

## Part 168: Dodges leave a trail (PR 277)

### PR 277 · `c67ec83` · Leave a trail when dodging

`Ghost` in `code/particles.py`: fading copies of the player along the way of a dodge.

## Part 169: The volume of the music (PR 278)

### PR 278 · `c75706c` · Add a volume for the music alone

`code/sound.py`: comma and period change the music alone, which is remembered.

## Part 170: Twenty goals (PR 279)

### PR 279 · `082f5f0` · Add five more goals

Five more in `code/goals.py`: a chest, a large thunder, the giant squid, round 5 on expert and round 20.

## Part 171: Help about bosses (PR 280)

### PR 280 · `5785613` · Add a help page about bosses

A fourth help page with a tip for each boss, and what later rounds bring.

## Part 172: Clearer circles (PR 281)

### PR 281 · `4b817c4` · Fill the circles on the ground

`danger` in `code/ui.py`: the part of a circle that has filled up is orange, so the time left is easier to see.

## Part 173: Trying a round (PR 282)

### PR 282 · `3cbb371` · Start at any round to try it

`python code/main.py --round 9` starts there with random upgrades and a temporary save file, to look at later rounds without playing up to them.

## Part 174: Random play further on (PR 283)

### PR 283 · `40ccd35` · Test random play in later rounds

`tests/test_whole_game.py`: random input also in rounds 15 to 35, on every difficulty, with every weapon and the newer keys.

## Part 175: Quicker frames (PR 284)

### PR 284 · `273e43f` · Draw only what is on the screen

`tools/measure_frames.py` measures the time for a frame. `code/camera.py` now draws only sprites on the screen instead of all in the world, and `separate_enemies` in `code/level.py` skips pairs that are far apart. The picture is the same to the pixel.

## Part 176: No single blow decides (PR 285)

### PR 285 · `0b63777` · Limit what a single hit can take

`take_damage` in `code/player.py`: one hit takes at most half of full health. In round 15 a charge of the giant raccoon took 182 of 250.

## Part 177: README again (PR 286)

### PR 286 · `7cd107a` · Show the game as it is now in the README

`README.md` and `docs/screenshot.png` show the game as it is now.

## Part 178: Long lists fit (PR 287)

### PR 287 · `b0d69a6` · Keep the heading of a long list on the screen

With many bonuses and goals the heading of the victory screen was cut off at the top. `UI.banner` now moves the lines closer together when they would not fit, and dims the game behind them more.

## Part 179: Keys or buttons (PR 288)

### PR 288 · `6af6eea` · Name the keys or buttons of what was used last

With a controller connected the texts always named its buttons, also for somebody who plays with the keyboard. `controls.notice_use` remembers which of the two was used last, and `controls.prompt` follows it.

## Part 180: A cursor in the menus (PR 289)

### PR 289 · `c1a1b41` · Move through the menus with a cursor

The title and pause screens have a cursor, moved with the arrow keys, the stick or the D-pad; Enter or A does what the marked line says, and B goes back. `Game.choices` lists the lines of each screen. The help pages turn both ways, and on a controller options moved from A to B.

## Part 181: Options with a cursor (PR 290)

### PR 290 · `abfa53c` · Change every option and the volume with a controller

The options have the same cursor as the other menus, and two lines for the volume, so a controller can change everything there; its texts no longer name keys of the keyboard. `Game.change_option` handles Left and Right.

## Part 182: Upgrades with arrows or mouse (PR 291)

### PR 291 · `e268fe7` · Choose upgrades with the arrow keys or the mouse

The three upgrades after a round have the cursor too, and every line of the menus can be clicked. `Game.point` ignores a click on the victory screen until the mouse was moved onto a line, because it could be a late swing.

## Part 183: Shapes on the map (PR 292)

### PR 292 · `e37531d` · Give everything on the map its own shape

On the map a boss is a square, a golden monster a diamond, one with a special power a triangle, and leaves and stars are crosses (`MiniMap.mark`), so nobody has to tell them apart by colour alone.

## Part 184: Outlines around monsters (PR 293)

### PR 293 · `5f8b594` · Offer outlines around monsters as an option

A seventh option draws a white line with a dark edge around every monster (`draw_outline` in `camera.py`). It is off at first; `options.EXTRAS` names such options.

## Part 185: Keys of your choice (PR 294)

### PR 294 · `5f43948` · Let the player choose the keys of the moves

From the options a page opens where attacking, dodging, the spells and the next weapon can get another key, which is saved. `controls.Held` looks up the chosen key, so the rest of the game still asks for the normal one, and `controls.FIXED` lists the keys that are refused.

## Part 186: Sounds at different pitches (PR 295)

### PR 295 · `e6f932c` · Vary the pitch of sounds that are heard often

Swings, spells and the sounds of monsters have a lower and a higher copy, made when a sound is loaded (`at_pitch` in `sound.py`), and `sound.play` never takes the same one twice in a row.

## Part 187: Finishing blows are felt (PR 296)

### PR 296 · `809ea81` · Let finishing blows be felt

When a finishing blow lands, a ring spreads from the monster and the picture shakes for five frames (`Level.show_blow`, `ring_frames`). The options for flashing and shaking switch these off.

## Part 188: A win is saved at once (PR 297)

### PR 297 · `da0547a` · Keep a won round when the game is closed before the upgrade

Closing the game on the victory screen, before choosing an upgrade, lost the round: it had to be played again, and its kills counted twice. `Level.keep_win` saves the win with its three offers, and continuing goes back to the same choice.

## Part 189: Goals during the round (PR 298)

### PR 298 · `55d66be` · Tell and save goals as soon as they are reached

A long-term goal reached in a round that was then left, such as finding a chest, was lost. `Level.look_at_goals` checks those that need no win once a second, saves them and tells it on the screen; `Level.leave` checks the rest.

## Part 190: A best score for each difficulty (PR 299)

### PR 299 · `d749010` · Keep a best score for each difficulty

All difficulties shared one best score, so a record on easy or normal could hardly be recognised after a game on expert. `highscore.submit` now keeps one for each, listed on the page with the best runs; older saves are filled in from the list of runs.

## Part 191: A bounty on one monster (PR 300)

### PR 300 · `bfb890f` · Offer a bounty in some rounds

In every fourth round, from the second on, one monster is marked and worth 1000 points more if it dies before any other. `Level.choose_bounty` picks it and `Level.settle_bounty` pays; a target, a ring on the map and a white arrow show where it is.

## Part 192: Barrels (PR 301)

### PR 301 · `e4914f2` · Place barrels that explode when struck

From round 2 on, five barrels stand in the open (`barrel.py`, `Level.place_barrels`). Swings, spells, flames, charging monsters and other explosions light them, and 1.2 seconds later they hurt everyone within 120 px.

## Part 193: The shrine (PR 302)

### PR 302 · `88376d6` · Add a shrine that trades health for damage

From round 2 on, a stone on the map (`shrine.py`) takes a quarter of full health when it is struck, and the player does 25% more damage until the end of the round (`Level.visit_shrine`). It refuses in a fight and when the player is too weak.

## Part 194: Challenges in a row (PR 303)

### PR 303 · `b131a5d` · Pay more for challenges met in a row

Each challenge met right after another is worth 500 points more, up to 3000 for the fourth (`Level.challenge_bonus`). The number in a row is saved with the round; missing a challenge starts again at 1500.

## Part 195: Where the points came from (PR 304)

### PR 304 · `e1209d8` · Show where the points of a round came from

The end of a round names the points from monsters, quick kills, the chest and a bounty (`Level.earned`), next to the bonuses it already listed.

## Part 196: Sixteen challenges (PR 305)

### PR 305 · `35afdc2` · Add four more challenges

`CHALLENGES` has four more: knock 5 monsters into scenery, never fall below 30% health, defeat 2 monsters with explosions or lightning, and win without the healing pool. They come after the others, so rounds 2 to 13 keep theirs.

## Part 197: Twenty-five goals (PR 306)

### PR 306 · `411ae46` · Add five goals about bounties, explosions and challenges

`GOALS` has five more: win a bounty, defeat 3 monsters with one explosion, dodge through 10 attacks in a round, win after using the shrine, and meet 4 challenges in a row. The rows of the page are 21 px apart instead of 26.

## Part 198: Changing weapon during a swing (PR 307)

### PR 307 · `738719f` · Notice a weapon change asked for during a swing

A short tap on Q during a swing or dodge was lost; `Player.input` now remembers it, and the weapon changes right after.

## Part 199: Waves along walls (PR 308)

### PR 308 · `ec1d785` · Let the sword's wave fly along walls

The wave of the sword vanished at once when the player stood beside a wall, because scenery stopped its whole picture; `Wave.body` in `magic.py` is now the smaller part that scenery stops.

## Part 200: A wave counts as its swing (PR 309)

### PR 309 · `5a4f4e2` · Count a wave that hits as the finishing blow

When only the wave of a sword's finishing blow hit something, the blow did not count and the next swings were finishing blows too; `Level.spell_hits` now counts it as landed.

## Part 201: Burning is no surprise (PR 310)

### PR 310 · `a738dd4` · Do not count burning as surprising a monster

Each time fire hurt a monster that had lost sight of the player, it did double damage and counted as a surprise; `Level.hit_enemy` now leaves out fire, and also blows against scenery.

## Part 202: Both weapons stay (PR 311)

### PR 311 · `99efc9f` · Keep both weapons from round to round

The weapon used before was forgotten after each round, so X did nothing, and so was one chosen during the last swing; `Player.gear` now keeps both, also in the save file.

## Part 203: Turning a swing (PR 312)

### PR 312 · `ac2dade` · Turn a swing that has just begun

Another direction pressed in the first 100 ms of a swing still turns it, if it has not hit yet; see `Player.turn_swing` and `TURN_TIME`.

## Part 204: A finishing blow for each weapon (PR 313)

### PR 313 · `a75159d` · Give every weapon its own finishing blow

The finishing blow of the lance now reaches 100 px further (`Weapon.lengthen`), the rapier's hits twice (`Level.hit_again`) and the sai's gives 5 more energy; the axe's no longer shortens a longer stun.

## Part 205: Frost against flames (PR 314)

### PR 314 · `230dbfc` · Let frost put out the flames of monsters

Frost now also puts out the flames of monsters flying within its range, in `Level.frost_hits`.

## Part 206: Thunder jumps from slowed monsters (PR 315)

### PR 315 · `70df3b0` · Let thunder jump from slowed monsters

Thunder now jumps from a monster slowed by frost to others within 160 px of it, and on from there if they are slowed too; `Level.thunder_hits` finds them and `Bolt` in `particles.py` draws the lightning.

## Part 207: Fire that goes through, and dodges that hurt (PR 316)

### PR 316 · `f5f9d94` · Add two upgrades that change how you play

Two new upgrades: `pierce` lets fireballs go through one more monster, and `dodge_hit` makes a dodge hurt every monster it goes through (`Level.dodge_hits`). The scripted player knows them as p and a.

## Part 208: A locked save file is not emptied (PR 317)

### PR 317 · `4f59985` · Keep the save file when it cannot be read for a moment

`_write` in `highscore.py` no longer replaces a save file that is there but cannot be opened, for example while a virus scanner holds it; before, that lost the best runs, goals and saved round. Reading tries three times.

## Part 209: A damaged saved round no longer stops the start (PR 318)

### PR 318 · `cf71309` · Refuse a saved round with impossibly large numbers

`load_progress` in `highscore.py` refuses numbers above `MOST_SAVED`. A whole number of hundreds of digits stopped the game at its start with an OverflowError, and 1e308 did so at the first hit.

## Part 210: The weapon stays when a round starts again (PR 319)

### PR 319 · `10286dc` · Switch weapons only when asked to

A new `Player` remembers that RB is still down, so starting a round again with a controller no longer changes the weapon. `Game.handle_event` ignores a mouse wheel that is only moved sideways.

## Part 211: The guide matches the game (PR 320)

### PR 320 · `f0a0e7a` · Correct what the guide says about upgrades and bosses

Statements in `docs/GAMEPLAY.md` were compared with the code. The effects of three upgrades, the pace of furious bosses, the preview of fog, the difficulty factor on bonuses and what can be dodged were wrong or incomplete; `DocumentedEffects` checks most of them from now on.

## Part 212: Quick pictures no longer replace each other (PR 321)

### PR 321 · `e5dde2b` · Keep every picture taken within one second

`take_picture` in `main.py` adds a number to the name when there is already a picture of the same second; before, the second one replaced the first although both were reported as saved.

## Part 213: The scripted player knows more moves (PR 322)

### PR 322 · `86d1309` · Let the scripted player use frost, the pool and avoid circles

The player of `tools/playtest.py` walks out of yellow circles, and when it is badly hurt it slows groups with frost and goes to the healing pool; `--simple` plays as before.

## Part 214: The scripted player compares two versions (PR 323)

### PR 323 · `364c57d` · Compare two versions of the game with the same scripted games

`tools/playtest.py --against main` plays the same games with the files of another commit or branch, and shows the wins of both and how many games went exactly the same way. The project folder is left alone.

## Part 215: Hits from far away (PR 324)

### PR 324 · `e525317` · Let monsters remember who hit them from afar

A monster hit from beyond the distance at which it gives up forgot the player at once, so in fog every fireball did double damage as a surprise. `Enemy.notice` now keeps it alert for `HURT_MEMORY` after a hit.

## Part 216: Charges that hit at an angle (PR 325)

### PR 325 · `d200199` · Stun raccoons that charge into scenery at an angle

A charging raccoon that met a wall at 45 degrees slid along it and ran on. `Enemy.update` now looks at how far it gets in the direction of its charge (`CHARGE_BLOCKED`), so only a grazing hit does not stun it.

## Part 217: Frost and charges (PR 326)

### PR 326 · `4b2676b` · Let frost slow a charging raccoon

A raccoon slowed by frost still charged at full speed. `Enemy.update` now applies `FROST_PACE` to a charge as well.

## Part 218: Helpers in the last hunt (PR 327)

### PR 327 · `6413299` · Let a giant's helpers join the last hunt

The small ones of a giant bamboo monster kept the last three monsters from coming, and those it brought during the hunt lost the player and had to be searched for. `Level.send_the_last` no longer counts them, and `bring_helpers` lets them hunt.

## Part 219: After the death of a giant (PR 328)

### PR 328 · `3af1888` · End a giant's ink and flames when it dies

Ink circles and flames of a giant that had just died still hurt the player, right after the reward of full health. `Level.end_attacks_of` now removes them in a puff of smoke.

## Part 220: Bosses rest after big attacks (PR 329)

### PR 329 · `7c7f3af` · Let bosses catch their breath after a big attack

A boss stands still for `BOSS_REST` after a charge, a volley, ink or calling helpers, with a puff of breath above it. `Enemy.tire` starts the rest; a furious boss recovers sooner.

## Part 221: The giant spirit's ring of flames (PR 330)

### PR 330 · `78a164d` · Give the giant spirit a ring of flames

Every third throw of a giant spirit is a ring of ten flames with a gap at the player (`Enemy.volley`, `RING_GAP`). It glows yellow instead of red before it.

## Part 222: Spirits on the move (PR 331)

### PR 331 · `80c45e9` · Let spirits walk around the player while they wait

Between throws spirits stood still, and one that backed into scenery stayed pinned there. `Enemy.sidestep` lets them walk slowly around the player and `back_away` takes them along obstacles.

## Part 223: Healing monsters stay behind (PR 332)

### PR 332 · `1ede21b` · Keep healing monsters behind the others

Healing bamboo monsters walked into the fight like any other. `Level.guard_healers` finds those with a fighting monster beside them, and `Enemy.think` keeps these `HEALER_DISTANCE` away from the player without attacking.

## Part 224: Bamboo monsters fetch help (PR 333)

### PR 333 · `7ff9568` · Let a badly hurt bamboo monster fetch help

A bamboo monster that is badly hurt and fights alone cries for help and runs to another in sight, once. `Level.send_for_help` picks whom it runs to, and `Enemy.flee` calls the other on arrival.

## Part 225: News on a dark band (PR 334)

### PR 334 · `2195257` · Put the news in the middle of the screen on a dark band

`UI.announce` draws a dark band behind its words, which fades with them. White letters were hard to read on flowers and snow.

## Part 226: A fifth help page (PR 335)

### PR 335 · `0776bff` · Explain barrels, shrines, bounties and special blows in the help

The help has a fifth page with pictures of the barrel, the shrine, the hidden chest and the mark of a bounty, and four lines about fighting (`THING_TIPS` and `FIGHT_TIPS` in `settings.py`).

## Part 227: `level.py` in three parts (PR 336)

### PR 336 · `94d7d7f` · Split the level into the world, combat and the end of a round

`level.py` had grown past 1000 lines. Combat is now in `combat.py` and the end of a round in `ending.py`, as two parts of `Level`. The methods themselves are unchanged.

## Part 228: A takes the marked upgrade (PR 337)

### PR 337 · `a2197b5` · Let A always take the marked upgrade on a controller

On a controller the cursor of the victory screen starts at the second upgrade, and A always takes the marked one (`chosen` in `code/main.py`); before, the first was marked while A took the second. The line under the choices says so.

## Part 229: No swing from a menu (PR 338)

### PR 338 · `fb83886` · Keep the button that chose a menu line from swinging the weapon

A button still down from a menu does nothing in the game until it is let go (`Player.ignore_held`), so continuing, starting or choosing an upgrade with A or a click no longer swings the weapon. The first click after using a controller is no longer lost, either (`Game.handle_event`).

## Part 230: Best runs in columns (PR 339)

### PR 339 · `0a91ecf` · Line up the columns of the best runs

`UI.scores` fills up scores, rounds and difficulties with spaces, so that the rows of the best runs line up instead of being centred one by one.

## Part 231: Large hints and news (PR 340)

### PR 340 · `afcc91b` · Add an option for large hints and news

Option 8, "Large hints and news", draws hints, news and short messages with 28 px letters (`UI.news_font`); what is too wide takes two lines. A hint about the shrine now stands above the bar of a boss (`UI.hint`), which it used to cover.

## Part 232: Moves that recharge (PR 341)

### PR 341 · `546cca4` · Show how far each move has recharged

The names under the bars turn white from left to right while a dodge or spell recharges (`Player.recharged`), and are gold for a moment once it works again (`UI.move_name`).

## Part 233: Barrels and words on the large map (PR 342)

### PR 342 · `46a3e19` · Show barrels on the large map and explain its marks

The large map shows the barrels, and `MiniMap.explain` lists beside it what the marks on it mean, leaving out those that are not there; both use the new table `MARKS`. The small map stays as it was.

## Part 234: Arrows at night and in fog (PR 343)

### PR 343 · `d0fdd48` · Point to monsters that darkness or fog hides

At night and in fog, monsters and the spring in the dark part of the screen counted as visible, so no arrow pointed to them. `Level.in_sight` now takes the light and the fog into account.

## Part 235: Stopped charges (PR 344)

### PR 344 · `788665e` · Let only a charge that runs light barrels

A raccoon stopped while it prepared to charge still lit a barrel beside it 0.7 seconds later. `Level.strike_barrels` now looks at when a raccoon last began to run.

## Part 236: Rustling grass (PR 345)

### PR 345 · `40e1caf` · Hide a leaf or star in grass that rustles

Three pieces of grass per round now rustle and hide a healing leaf, a blue star and an orange star (`Level.choose_rustling`). In the first round one is near the start, and a hint explains it.

## Part 237: What is new in a round (PR 346)

### PR 346 · `2b6660f` · Explain what a round brings for the first time

The news at the start of a round explain barrels, the shrine, golden monsters and each special power in the first round that has them (`first_times`), and stay longer the more lines there are. The preview under the upgrades names them too, and bounties.

## Part 238: Monsters lose heart (PR 347)

### PR 347 · `af5368b` · Let small monsters run when a raccoon or boss falls

When a raccoon or a boss falls, the smaller monsters fighting within 280 px of it break off their attacks and run for two seconds (`Level.scare_others`).

## Part 239: Falling stars (PR 348)

### PR 348 · `fc6d5dc` · Let stars fall in rounds that have nothing of their own

Rounds with no weather, boss or bounty, such as 11, 13 and 17, now have falling stars (`has_falling_stars`). A blue, orange or purple star comes down near the player every 7 to 11 seconds and fades after 12.

## Part 240: Times an upgrade was chosen (PR 349)

### PR 349 · `4364af1` · Tell how often an offered upgrade was chosen

An offered upgrade that you have already taken tells how many of its five times are used, such as "chosen 2 of 5 times" (`describe_offer`).

## Part 241: The whole game in one line (PR 350)

### PR 350 · `08e296a` · Sum up the whole game when it ends

After dying in round 2 or later, the end screen tells how many rounds were won, monsters defeated and minutes played since round 1 (`whole_game`). The numbers are kept in the saved round.

## Part 242: A slower game (PR 351)

### PR 351 · `85d6527` · Add an option for a slower game

Option 9, "Slower game", runs everything at 75% of its speed: fewer frames per second, and a game clock that runs slower to match (`gameclock.set_speed`).

## Part 243: Outlines leave the monster as it is (PR 352)

### PR 352 · `217f49e` · Keep monsters see-through inside their outline

`draw_outline` was white behind the whole monster, so with outlines on, one that was hit flashed white instead of turning pale; now only the line is left. Pale, frosted and glowing copies share the outline of their original (`Enemy.shape`), which is drawn once instead of in every frame.

## Part 244: Both Shift keys (PR 353)

### PR 353 · `9095019` · Let both Shift keys work for whichever move is put on Shift

A move put on the right Shift key did nothing when that key was pressed, since `change_key` stores the left one; `Held` now takes both for the same key, whichever move they belong to.

## Part 245: Barrels that do not blink (PR 354)

### PR 354 · `d29f74c` · Stop lit barrels from blinking when flashing is off

A lit barrel blinked four times a second even with the option "Flashing" off. `Barrel.update` now shows it glowing steadily then.

## Part 246: Quicker nights with fires (PR 355)

### PR 355 · `c4a5e64` · Draw nights with fires on one sheet that is kept

`UI.night` copied 3.7 MB of darkness into a new picture in every frame in which something burns; it now uses the same one again (`night_sheet`), which takes 0.9 ms instead of 1.5. The picture is the same to the pixel.

## Part 247: Quicker tests and menus (PR 356)

### PR 356 · `32fc101` · Paint only what is looked at in tests, and dim menus with one sheet

`GameTest.frames` runs all the drawing code but paints only the last picture, so the tests take less time. The pause screen, help and goals dim the picture with a sheet that is kept (`draw_light`) instead of a new one in each frame.

## Merge commits

| PR | Merge commit |
| --- | --- |
| 1 | `e47f035` |
| 2 | `a8142ca` |
| 3 | `09f7fa5` |
| 4 | `3f49d06` |
| 5 | `378e602` |
| 6 | `3c9b914` |
| 7 | `171ae6e` |
| 8 | `657ee7e` |
| 9 | `7d195aa` |
| 10 | `00a7ab0` |
| 11 | `9152e2e` |
| 12 | `2b8fe02` |
| 13 | `b8c1504` |
| 14 | `25ef393` |
| 15 | `e3677b7` |
| 16 | `0d55751` |
| 17 | `38d8c98` |
| 18 | `a36bbc3` |
| 19 | `4f2aee0` |
| 20 | `e9b9dc2` |
| 21 | `659db63` |
| 22 | `33ca4b9` |
| 23 | `35785d5` |
| 24 | `88754a3` |
| 25 | `986c753` |
| 26 | `83bfcff` |
