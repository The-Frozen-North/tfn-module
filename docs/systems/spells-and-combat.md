# Spells, feats and combat

What this module changes about spells and combat, how to change more, and the PvP and faction rules.

Combat behaviour is meant to stay as it is, and the tests deliberately don't cover it. A change here needs a try in game.

## How spell changes work

There's no `spells.2da` in `override/`, so the game uses its own. A spell is changed by having a script in `src/nss` with the same name as its impact script, which takes priority over the base game's copy.

Most of those scripts come from Community Patch 1.72 and look like this:

1. Fill in the `spell` struct from [70_inc_spells](../../src/nss/70_inc_spells.nss) (duration type, range, cap, target type).
2. Call `X2PreSpellCastCode()` and stop if it returns false.
3. Call `spellsDeclareMajorVariables()`.
4. Apply the effects, using `DurationToSeconds(n)`.

The pre-cast check is `X2PreSpellCastCode` in [x2_inc_spellhook](../../src/nss/x2_inc_spellhook.nss), which runs [70_spellhook](../../src/nss/70_spellhook.nss). That blocks polymorph and metamagic exploits, shapeshifting while mounted and reading scrolls while blind, then runs the Use Magic Device check. Local additions: it counts spells, scrolls and potions for player statistics, and remembers self-cast buffs from equipped items so they can be removed on unequip (the other half is [on_effect_applya](../../src/nss/on_effect_applya.nss)).

`x2_inc_spellhook` holds a second copy of the `70_spellhook` code as a fallback. If you change one, change both. `X2_S_UD_SPELLSCRIPT`, the usual module hook for a custom spell script, isn't set anywhere here.

One in-game hour is 6 real minutes (`Mod_MinPerHour` in the module info), so "1 hour per level" is 6 minutes per level.

### Adding or changing a spell

