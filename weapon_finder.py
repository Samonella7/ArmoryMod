import os
import sys
import glob
import re

from pathlib import Path

# attacks like "claws" that are not valid weapons, ignored by the mod. 
# List known ones here so this script can flag only new attacks:
ignored_attacks = {
    # core:
    'sting', 'tail', 'naia touch', 'horn', 'slam', 'trample', 'touch', 'bite', 'crush', 'faerie touch', 'claws', 
    'beak', 'fangs', 'pommel strike', 'ram', 'ink', 'kelp', 'fire breath', 'fist', 'tentacle', 'falcon', 'fire', 'wail', 'kick',
    'archers', 'catapult', 'ballistae', 'lost souls', 'firearchers', 'grapple', 'fire bash',

    # mainline campaigns:
    'corpse launch'
    'unarmed','strike', # short for 'speed strike' in Eastern Invasion, a fast sword slash. very problematic...
    'blood kiss', 'sap',
    'gaze', 'spit',
    'twister', 'sand storm',
    'boarders','onager','polybolos','feathers','breath','squall','whirlwind',
}
# most units have one or more "attacks" that are recognized as a "weapon." Any unit that has any 
# weapon is "recognized" by ArmoryMod and is allowed to use any weapon.
# Among weaponless units, some are "exceptions" which the mod recognizes and allows to use weaons anyway.
# All other units are too dumb for weapons. list them here, so this script can flag
# new units not yet considered as potential "exceptions":
ignored_units = {
    # core: 
    'Firebomb Ant', 'Blood Bat', 'Firebane Ant', 'Vampire Bat', 'Sea Serpent', 'Giant Scorpion', 'Gryphon', 'Fire Ant Egg',
    'Falcon', 'Swamp Lizard', 'Raven', 'Mudcrawler', 'Piglet', 'Fire Ant', 'Wolf', 'Shadow Jumping Spider', 'Horned Scarab', 
    'Cuttle Fish', 'Elder Wose', 'Fog Clearer', 'Boat', 'White Horse', 'Giant Scorpling', 'Transport Galleon', 'Nibbler',
    'Water Serpent', 'Cave Bear', 'Giant Ant', 'Woodland Boar', 'Bay Horse', 'Fire Wraith', 'Frost Stoat', 'Giant Spider', 
    'Wose', 'Direwolf', 'Fire Dragon', 'Dread Bat', 'Canoe', 'Great Horse', 'Fire Guardian', 'Black Horse', 'Giant Ant Queen', 
    'Skeletal Dragon', 'Rock Scorpion', 'Dragonfly', 'Wose Sapling', 'Giant Mudcrawler', 'Tentacle of the Deep', 'Elder Falcon', 
    'Roc', 'Dark Horse', 'Fire Ant Queen', 'Soldier Ant', 'Great Wolf', 'Ancient Wose', 'Grand Dragonfly', 'Sand Scamperer', 
    'Giant Ant Egg', 'Sand Scuttler', 'Dragonfly Naiad', 'Icemonax', 'Wild Wyvern', 'Great Icemonax', 'Galleon', 'Kraken', 
    'Pirate Galleon', 'Giant Rat', 
    'Orcish Rigship', 'Elvish Cutter', 'Elvish Sloop', 'Coastal Raider', 'Pirate Carrack','Orcish Battle Barge', 'Derelict', 
    'Fireship', 'Merchant Carrack', 'Orcish Barge', 'Skiff', 'Iron Raider', 'Orcish Warship', 'Raft', 'Fire Wisp',
    'Forest Lion', 'Redtail Cat', 'Jumpcat',

    # mainline campaigns. many of these have valid weapons, but this script misses them because of [base_unit]s or macros
    'Dark Shape',
    'Ghast DiD', 'MalinDarkMage', 'Eidolon', 'Ghast Necron', 'Mal Keshar', 'Spectral Servant', 'Phantom', 'MalinNecromancer', 'Ghoul DiD', 'Necrophage DiD', 'Malin Keshar', 'Necrophage Necron',
    'Dacyn L2', 'Dacyn L3', 'Gate', 'Egg Sac', 'Ant Queen', 'ei_dummy_unit',
    'Shackled Mage', 'Warrior Prince', 'Bound Princess', 'Prince', 'Fighter', 'Sleeping Gryphon', 'Injured Lieutenant','Elite "+{BASE_UNIT}','Granite Golem','Cave Wall','Captain','Quintain','Gryphlet','Sleeping_Fighter','Caravan',
    'Commander','Lord',
    'Highwayman_Peasant', 'Outlaw_Peasant', 'Fugitive_Peasant', 'Poacher_Peasant', 'Thug_Peasant', 'Bandit_Peasant', 'Trapper_Peasant', 'Footpad_Peasant', 'Huntsman_Peasant',
    'Fishing Boat Desolation', 'Pirate Skiff', 'Fishing Boat', 'Pirate Flagship', 'Cage',
    'Red Wyrmlet', 'Snow Golem', 'Cave Wyrm', 'SOF Fire Dragon', 'Red Wyrm', 'Snow Imp', 'Cave Wyrmlet',
    'SotA Walking Corpse_Wolf', 'SotA Soulless_Gryphon', 'SotA Soulless_Rat', 'SotA Soulless_Wolf', 'SotA Soulless_Spider', 'SotA Walking Corpse_Dummy', 'SotA Walking Corpse_Rat', 'SotA Blood Bat', 'Bone Bird', 'SotA Dread Bat', 'SotA Lich', 'SotA Dark Adept', 'SotA Flying Corpse_Gryphon', 'Dummy', 'SotA Flying Corpse_Bat', 'SotA Walking Corpse_Spider', 'SotA Ruffian', 'Sacrifice', 'SotA Vampire Bat', 'SotA Dark Sorcerer', 'SotA Soulless_Bat', 'SotA Walking Corpse_Wose', 'SotA Soulless_Wose', 'SotA Skeleton',
    'Silverback', 'Giant Crab', 'Beacon', 'Frost Stoat Poly', 'Cave Bear Poly', 'Eyestalk', 'Cave Entrance',
    'Grounded Gryphon',
    'Warrior King', 'Familiar',
    'Trapdoor', 'Statue',
    'Small Mudcrawler','ESpectre','EWraith','Naga Guardian', 'Naga Sentinel','Naga Warden','Cave Spider','Quenoth Scout{SUFFIX_NUMBER}','Quenoth Mystic{SUFFIX_NUMBER}','Quenoth Fighter{SUFFIX_NUMBER}','Tauroch Rider{SUFFIX_NUMBER}','Central Body2','Central Body1','Dark Assassin Cloaked','Tauroch','Wandering Scarab','Fire Guardian2', 'Fire Guardian3','Quenoth Dustbok', 'Dust Devil','Crab Man','Haunt','Divine Incarnation',
    'Caravel', 'Outrigger','Stymphalian','Wyrm',
}

