// The English text of every description we change, set for everyone at module load.
// Only change one that says something our scripts make wrong, and change
// inc_tlk_*.nss with it: docs/systems/spells-and-combat.md#descriptions
void main()
{
// stealth
   SetTlkOverride(40067, "While in Stealth mode, your character is nearly undetectable. Creatures will roll Listen and Spot checks versus your Move Silently and Hide skills. If you fail the skill check, you will be noticed by them.");

// flurry of blows
   SetTlkOverride(6026,
                  "Type of Feat: Class\n" +
                  "Prerequisite: Monk level 1.\n" +
                  "Specifics: Monks receive an extra attack per round when fighting with unarmed attacks, kamas, quarterstaves, or shurikens. However, all attacks in that round suffer a -2 attack penalty.\n" +
                  "Use: Combat.");

// divine might
   SetTlkOverride(2812,
                  "Type of Feat: General\n" +
                  "Prerequisite: Turn Undead, Cha 13+, Str 13+, Power Attack.\n" +
                  "Specifics: The character may spend one of his turn undead attempts to add his Charisma bonus to all weapon damage for 1 turn, plus a number of rounds equal to the Charisma bonus.\n" +
                  "Use: Selected.");

// divine shield
   SetTlkOverride(2814,
                  "Type of Feat: General\n" +
                  "Prerequisite: Turn Undead, Cha 13+, Str 13+, Power Attack.\n" +
                  "Specifics: The character may spend one of his turn undead attempts to add his Charisma bonus to his armor class for 1 turn, plus a number of rounds equal to the Charisma bonus.\n" +
                  "Use: Selected.");

// divine wrath
   SetTlkOverride(8781,
                  "Type of Feat: Class\n" +
                  "Prerequisite: Champion of Torm level 5.\n" +
                  "Specifics: The Champion is able to channel a portion of their deities's power once per day giving them a +3 bonus on attack rolls, damage, and saving throws for 5 rounds per 2 points of their Charisma bonus. They also gain damage reduction of 5/+1. The attack and saving throw bonuses increase by +2 at level 10\n" +
                  "Use: Selected");

// champion of torm (class description, mentions divine wrath)
   SetTlkOverride(9018,
                  "(PRESTIGE CLASS)\n" +
                  "Champions of Torm are mighty warriors who dedicate themselves to Torm's cause, defending holy ground, destroying enemies of the church, and slaying mythical beasts. Torm is the patron of paladins and an unswerving enemy of corruption and evil.\n" +
                  "\n" +
                  "- Hit Die: d10.\n" +
                  "- Proficiencies: All simple and martial weapons, light and medium armor, and shields.\n" +
                  "- Skill Points: 2 + Int Modifier.\n" +
                  "\n" +
                  "REQUIREMENTS:\n" +
                  "\n" +
                  "Base Attack Bonus: +7\n" +
                  "Feats: Weapon Focus in a melee weapon.\n" +
                  "Alignment: Any non evil\n" +
                  "\n" +
                  "ABILITIES:\n" +
                  "\n" +
                  "Level\n" +
                  "1: Lay on Hands - Can heal damage equal to class level multiplied by their Charisma modifier,  deals damage to undead creatures\n" +
                  "2: Sacred Defense  - +1 to all saving throws.\n" +
                  "3: Smite Evil -  Once per day may add Charisma bonus to attack roll and do +1 point of damage per level of Champion and Paladin.\n" +
                  "4: Sacred Defense  - +2 to all saving throws.\n" +
                  "5: Divine Wrath - Once per day +3 to attack, damage and saving throws and Damage Reduction +1/5 for 5 rounds per 2 points of Charisma bonus.\n" +
                  "6: Sacred Defense  - +3 to all saving throws.\n" +
                  "8: Sacred Defense  - +4 to all saving throws.\n" +
                  "10: Sacred Defense  - +5 to all saving throws.\n" +
                  "\n" +
                  "Champions of Torm receive a bonus feat every second level.");

// heroic shield
   SetTlkOverride(111717,
                  "Type of Feat: Class\n" +
                  "Prerequisite: Purple Dragon Knight level 1.\n" +
                  "Specifics: You may aid an ally, giving them a +4 bonus to their armour class until you shield someone else.\n" +
                  "Use: Selected.");

// purple dragon knight (class description, mentions heroic shield)
   SetTlkOverride(111713,
                  "(PRESTIGE CLASS)\n" +
                  "The famous Purple Dragons of Cormyr are regarded across Faerun as exemplars of disciplined, skilled, loyal soldiers. Their reputation is deserved partly because of the heroic actions of their leaders, the Purple Dragon Knights. Purple Dragon Knights develop uncanny skills relating to coordinating and leading soldiers. Most are fighters, rangers or paladins, but a few bards, clerics, and rogues have been known to become Purple Dragon Knights. Sorcerers and Wizards tend to join the War Wizards, Cormyr's elite brigade of fighting spellcasters, while barbarians are too undisciplined, and druids and monks too \"uncivilized\" in Cormyr to enter this career.\n" +
                  "\n" +
                  "- Hit Die: d10.\n" +
                  "- Proficiencies: A purple dragon knight gains no additional proficiences.\n" +
                  "- Skill Points: 2 + Int Modifier.\n" +
                  "\n" +
                  "REQUIREMENTS:\n" +
                  "\n" +
                  "Alignment: Non-Evil and Non-Chaotic.\n" +
                  "Base Attack Bonus: +4.\n" +
                  "Feats: Mounted Combat (requires Ride 1).\n" +
                  "Skills: Spot 2 ranks, Intimidate 1 rank, Listen 2 ranks, Persuade 1 rank, Ride 2 ranks.\n" +
                  "\n" +
                  "ABILITIES:\n" +
                  "\n" +
                  "Level\n" +
                  "1: Rallying Cry - +1 Attack Bonus to all allies within 60 feet, can be used three times a day.\n" +
                  "    Heroic Shield - Able to defend a nearby ally, granting them a +4 armor class bonus until another is shielded.\n" +
                  "2: Inspire Courage - +2 saves vs. mind affecting, and +1 attack and damage, useable once a day.\n" +
                  "3: Fear - As fear spell, useable once per day.\n" +
                  "4: Inspire Courage - Can now be used twice a day.\n" +
                  "   Oath of Wrath - +2 bonus to attack, damage, saves and skill vs. single enemy.\n" +
                  "5: Final Stand - +2d10 HP to a number of allies equal to Purple Dragon Knight level + Charisma Bonus, once per day.");

// barkskin
   SetTlkOverride(6099,
                  "Caster Level(s): Druid 2\n" +
                  "Innate Level: 2\n" +
                  "School: Transmutation\n" +
                  "Descriptor(s): None\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Touch\n" +
                  "Area of Effect / Target: Single\n" +
                  "Duration: 1 Hour / Level\n" +
                  "Additional Counter Spells:\n" +
                  "Save: Harmless\n" +
                  "Spell Resistance: No\n" +
                  "\n" +
                  "Barkskin hardens the target creature's skin, granting a natural armor bonus to Armor Class based on the caster's level:\n" +
                  "Level 1-6: +2\n" +
                  "Level 7-12: +3\n" +
                  "Levels 13+: +4");

// darkfire
   SetTlkOverride(3782,
                  "Caster Level(s): Cleric 3\n" +
                  "Innate Level: 3\n" +
                  "School: Evocation\n" +
                  "Descriptor(s): Fire\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Touch\n" +
                  "Area of Effect / Target: Creature, Melee Weapon\n" +
                  "Duration: 2 Turns / Level\n" +
                  "Additional Counter Spells:\n" +
                  "Save: None\n" +
                  "Spell Resistance: No\n" +
                  "\n" +
                  "This spell allows the caster to immolate a non-magical weapon. The weapon will do 1d6 points of fire damage. The caster can either target a specific melee weapon in his inventory or a creature to enchant the weapon the creature is wielding.");

// flame weapon
   SetTlkOverride(3764,
                  "Caster Level(s): Wizard / Sorcerer 2\n" +
                   "Innate Level: 2\n" +
                   "School: Evocation\n" +
                   "Descriptor(s): Weapon Enchantment\n" +
                   "Component(s): Verbal, Somatic\n" +
                   "Range: Touch\n" +
                   "Area of Effect / Target: Creature or Melee Weapon\n" +
                   "Duration: 2 Turns / Level\n" +
                   "Additional Counter Spells:\n" +
                   "Save: None\n" +
                   "Spell Resistance: No\n" +
                   "\n" +
                   "Sets a melee weapon aflame, granting 1d4 points of fire damage. You can target a specific weapon or a creature with this spell.");

// divine favor
   SetTlkOverride(54,
                  "Caster Level(s): Cleric 1, Paladin 1\n" +
                   "Innate Level: 1\n" +
                   "School: Evocation\n" +
                   "Descriptor(s):\n" +
                   "Component(s): Verbal, Somatic\n" +
                   "Range: Personal\n" +
                   "Area of Effect / Target: Caster\n" +
                   "Duration: 1 Turn\n" +
                   "Additional Counter Spells:\n" +
                   "Save: None\n" +
                   "Spell Resistance: No\n" +
                   "\n" +
                   "The caster gains a +1 bonus to attack and weapon damage rolls for every four caster levels (at least +1, to a maximum of +5).");
// gmw
   SetTlkOverride(3770,
                  "Caster Level(s): Bard 3, Cleric 4, Paladin 3, Wizard / Sorcerer 3\n" +
                  "Innate Level: 3\n" +
                  "School: Transmutation\n" +
                  "Descriptor(s): Weapon Enchantment\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Short\n" +
                  "Area of Effect / Target: Creature or  Melee Weapon\n" +
                  "Duration: 1 Hour / Level\n" +
                  "Additional Counter Spells:\n" +
                  "Save: None\n" +
                  "Spell Resistance: No\n" +
                  "\n" +
                  "You empower the touched weapon with a +2 enhancement bonus. You can either directly target the weapon you want to cast this spell on, or you can target a creature, affecting the creature's main hand weapon.");

// magic vestment
   SetTlkOverride(3772,
                  "Caster Level(s): Cleric 3\n" +
                  "Innate Level: 3\n" +
                  "School: Transmutation\n" +
                  "Descriptor(s): Armor Enchantment\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Touch\n" +
                  "Area of Effect / Target: Creature, Armor or Shield\n" +
                  "Duration: 1 Hour / Level\n" +
                  "Additional Counter Spells:\n" +
                  "Save: None\n" +
                  "Spell Resistance: No\n" +
                  "\n" +
                  "You empower the touched armor or shield with a +1 AC bonus per 4 caster levels (maximum of +5).");

// forceful hand
   SetTlkOverride(2689,
                  "Caster Level(s): Wizard / Sorcerer 6\n" +
                  "Innate Level: 6\n" +
                  "School: Evocation\n" +
                  "Descriptor(s):\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Long\n" +
                  "Area of Effect / Target: Single\n" +
                  "Duration: 1 round / level\n" +
                  "Additional Counter Spells:\n" +
                  "Save: None\n" +
                  "Spell Resistance: Yes\n" +
                  "\n" +
                  "A giant hand appears and attempts to bull rush one target. The hand gains a +9 bonus on the Strength check. A target that is bull rushed is knocked down and is dazed for the duration of the spell.");

// circle of death
   SetTlkOverride(6114,
                  "Caster Level(s): Wizard / Sorcerer 6\n" +
                  "Innate Level: 6\n" +
                  "School: Necromancy\n" +
                  "Descriptor(s): Death\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Medium\n" +
                  "Area of Effect / Target: Colossal\n" +
                  "Duration: Instant\n" +
                  "Additional Counter Spells: Death Ward\n" +
                  "Save: Fortitude Negates\n" +
                  "Spell Resistance: Yes\n" +
                  "\n" +
                  "A wave of negative energy bursts from the target location. A number of enemy creatures equal to 1d4 per caster level must make a Fortitude save or die, beginning with those creatures with the lowest Hit Dice.");

// greater sanctuary
   SetTlkOverride(2371,
                  "Caster Level(s): Cleric 6, Wizard / Sorcerer 8\n" +
                  "Innate Level: 7\n" +
                  "School: Transmutation\n" +
                  "Descriptor(s):\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Personal\n" +
                  "Area of Effect / Target: Caster\n" +
                  "Duration: 1 round / level\n" +
                  "Additional Counter Spells:\n" +
                  "Save: None\n" +
                  "Spell Resistance: No\n" +
                  "\n" +
                  "The caster becomes ethereal. No other creature can detect the caster. Attacking or performing a hostile action will make the etherealness vanish.");

// true seeing
   SetTlkOverride(6518,
                  "Caster Level(s): Cleric 5, Druid 7, Wizard / Sorcerer 6\n" +
                  "Innate Level: 5\n" +
                  "School: Divination\n" +
                  "Descriptor(s):\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Touch\n" +
                  "Area of Effect / Target: Single\n" +
                  "Duration: 1 Turn / Level\n" +
                  "Additional Counter Spells: Greater Shadow Conjuration\n" +
                  "Save: Harmless\n" +
                  "Spell Resistance: No\n" +
                  "\n" +
                  "The target creature can see through Darkness and Invisibility effects, and gains a +20 bonus to all spot and search checks.");
// find traps
   SetTlkOverride(6544,
                  "Caster Level(s): Bard 3, Cleric 2, Wizard / Sorcerer 3\n" +
                  "Innate Level: 2\n" +
                  "School: Divination\n" +
                  "Descriptor(s):\n" +
                  "Component(s): Verbal, Somatic\n" +
                  "Range: Personal\n" +
                  "Area of Effect / Target: Colossal\n" +
                  "Duration: Instant\n" +
                  "Additional Counter Spells:\n" +
                  "Save: Harmless\n" +
                  "Spell Resistance: No\n" +
                  "\n" +
                  "All traps within the area of effect become known to the caster of this spell and are attempted to be disarmed.");

    // Material itemproperty introduction
    SetTlkOverride(111773, "Special:");
}
