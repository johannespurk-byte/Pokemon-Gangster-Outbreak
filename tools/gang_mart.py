#!/usr/bin/env python3
"""Gangster Outbreak: writes data/scripts/gang_mart.inc, the stock of every Kanto / Sevii mart (vending
machines) for each gang rank. A rank is one Gym Badge; better goods replace the old ones instead of piling up.

Usage: python3 tools/gang_mart.py
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

X_ITEMS = 'X_ATTACK X_DEFENSE X_SPEED X_SP_ATK X_SP_DEF X_ACCURACY DIRE_HIT GUARD_SPEC'
# evolution items, a few more with every rank; KINGPIN sells all of them
EVO = [
    '',                                                                         # RECRUIT
    'FIRE_STONE WATER_STONE THUNDER_STONE LEAF_STONE MOON_STONE',               # PROSPECT
    'SUN_STONE OVAL_STONE LINKING_CORD KINGS_ROCK METAL_COAT',                  # RUNNER
    'SHINY_STONE DUSK_STONE DAWN_STONE ICE_STONE UPGRADE DRAGON_SCALE DEEP_SEA_TOOTH DEEP_SEA_SCALE',  # SOLDIER
    'DUBIOUS_DISC PROTECTOR ELECTIRIZER MAGMARIZER REAPER_CLOTH RAZOR_CLAW RAZOR_FANG PRISM_SCALE',    # ENFORCER
    'SACHET WHIPPED_DREAM SWEET_APPLE TART_APPLE CRACKED_POT CHIPPED_POT STRAWBERRY_SWEET LOVE_SWEET '
    'BERRY_SWEET CLOVER_SWEET FLOWER_SWEET STAR_SWEET RIBBON_SWEET',            # HITMAN
    'GALARICA_CUFF GALARICA_WREATH BLACK_AUGURITE PEAT_BLOCK AUSPICIOUS_ARMOR MALICIOUS_ARMOR',        # CAPO
    'SYRUPY_APPLE METAL_ALLOY UNREMARKABLE_TEACUP MASTERPIECE_TEACUP',          # UNDERBOSS
    'SCROLL_OF_DARKNESS SCROLL_OF_WATERS',                                      # KINGPIN
]


# mega stones (the MEGA RING comes with badge 2), a few more with every rank; the legendary ones stay in the casino
MEGA = [
    '',                                                                         # RECRUIT
    '',                                                                         # PROSPECT
    'VENUSAURITE CHARIZARDITE_X CHARIZARDITE_Y BLASTOISINITE PIDGEOTITE',       # RUNNER
    'BEEDRILLITE ALAKAZITE GENGARITE GYARADOSITE AERODACTYLITE',                # SOLDIER
    'KANGASKHANITE PINSIRITE SLOWBRONITE AMPHAROSITE SCIZORITE',                # ENFORCER
    'HERACRONITE TYRANITARITE STEELIXITE HOUNDOOMINITE SCEPTILITE BLAZIKENITE SWAMPERTITE',  # HITMAN
    'GARDEVOIRITE MAWILITE AGGRONITE MANECTITE SALAMENCITE METAGROSSITE',       # CAPO
    'GARCHOMPITE LUCARIONITE LOPUNNITE ABOMASITE GALLADITE',                    # UNDERBOSS
    'CLEFABLITE DRAGONINITE GRENINJITE EXCADRITE RAICHUNITE_X RAICHUNITE_Y',    # KINGPIN
]


# Z-crystals (the Z-POWER RING comes with badge 4 together with the NORMAL/FIRE/WATER/ELECTRIC/GRASS ones)
ZCRYSTALS = [
    '', '', '', '',                                                             # RECRUIT - SOLDIER
    'ICIUM_Z FIGHTINIUM_Z FLYINIUM_Z BUGINIUM_Z',                               # ENFORCER
    'POISONIUM_Z GROUNDIUM_Z ROCKIUM_Z PSYCHIUM_Z PIKANIUM_Z EEVIUM_Z',         # HITMAN
    'GHOSTIUM_Z DARKINIUM_Z STEELIUM_Z FAIRIUM_Z SNORLIUM_Z ALORAICHIUM_Z',     # CAPO
    'DRAGONIUM_Z DECIDIUM_Z INCINIUM_Z PRIMARIUM_Z LYCANIUM_Z MIMIKIUM_Z '
    'KOMMONIUM_Z PIKASHUNIUM_Z',                                                # UNDERBOSS
    'MEWNIUM_Z TAPUNIUM_Z SOLGANIUM_Z LUNALIUM_Z MARSHADIUM_Z ULTRANECROZIUM_Z',  # KINGPIN
]


def evo_items(rank):
    return ' '.join(x for x in EVO[:rank + 1] + MEGA[:rank + 1] + ZCRYSTALS[:rank + 1] if x)


HELD_1 = 'LEFTOVERS EXPERT_BELT ROCKY_HELMET'
HELD_2 = HELD_1 + ' LIFE_ORB FOCUS_SASH ASSAULT_VEST EVIOLITE'
VITAMINS = 'HP_UP PROTEIN IRON CALCIUM ZINC CARBOS'
STATUS = 'ANTIDOTE PARALYZE_HEAL AWAKENING BURN_HEAL ICE_HEAL'

# badges -> (rank name, stock)
RANKS = [
    ('RECRUIT', 'POKE_BALL POTION ' + STATUS + ' REPEL'),
    ('PROSPECT', 'POKE_BALL GREAT_BALL POTION SUPER_POTION ' + STATUS + ' REPEL X_ATTACK X_DEFENSE'),
    ('RUNNER', 'POKE_BALL GREAT_BALL NET_BALL NEST_BALL SUPER_POTION FULL_HEAL REVIVE SUPER_REPEL ' + X_ITEMS),
    ('SOLDIER', 'GREAT_BALL ULTRA_BALL NET_BALL NEST_BALL DUSK_BALL QUICK_BALL SUPER_POTION HYPER_POTION FULL_HEAL '
                'REVIVE SUPER_REPEL ' + X_ITEMS),
    ('ENFORCER', 'GREAT_BALL ULTRA_BALL NET_BALL NEST_BALL DUSK_BALL QUICK_BALL TIMER_BALL REPEAT_BALL HYPER_POTION '
                 'FULL_HEAL REVIVE ETHER MAX_REPEL ' + X_ITEMS),
    ('HITMAN', 'ULTRA_BALL QUICK_BALL DUSK_BALL TIMER_BALL REPEAT_BALL NET_BALL HYPER_POTION MAX_POTION FULL_HEAL '
               'REVIVE ETHER ELIXIR MAX_REPEL ' + X_ITEMS + ' ' + HELD_1),
    ('CAPO', 'ULTRA_BALL QUICK_BALL DUSK_BALL TIMER_BALL REPEAT_BALL LUXURY_BALL MAX_POTION FULL_RESTORE FULL_HEAL '
             'REVIVE MAX_REVIVE MAX_ETHER ELIXIR MAX_REPEL ' + X_ITEMS + ' ' + HELD_2),
    ('UNDERBOSS', 'ULTRA_BALL QUICK_BALL DUSK_BALL TIMER_BALL REPEAT_BALL LUXURY_BALL MAX_POTION FULL_RESTORE '
                  'FULL_HEAL MAX_REVIVE MAX_ETHER MAX_ELIXIR MAX_REPEL ' + X_ITEMS + ' '
                  + HELD_2 + ' CHOICE_BAND CHOICE_SPECS CHOICE_SCARF ' + VITAMINS + ' PP_UP'),
    ('KINGPIN', 'ULTRA_BALL QUICK_BALL DUSK_BALL TIMER_BALL REPEAT_BALL LUXURY_BALL FULL_RESTORE MAX_POTION '
                'FULL_HEAL MAX_REVIVE MAX_ELIXIR MAX_REPEL ' + X_ITEMS + ' ' + HELD_2
                + ' CHOICE_BAND CHOICE_SPECS CHOICE_SCARF ' + VITAMINS + ' PP_UP PP_MAX RARE_CANDY ABILITY_CAPSULE BOTTLE_CAP'),
]


def main():
    items = set(re.findall(r'\b(ITEM_\w+)\b', open(os.path.join(ROOT, 'include/constants/items.h')).read()))
    out = ['@ Gangster Outbreak: one shared stock for all Kanto and Sevii marts (vending machines), one list per gang',
           '@ rank (= Gym Badges). Generated by tools/gang_mart.py - edit the lists there.', '',
           'EventScript_GangMart::', '\tspecial GangItems_CountBadges']
    for n in range(len(RANKS)):
        out.append('\tgoto_if_eq VAR_RESULT, %d, EventScript_GangMart%d' % (n, n))
    out += ['\tgoto EventScript_GangMart%d' % (len(RANKS) - 1), '']
    for n, (rank, stock) in enumerate(RANKS):
        names = (stock + ' ' + evo_items(n)).split()
        assert len(names) == len(set(names)), '%s: duplicate items' % rank
        for name in names:
            assert 'ITEM_' + name in items, 'unknown item ' + name
        out += ['EventScript_GangMart%d::' % n, '\tpokemart GangMart_Items%d' % n, '\treturn', '',
                '\t.align 2', 'GangMart_Items%d: @ %s, %d items' % (n, rank, len(names))]
        out += ['\t.2byte ITEM_%s' % name for name in names]
        out += ['\tpokemartlistend', '']
    open(os.path.join(ROOT, 'data/scripts/gang_mart.inc'), 'w').write('\n'.join(out))
    print('\n'.join('%-10s %2d items' % (r, len((s + ' ' + evo_items(n)).split())) for n, (r, s) in enumerate(RANKS)))


if __name__ == '__main__':
    main()
