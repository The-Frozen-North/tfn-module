// What dying costs, and what respawning puts back.
#include "inc_test"
#include "inc_general"
#include "inc_penalty"

// XP after respawning, for a player with nXP.
void Loss(int nXP, int nWant, string sWhat)
{
    object oPC = MakePC(nXP);
    CheckInt(GetXPOnRespawn(oPC), nWant, sWhat);
    RemovePC(oPC);
}

void AfterRespawn(object oPC, int nGold)
{
    CheckInt(GetXP(oPC), 4910, "respawning takes the XP");
    CheckInt(GetGold(oPC), nGold, "and the gold");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "DEAD"), 0, "no longer marked dead");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "times_died"), 0, "death count starts over");
    CheckInt(GetPlayerStatistic(oPC, "respawned"), 1, "respawn is counted");
    Check(!GetIsDead(oPC), "alive again");
    RemovePC(oPC);
    EndSuite();
}

void AfterDeath(object oPC)
{
    Check(GetIsDead(oPC), "the player died");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "DEAD"), 1, "marked dead, so logging out doesn't help");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "times_died"), 1, "death is counted");
    CheckInt(GetPlayerStatistic(oPC, "deaths"), 1, "and added to the statistics");
    CheckInt(GetXP(oPC), 5000, "dying alone costs no XP");
    int nGold = GetGold(oPC) - GetGoldLossOnRespawn(oPC);
    ExecuteScript("pc_respawn", oPC);
    DelayCommand(2.0, AfterRespawn(oPC, nGold));
}

void main()
{
    Loss(1500, 1500, "nothing lost below 3000 XP");
    Loss(3000, 3000, "a level is never lost");
    Loss(3050, 3000, "the loss stops at the start of the level");
    Loss(5000, 4910, "30 XP a level at level 3");
    Loss(50000, 49700, "30 XP a level at level 10");

    object oPC = MakePC(5000);
    int nSlot;
    for (nSlot = 0; nSlot < 14; nSlot++) DestroyObject(GetItemInSlot(nSlot, oPC));
    GiveGoldToCreature(oPC, 100000 - GetGold(oPC));
    CheckInt(GetGoldLossOnRespawn(oPC), 225, "gold loss stops at 75 a level");
    int i;
    for (i = 0; i <= 5; i++)
    {
        SQLocalsPlayer_SetInt(oPC, "times_died", i);
        CheckInt(IsCreatureRevivable(oPC), i < 4, "can be revived after " + IntToString(i) + " deaths");
    }
    RemovePC(oPC);

    oPC = MakePC(5000);
    GiveGoldToCreature(oPC, 3000);
    Check(GetGoldLossOnRespawn(oPC) >= 110, "10 gold plus a thirtieth of what you own");
    DelayCommand(1.0, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(500, DAMAGE_TYPE_MAGICAL, DAMAGE_POWER_ENERGY), oPC));
    DelayCommand(4.0, AfterDeath(oPC));
}
