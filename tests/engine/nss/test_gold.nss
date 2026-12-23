// Charisma prices and rounding.
#include "inc_test"
#include "inc_gold"

void main()
{
    CheckInt(RoundedGoldValue(9), 9, "under 10 is left alone");
    CheckInt(RoundedGoldValue(99), 95, "under 100 rounds down to 5");
    CheckInt(RoundedGoldValue(276), 270, "under 1000 rounds down to 10");
    CheckInt(RoundedGoldValue(1999), 1950, "the rest round down to 50");
    CheckInt(RoundedGoldValue(0), 0, "zero");

    object oPC = MakePC();
    CheckInt(CharismaModifiedGold(oPC, 200), 200, "10 Charisma changes nothing");
    NWNX_Creature_SetRawAbilityScore(oPC, ABILITY_CHARISMA, 20);
    CheckInt(CharismaModifiedGold(oPC, 200), 240, "20 Charisma earns 20% more");
    CheckInt(CharismaDiscountedGold(oPC, 200), 160, "and pays 20% less");
    CheckInt(CharismaModifiedPersuadeGold(oPC, 200), 100, "persuading takes another third off");
    NWNX_Creature_SetRawAbilityScore(oPC, ABILITY_CHARISMA, 40);
    CheckInt(CharismaModifiedGold(oPC, 200), 260, "the bonus stops at 30%");
    CheckInt(CharismaDiscountedGold(oPC, 200), 140, "so does the discount");
    NWNX_Creature_SetRawAbilityScore(oPC, ABILITY_CHARISMA, 6);
    CheckInt(CharismaModifiedGold(oPC, 200), 180, "6 Charisma earns 8% less, rounded down");
    RemovePC(oPC);
    EndSuite();
}