script_dir = Path(__file__).resolve().parent
VARIABLE_PREP_FILENAME = os.path.join(script_dir, "utils/variable_preparation.cfg")

# to be filled in at runtime by load_ArmoryMod():
# attacks listed in ArmoryMod as valid weapons:
known_weapons = set()
# units listed in ArmoryMod as allowed to use weapons despite not starting with any:
unit_exceptions = set()

def load_ArmoryMod():
    global known_weapons, unit_exceptions

    with open(VARIABLE_PREP_FILENAME, 'r') as f:
        text = f.read()

        # get unit exceptions first
        pattern = re.compile(r'#define UNIT_EXCEPTIONS\n(.*)\n')
        matches = re.findall(pattern, text)
        if len(matches) != 1:
            printf('Error: found multiple UNIT_EXCEPTIONS definitions in ArmoryMod')
            exit()
        for unit in matches[0].split(','):
            if unit == '' or unit == '#enddef':
                continue
            unit_exceptions.add(unit)
        
        # now get attacks
        pattern = re.compile(r'#define [a-zA-Z0-9_]*_NAMES\n(.*)\n')
        matches = re.findall(pattern, text)
        for match in matches:
            for attack in match.split(','):
                if attack == '' or '#enddef' in attack:
                    continue
                known_weapons.add(attack)

