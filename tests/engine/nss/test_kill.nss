// A real kill, through ai_ondeath and party_credit.
#include "inc_test"
#include "inc_quest"

void Finish(object oPC, object oPartner, int nXP)
{
    Check(GetXP(oPC) > nXP, "the killer gets XP");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "b_goblin"), 2, "quest_kill advances the killer's quest");
    CheckInt(SQLocalsPlayer_GetInt(oPartner, "b_goblin"), 0, "a player without the first stage gets no credit");
    RemovePC(oPC);
    RemovePC(oPartner);
    EndSuite();
}

// The effect has to be made by the player. The game credits whoever created it.
void Kill(object oTarget)
{
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(500, DAMAGE_TYPE_MAGICAL, DAMAGE_POWER_ENERGY), oTarget);
}

void main()
{
    object oPC = MakePC(), oPartner = MakePC();
    SetQuestEntry(oPC, "b_goblin", 1);
    object oGoblin = MakeCreature("goblin");
    SetLocalString(oGoblin, "quest1", "02_b_goblin");
    SetLocalInt(oGoblin, "quest_kill", 1);
    int nXP = GetXP(oPC);
    DelayCommand(1.0, AssignCommand(oPC, Kill(oGoblin)));
    DelayCommand(5.0, Finish(oPC, oPartner, nXP));
}
