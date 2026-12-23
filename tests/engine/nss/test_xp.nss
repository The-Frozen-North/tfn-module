// XP numbers: quest tiers, caps, bonuses, leftovers, rested XP and kills.
#include "inc_test"
#include "inc_xp"

void QuestXP(int nStart, int nTier, int nLevel, int nWant, string sWhat, int bBluff = FALSE)
{
    object oPC = MakePC(nStart);
    GiveQuestXPToPC(oPC, nTier, nLevel, bBluff);
    int nGot = GetXP(oPC) - nStart;
    Check(abs(nGot - nWant) <= 1, sWhat, "got " + IntToString(nGot) + ", expected " + IntToString(nWant));
    RemovePC(oPC);
}

void main()
{
    int i;
    for (i = 1; i <= 12; i++)
    {
        CheckInt(GetLevelFromXP(GetXPFromLevel(i)), i, "level " + IntToString(i) + " starts at its XP");
        if (i > 1) CheckInt(GetLevelFromXP(GetXPFromLevel(i) - 1), i - 1, "one XP short of level " + IntToString(i));
    }

    QuestXP(0, 1, 1, 55, "tier 1, level 1");
    QuestXP(0, 2, 1, 110, "tier 2 is double");
    QuestXP(0, 3, 1, 220, "tier 3 doubles again");
    QuestXP(0, 4, 1, 440, "tier 4 doubles again");
    QuestXP(0, 2, 5, 210, "a harder quest pays more");
    QuestXP(0, 3, 12, 660, "the bonus stops at 150%");
    QuestXP(10000, 4, 1, 88, "an easy quest pays no less than 20%");
    QuestXP(0, 0, 5, 0, "no tier, no XP");
    QuestXP(0, 2, 0, 0, "no level, no XP");
    QuestXP(0, 2, 1, 55, "a bluff pays half", TRUE);

    object oPC = MakePC();
    GiveXPToPC(oPC, 27.5);
    CheckInt(GetXP(oPC), 27, "only whole XP is paid out");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "xp_remainder"), 50, "the rest is saved");
    GiveXPToPC(oPC, 27.5);
    CheckInt(GetXP(oPC), 55, "and added to the next award");
    RemovePC(oPC);

    oPC = MakePC();
    NWNX_Creature_SetRawAbilityScore(oPC, ABILITY_WISDOM, 20);
    GiveXPToPC(oPC, 100.0);
    CheckInt(GetXP(oPC), 110, "20 Wisdom is worth 10%");
    RemovePC(oPC);

    oPC = MakePC();
    SQLocalsPlayer_SetFloat(oPC, RESTEDXP_PLAYER_VAR, 30.0);
    GiveXPToPC(oPC, 20.0);
    CheckInt(GetXP(oPC), 40, "rested XP doubles kill XP");
    CheckFloat(GetRestedXP(oPC), 10.0, "and is used up");
    GiveXPToPC(oPC, 20.0);
    CheckInt(GetXP(oPC), 70, "the last of it pays out what's left");
    CheckFloat(GetRestedXP(oPC), 0.0, "then it's gone");
    CheckFloat(GetRestedXPCap(oPC), 830.0, "rested cap at level 1");
    _AddRestedXPFlat(oPC, 5000.0);
    CheckFloat(GetRestedXP(oPC), 830.0, "rested XP stops at the cap");
    RemovePC(oPC);

    object oFoe = MakeCreature();
    NWNX_Creature_SetChallengeRating(oFoe, 5.0);
    CheckFloat(GetPartyXPValue(oFoe, FALSE, 5.0, 1), 10.0, "an even fight is worth 10");
    CheckFloat(GetPartyXPValue(oFoe, FALSE, 5.0, 2), 8.33, "two players each get 5/6");
    CheckFloat(GetPartyXPValue(oFoe, TRUE, 5.0, 1), 3.33, "an ambush pays a third");
    CheckFloat(GetPartyXPValue(oFoe, FALSE, 7.0, 1), 5.0, "two levels over halves it");
    CheckFloat(GetPartyXPValue(oFoe, FALSE, 1.0, 1), 17.41, "four levels under");
    SetLocalInt(oFoe, "semiboss", 1);
    CheckFloat(GetPartyXPValue(oFoe, FALSE, 7.0, 1), 10.0, "a semiboss doubles it");
    SetLocalInt(oFoe, "boss", 1);
    CheckFloat(GetPartyXPValue(oFoe, FALSE, 7.0, 1), 15.0, "a boss triples it");
    CheckFloat(GetPartyXPValue(oFoe, FALSE, 5.0, 1), XP_MAX, "one kill never beats XP_MAX");
    KnownBug(GetPartyXPValue(oFoe, FALSE, 1.0, 1) > XP_MAX, "bosses use the higher cap", "XP_MAX_BOSS is never used");
    SetLocalInt(oFoe, "no_xp", 1);
    CheckFloat(GetPartyXPValue(oFoe, FALSE, 5.0, 1), 0.0, "no_xp means none");
    DestroyObject(oFoe);

    CheckString(RemoveTrailingZeros("5.00"), "5", "trailing zeros: 5.00");
    CheckString(RemoveTrailingZeros("5.50"), "5.5", "trailing zeros: 5.50");
    CheckString(RemoveTrailingZeros("5.55"), "5.55", "trailing zeros: 5.55");
    CheckInt(Round(2.5), 3, "round 2.5");
    CheckInt(Round(-2.5), -3, "round -2.5");
    EndSuite();
}