- Find the script name in the base game's `spells.2da`, `ImpactScript` column.
- If `src/nss` has that script, edit it. Otherwise copy it from `nwn-base-scripts/`.
- If the spell now does something its in-game description gets wrong, fix the [description](#descriptions).
- Use the `Displace` helpers in [inc_spells](../../src/nss/inc_spells.nss) if the spell shouldn't stack with similar ones.

### Descriptions

There's no custom TLK, so players download nothing. The server replaces the text while they play:

- [tlk_overrides](../../src/nss/tlk_overrides.nss) runs at module load and sets the English text for everyone.
- [tlk_translate](../../src/nss/tlk_translate.nss) runs at login. It asks which language the player's game uses and sends that player a translation from `inc_tlk_de`, `_es`, `_fr`, `_it` or `_pl`, through [inc_tlk](../../src/nss/inc_tlk.nss).

Only change a description that our scripts make wrong:

| The game's text | What our script does | Change it? |
|---|---|---|
| Greater Magic Weapon: "+1 enhancement bonus per 3 caster levels" | Always +2 | Yes, it states a wrong number |
| Knock: "will unlock doors", no formula | Rolls against the lock DC | No, it never says how it works |
| Aid: +1 attack, 1d8 hit points | The same, but it replaces Bless | No, it doesn't mention stacking |

To change one:

1. Find the line number: the spell's `SpellDesc` in the base game's `spells.2da`, or the feat's `DESCRIPTION` in `feat.2da`.
2. Copy the game's whole text into `tlk_overrides`, and change only the part that's wrong.
3. Add the same text to all five `inc_tlk_*` files. Without that, those players see English.
4. If it's a new line number, add it to `TranslateTlkOverrides` in `inc_tlk`, and to `tests/engine/nss/test_tlk.nss`.
5. Run `python -m pytest tests/test_descriptions.py`. It fails if a language is missing, or if its numbers don't match the English.

Write accented letters as `\x` escapes, because the game reads one byte per letter. `python -c "print('é'.encode('cp1252'))"` prints the escape. Use `cp1250` for Polish.

The translations are ours. The server only has the game's English text, so their wording can differ from the game's own translations.

## Spells that differ from the usual rules

What the scripts do now. This is the notable set, not every edit. `git log --oneline -- src/nss/<script>.nss` shows the history of any one.

| Spell | Behaviour here | Script |
|---|---|---|
| Knock | Rolls d20 + (spell DC - 10) against the lock DC, within 50 m. Counts as a 20 outside combat. Doesn't open locks that need a key | [nw_s0_knock](../../src/nss/nw_s0_knock.nss) |
| Find Traps | Same roll against the disarm DC, within 30 m. On a failure the party still sees the trap | [nw_s0_findtrap](../../src/nss/nw_s0_findtrap.nss) |
| True Seeing | See invisible, ultravision, +20 Spot and Search. Doesn't see through stealth outright | [nw_s0_truesee](../../src/nss/nw_s0_truesee.nss) |
| Bull's Strength and the other five ability buffs | Only one at a time per creature. Bull's Strength lasts twice as long for blackguards | [nw_s0_bullstr](../../src/nss/nw_s0_bullstr.nss) and siblings |
| Divine Favor, Divine Power, Prayer, Battletide | Don't stack with each other. Divine Favor is +1 per 4 levels, max +5 | [x0_s0_divfav](../../src/nss/x0_s0_divfav.nss), [nw_s0_divpower](../../src/nss/nw_s0_divpower.nss), [nw_s0_prayer](../../src/nss/nw_s0_prayer.nss), [x2_s0_batttide](../../src/nss/x2_s0_batttide.nss) |
| Bless | Skips the caster unless cast from an item. Replaces Aid | [nw_s0_bless](../../src/nss/nw_s0_bless.nss) |
| Magic Vestment | +1 per 4 levels, max +5. Applied as an effect on the wearer. Doesn't stack with Shield of Faith | [x2_s0_magcvest](../../src/nss/x2_s0_magcvest.nss) |
| Greater Magic Weapon | Always +2 | [x2_s0_grmagweap](../../src/nss/x2_s0_grmagweap.nss) |
| Flame Weapon | 1d4 fire, 2 turns per level | [x2_s0_flmeweap](../../src/nss/x2_s0_flmeweap.nss) |
| Darkfire | 1d6 fire, 2 turns per level | [x2_s0_darkfire](../../src/nss/x2_s0_darkfire.nss) |
| Greater Sanctuary | Rounds per level. Has code for shorter repeat casts, see quirks | [x0_s0_ether](../../src/nss/x0_s0_ether.nss) |
| Endure, Resist and Protection from Elements, Energy Buffer | Replace each other | `inc_spells` |
| Stoneskin, Greater Stoneskin, Premonition | Replace each other | `inc_spells` |
| Petrification | Permanent until cured, even across logins, at core rules difficulty or above | [x0_i0_spells](../../src/nss/x0_i0_spells.nss) `DoPetrification` |
| Domination on players | A repeating script makes them attack the caster's enemies | [nw_i0_spells](../../src/nss/nw_i0_spells.nss), [nw_g0_dominate](../../src/nss/nw_g0_dominate.nss) |
| Divine Might | Lasts 1 turn plus 1 round per Charisma modifier | [x0_s2_divmight](../../src/nss/x0_s2_divmight.nss) |
| Heroic Shield (Purple Dragon Knight) | Runs continuously | [x3_s2_pdk_shield](../../src/nss/x3_s2_pdk_shield.nss) |

`config/common.env` sets `NWN_DIFFICULTY=3`. I read that as core rules but didn't check the numbering against the server.

## Community Patch switches

Set in [on_mod_load](../../src/nss/on_mod_load.nss). The commented-out ones there are off.

| Area | On |
|---|---|
| Stacking | No stacking for damage shields, weapon boosts or area spells. Poison does stack |
| Polymorph | All gear merges, arms included. Ability bonuses stack |
| Weapon buffs | Work on throwing weapons, ranged weapons, ammo and gloves |
| Casting | Pale master levels add caster levels. Scrolls need Use Magic Device |
| Area spells | Can hurt neutral NPCs |
| Items | Tag-based scripts are on, prefix `is_` |

## Hooks around combat

| Hook | Script | Purpose |
|---|---|---|
| Every attack | [on_attack](../../src/nss/on_attack.nss) | Player statistics and item events |
| Every damage event | [on_damage](../../src/nss/on_damage.nss) | Player statistics and item events |
| Before casting | [cast_ride_chk](../../src/nss/cast_ride_chk.nss), [cast_ride_chkbc](../../src/nss/cast_ride_chkbc.nss) | No casting while mounted in combat. Items, and spells from feats, are allowed |
| After casting | [remove_invis](../../src/nss/remove_invis.nss) | Casting ends invisibility |
| Spell interrupted | [on_spellinta](../../src/nss/on_spellinta.nss) | Voice line and statistics |
| Ammo use | [on_stack_decb](../../src/nss/on_stack_decb.nss) | Ammo or throwing weapons with any item property never run out |
| Stealth, traps | [on_pc_stealth](../../src/nss/on_pc_stealth.nss), [on_pc_trap](../../src/nss/on_pc_trap.nss) | Blocked while mounted |
| Skill use | [on_pc_skillb](../../src/nss/on_pc_skillb.nss) | No pickpocketing players, the dead, or someone else's henchman |
| Polymorph ending | [on_unpolyb](../../src/nss/on_unpolyb.nss), [on_unpolya](../../src/nss/on_unpolya.nss) | Re-runs item equip events |
| Login check | [on_pc_elc](../../src/nss/on_pc_elc.nss) | Unequips an illegal item so the player can still log in |

`on_attack` and `on_damage` run constantly, so keep them cheap.

[pet_tweak](../../src/nss/pet_tweak.nss) scales familiars and animal companions. Traps scale through the `nw_t1_*` scripts, and [on_trap_enterb](../../src/nss/on_trap_enterb.nss) keeps NPCs that don't belong to a player from setting off scripted traps.

## Rules in 2DA files

`override/` holds `ruleset.2da`, `classes.2da`, `feat.2da`, `polymorph.2da`, `baseitems.2da`, `armor.2da`, `creaturespeed.2da`, `restduration.2da` and `repadjust.2da`, plus item property tables and henchman packages. Going by the commit messages:

- Hide in Plain Sight has a fixed 9 second cooldown (`ruleset.2da`).
- Undead have d6 hit dice and 2/3 base attack (`classes.2da`).
- Barbarian rage is instant, and some prestige feats work several times a day (`feat.2da`).

I didn't diff these against the base game's tables.

## Death and respawning

- There's no dying state. [on_pc_dying](../../src/nss/on_pc_dying.nss) kills the character straight away.
- [on_pc_death](../../src/nss/on_pc_death.nss) opens the respawn window after 4.5 seconds.
- The module heartbeat ([on_mod_heartb](../../src/nss/on_mod_heartb.nss)) revives a dead PC or henchman when an ally is near and no enemy is. That works three times. The fourth death needs Raise Dead or a respawn (`IsCreatureRevivable` in [inc_general](../../src/nss/inc_general.nss)).
- Each revive costs a quarter of base Constitution, and they add up. The effect is tagged `death_penalty` (`DetermineDeathEffectPenalty`).
- Respawning costs 30 XP per level and some gold, capped at 75 gold per level. Below 3000 XP it's free, and it can't cost you a level. The numbers are at the top of [inc_penalty](../../src/nss/inc_penalty.nss).

## PvP

The server allows full PvP: `NWN_PVP=2`, and `on_mod_load` sets it again. Each area can override that with `PlayerVsPlayer` in its `.are` file.

| Value | Meaning | Areas |
|---|---|---|
| 0 | No PvP | 53 |
| 1 | Party members are safe | 1 (`drowcamp`) |
| 2 | Full | 27 |
| 3 | Server default, so full | 423 |

The setting does more than PvP. In a no-PvP area resting is never ambushed ([on_pc_rest](../../src/nss/on_pc_rest.nss)), and a non-evil henchman's killings count as the master's murder ([ai_ondeath](../../src/nss/ai_ondeath.nss)).

`spellsIsTarget` in `x0_i0_spells` decides who an area spell hits. For the standard hostile type, that includes other players who aren't friendly to the caster, and at higher difficulty the caster too.

## Factions

Faction ids are positions in the list in `src/fac`, and blueprints store the number. Add new factions at the end.

| Id | Faction | Id | Faction | Id | Faction |
|---|---|---|---|---|---|
| 0 | PC | 14 | Lizardfolk | 28 | Bulette |
| 1 | Hostile | 15 | Bear | 29 | Drider |
| 2 | Commoner | 16 | Prey | 30 | Spider |
| 3 | Merchant | 17 | Boar | 31 | Brawler |
| 4 | Defender | 18 | Bird | 32 | Luskan |
| 5 | Undead | 19 | Shadow Druid | 33 | Stinger |
| 6 | Bandit | 20 | Broken Fang | 34 | Formian |
| 7 | Rat | 21 | Heart Ripper | 35 | Ferron |
| 8 | Ooze | 22 | House Guard | 36 | Aghaaz |
| 9 | Drow | 23 | Gnoll | 37 | FerronBoss |
| 10 | Beetle | 24 | Duergar | 38 | AghaazBoss |
| 11 | Wolf | 25 | Minotaur | 39 | Luskan City |
| 12 | Giant | 26 | Umber Hulk | 40 | Black Raven |
| 13 | Goblin | 27 | Hook Horror | 41 | Fiend |

- `override/repadjust.2da` stops attacks, theft and kills from changing faction reputation. The faction columns are all 0, so only personal reputation moves.
- Hostility is mostly personal. The AI uses `SetIsTemporaryEnemy`, and [ai_onheartb](../../src/nss/ai_onheartb.nss) clears it after about five beats without seeing an enemy PC.
- A script has to call `AdjustReputationWithFaction` to turn a whole faction, as [attack_fachost](../../src/nss/attack_fachost.nss) does.
- `FactionReset` in `inc_general` puts commoners, merchants and defenders back to neutral. Respawning calls it.
- [luskan_faction](../../src/nss/luskan_faction.nss) and [luskan_cityfac](../../src/nss/luskan_cityfac.nss) move creatures into the Luskan factions when they spawn.
- DMs can't change factions or reputation ([dm_never](../../src/nss/dm_never.nss)).

## Known quirks

Found by reading. Ask before fixing, since players are used to the current behaviour.

| Where | What happens |
|---|---|
| `tlk_overrides` | Gives Darkfire as 1 hour per level and Flame Weapon as 1 minute per level. Both scripts do 2 turns per level |
| `nw_s0_prayer` | Each enemy that fails to resist removes Prayer from the caster. If the caster was processed first, they lose their own bonus |
| `x2_s0_magcvest` | The minimum of +1 checks for less than 0, so below level 4 it gives +0 |
| `on_mod_load` | Subscribes `on_request_buya` and `on_request_sella` to an effect event. Neither script exists |
