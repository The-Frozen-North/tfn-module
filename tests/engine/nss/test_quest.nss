// The rules in inc_quest: who can advance, what they get, and what is saved.
#include "inc_test"
#include "inc_quest"

object Giver(string sQuest1)
{
    object o = MakeCreature();
    SetLocalString(o, "quest1", sQuest1);
    return o;
}

int Stage(object oPC, string sTag) { return SQLocalsPlayer_GetInt(oPC, sTag); }

void Stages()
{
    object oPC = MakePC();
    object oGiver = Giver("01_q_rescue");
    SetLocalString(oGiver, "quest2", "02_q_rescue");
    SetLocalString(oGiver, "quest3", "03_q_rescue");

    Check(GetIsQuestStageEligible(oGiver, oPC, 1), "stage 1 is open to a new player");
    Check(!GetIsQuestStageEligible(oGiver, oPC, 2), "stage 2 is closed before stage 1");
    Check(!GetIsAtQuestStage(oGiver, oPC, 1), "not at stage 1 yet");
    AdvanceQuest(oGiver, oPC, 2);
    CheckInt(Stage(oPC, "q_rescue"), 0, "a stage can't be skipped");
    AdvanceQuest(oGiver, oPC, 1);
    CheckInt(Stage(oPC, "q_rescue"), 1, "advancing saves the stage");
    CheckInt(GetLocalInt(oPC, "NW_JOURNAL_ENTRYq_rescue"), 1, "and updates the journal");
    Check(!GetIsQuestStageEligible(oGiver, oPC, 1), "a stage can't be taken twice");
    Check(GetIsCurrentlyAtQuestStage(oGiver, oPC, 1), "currently at stage 1");
    AdvanceQuest(oGiver, oPC, 2);
    Check(GetIsAtQuestStage(oGiver, oPC, 1), "at or past stage 1 after stage 2");
    Check(!GetIsCurrentlyAtQuestStage(oGiver, oPC, 1), "no longer currently at stage 1");
    AdvanceQuest(oGiver, oPC, 3);
    CheckInt(Stage(oPC, "q_rescue"), 3, "quest finishes at stage 3");
    CheckInt(GetPlayerStatistic(oPC, "quests_completed"), 1, "finishing counts as a completed quest");
    SetQuestEntry(oPC, "q_rescue", 1);
    CheckInt(Stage(oPC, "q_rescue"), 3, "a quest never goes backwards");
    Check(!GetIsQuestStageEligible(oGiver, oPC, 9), "an empty slot is never open");
    Check(!GetIsAtQuestStage(oGiver, oPC, 9), "an empty slot is never reached");
    DestroyObject(oGiver);
    RemovePC(oPC);
}

void Conditions()
{
    object oPC = MakePC();
    object oGiver = Giver("01_q_maze");
    SetLocalString(oGiver, "quest1_prereq1", "02_q_mother");
    SetLocalString(oGiver, "quest1_prereq2", "01_q_mirror");
    Check(!GetIsQuestStageEligible(oGiver, oPC, 1), "blocked with no prerequisites met");
    SetQuestEntry(oPC, "q_mother", 3);
    Check(!GetIsQuestStageEligible(oGiver, oPC, 1), "blocked with one of two met");
    SetQuestEntry(oPC, "q_mirror", 1);
    Check(GetIsQuestStageEligible(oGiver, oPC, 1), "open with both met, and past the stage counts");

    SetLocalString(oGiver, "quest2", "03_q_brother");
    Check(!GetIsQuestStageEligible(oGiver, oPC, 2), "can't jump from 0 to 3 normally");
    Check(GetIsQuestStageEligible(oGiver, oPC, 2, TRUE), "bluffing skips stages");
    SetLocalInt(oGiver, "quest2_jumpstage", 1);
    Check(GetIsQuestStageEligible(oGiver, oPC, 2), "jumpstage skips stages");
    SetQuestEntry(oPC, "q_brother", 3);
    Check(!GetIsQuestStageEligible(oGiver, oPC, 2), "jumpstage doesn't repeat a stage");
    DestroyObject(oGiver);
    RemovePC(oPC);
}

void Rewards()
{
    object oPC = MakePC();
    object oGiver = Giver("01_q_wolf_mother");
    SetLocalInt(oGiver, "quest1_reward_gold", 100);
    SetLocalInt(oGiver, "quest1_reward_xp_tier", 1);
    SetLocalInt(oGiver, "quest1_reward_xp_level", 1);
    SetLocalString(oGiver, "quest1_reward_item", "nw_wswdg001");
    int nGold = GetGold(oPC), nXP = GetXP(oPC);
    AdvanceQuest(oGiver, oPC, 1);
    CheckInt(GetGold(oPC) - nGold, 100, "gold reward with 10 Charisma");
    CheckInt(GetXP(oPC) - nXP, 55, "XP reward, tier 1 level 1");
    Check(GetIsObjectValid(GetItemPossessedBy(oPC, "NW_WSWDG001")), "item reward");
    nGold = GetGold(oPC);
    AdvanceQuest(oGiver, oPC, 1);
    CheckInt(GetGold(oPC), nGold, "no second reward");
    DestroyObject(oGiver);
    RemovePC(oPC);
}

void Bounty()
{
    object oPC = MakePC();
    object oGiver = Giver("03_b_goblin");
    SetQuestEntry(oPC, "b_goblin", 2);
    int nNow = SQLite_GetTimeStamp();
    AdvanceQuest(oGiver, oPC, 1);
    CheckInt(Stage(oPC, "b_goblin"), 3, "bounty completes");
    CheckInt(GetPlayerStatistic(oPC, "bounties_completed"), 1, "and counts as a completed bounty");
    int nReset = Stage(oPC, "b_goblin_reset");
    Check(abs(nReset - nNow - 21600) <= 2, "reset is saved for 6 hours later", IntToString(nReset - nNow));
    RefreshCompletedBounty(oPC, "b_goblin", nReset - 1);
    CheckInt(Stage(oPC, "b_goblin"), 3, "not reset early");
    RefreshCompletedBounty(oPC, "b_goblin", nReset);
    CheckInt(Stage(oPC, "b_goblin"), 0, "reset on time");
    CheckInt(Stage(oPC, "b_goblin_reset"), 0, "and the timer is cleared");

    SetQuestEntry(oPC, "q_rescue", 3);
    SQLocalsPlayer_SetInt(oPC, "q_rescue_reset", 1);
    RefreshCompletedBounty(oPC, "q_rescue", nNow);
    CheckInt(Stage(oPC, "q_rescue"), 3, "a normal quest never resets");
    DestroyObject(oGiver);
    RemovePC(oPC);
}

void Sphere()
{
    object oA = MakePC(), oB = MakePC();
    object oGiver = Giver("01_q_werewolf_geth");
    SetLocalString(oGiver, "quest2", "01_q_werewolf_urth");
    AdvanceQuestSphere(oGiver, 1);
    Check(Stage(oA, "q_werewolf_geth") == 1 && Stage(oB, "q_werewolf_geth") == 1, "area credit reaches both players");
    AdvanceQuestSphere(oGiver, 2);
    KnownBug(Stage(oA, "q_werewolf_urth") == 1, "area credit for slot 2", "AdvanceQuestSphere always uses slot 1");
    DestroyObject(oGiver);
    RemovePC(oA);
    RemovePC(oB);
}

void main()
{
    Stages();
    Conditions();
    Rewards();
    Bounty();
    Sphere();
    EndSuite();
}