# looks for [attack] tags. returns:
#  - a list of unhandled attacks (empty if none)
#  - a boolean indicating whether any valid weapon attacks were found
def look_for_attacks(wml, filepath):
    pattern = re.compile(r'\[attack\]\n((?:.|\n)*?)\[/attack\]')
    matches = re.findall(pattern, wml)

    pattern = re.compile(r'\[effect\]\n((?:.(?!\[/effect\])|\n)*?apply_to=new_attack(?:.|\n)*?)\[/effect\]')
    more_matches = re.findall(pattern, wml)
    matches.extend(more_matches)
    
    flagged_attacks = []
    found_weapon = False

    for attack_wml in matches:
        # to find attack name, get amount of whitespace on first line. name must be on a line with the same amount
        whitespace = re.match(r'[ \t]*', attack_wml).group()
        pattern = re.compile(r'^' + whitespace + r'name=(.*)', flags=re.MULTILINE)
        name_matches = re.findall(pattern, attack_wml)
        if len(name_matches) == 0:
            # an attack with no name is likely a derived unit overriding stats of its [base_unit]
            continue
        if len(name_matches) > 1:
            print('Error: ' + filepath + ' contains an [attack] with multiple name attributes')
            continue
        name = strip_optional_wml_syntax(name_matches[0])
        if name in known_weapons:
            found_weapon = True
            continue
        elif name in ignored_attacks:
            continue
        flagged_attacks.append(name)

    return flagged_attacks, found_weapon

def strip_optional_wml_syntax(string):
    string = string.split('#')[0]
    return string.strip(' _"')

# looks through the given unit definition for things unhandled by ArmoryMod (and not listed to be ignored).
# returns:
#  - a list of unhandled attacks (empty if none)
#  - a string of the unit id, but only if the unit is unhandled. empty string otherwise
# yeah i know those return values are waaaay too convoluted lol. too bad
def check_unit(unit_wml, filepath):
    # to find unit id, get amount of whitespace on first line. id must be on a line with the same amount
    whitespace = re.match(r'[ \t]*', unit_wml).group()
    pattern = re.compile(r'^' + whitespace + r'id=(.*)', flags=re.MULTILINE)
    matches = re.findall(pattern, unit_wml)
    if len(matches) == 0:
        print('Error: ' + filepath + ' contains a [unit_type] with no id attribute')
        return [], ''
    if len(matches) > 1:
        print('Error: ' + filepath + ' contains a [unit_type] with multiple id attributes')
        return [], ''
    
    unit_id = strip_optional_wml_syntax(matches[0])
    if unit_id in ignored_units or unit_id in unit_exceptions:
        return [], ''
    
    flagged_attacks, found_weapon = look_for_attacks(unit_wml, filepath)

    return flagged_attacks, '' if found_weapon else unit_id
    

# Recursively search directory to find all unit_type definitions. search them for attacks. Returns:
#  - a list of all attacks found which are neither recognized by ArmoryMod nor "ignored"
#  - a list of all units which are neither recognized by ArmoryMod nor "ignored"
#       ("unit recognized by armorymod" means either it has valid weapons or listed as an "exception" that can use weapons anyway)
def search_directory(directory_path):
    # first load info from ArmoryMod so we know new stuff when we see it:
    load_ArmoryMod()

    # then search the given directory for new stuff:
    flagged_attacks = set()
    flagged_units = set()

    all_files = glob.glob(directory_path + '/**/*.cfg', recursive=True)
    pattern = re.compile(r'\[unit_type\]\n((?:.|\n)*?)\[/unit_type\]')
    for filepath in all_files:
        with open(filepath, 'r') as f:
            text = f.read()

            # if there are any [unit_type]s, search those first:
            for unit_wml in re.findall(pattern, text):
                unhandled_attacks, unhandled_unit_id = check_unit(unit_wml, filepath)
                
                if unhandled_unit_id != '':
                    flagged_units.add(unhandled_unit_id)
                for attack in unhandled_attacks:
                    if attack not in flagged_attacks:
                        flagged_attacks.add(attack)
            
            # then look for any separate [attack]s, that might be added by an event or something:
            text = re.sub(pattern, '', text)
            unhandled_attacks, _ = look_for_attacks(text, filepath)
            for attack in unhandled_attacks:
                if attack not in flagged_attacks:
                    flagged_attacks.add(attack)

    
    if len(flagged_attacks) > 0:
        print('Unhandled attacks:')
        print(flagged_attacks)
        print()
        print()
    else:
        print('No new attacks!')
    
    if len(flagged_units) > 0:
        print('Unhandled units:')
        print(flagged_units)
    else:
        print('No new units!')

def main():
    if len(sys.argv) != 2:
        print('weapon_finder: a tool for searching wesnoth unit files for attacks not yet supported by ArmoryMod')
        print('Usage: python weapon_finder.py parent/directory/for/search')
        #python3 ./weapon_finder.py /mnt/c/Program\ Files\ \(x86\)/Steam/steamapps/common/wesnoth/data/core/units/bats/ 
        exit()

    search_directory(sys.argv[1])

if __name__ == '__main__':
    main()
