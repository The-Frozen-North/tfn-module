// Henchman AI is off here, like on any server that doesn't ask for it.
#include "inc_test"
#include "rw_chat_inc"
#include "inc_quest"
#include "nwnx_util"

object oTomi;

void Addressed(string sText, int bWant)
{
    CheckInt(RWNameMatch(RWAddress(sText), RWTrimAddress(sText), oTomi) > 0, bWant, "'" + sText + "' speaks to Tomi");
}

// From StoryStage's last read, so the journal is only read once per check.
string sSpeakerIs;

// What a talking NPC would be told about q_auril: 0 nothing, or the stage whose text it is.
int StoryStage(object oPC)
{
    json jStory = RWStory(oPC);
    sSpeakerIs = RWS(jStory, "speaker_is");
    json jQuests = JsonObjectGet(jStory, "quests");
    int i;
    for (i = 0; i < JsonGetLength(jQuests); i++)
    {
        json jQuest = JsonArrayGet(jQuests, i);
        if (RWS(jQuest, "name") != "A Favor for the Frostmaiden") continue;
        if (FindSubString(RWS(jQuest, "journal"), "She was seen with") >= 0) return 1;
        if (FindSubString(RWS(jQuest, "journal"), "should return it to Lysanna") >= 0) return 2;
        return -1;
    }
    return 0;
}

void Familiar(object oPC, object oOther)
{
    NWNX_Creature_SetClassByPosition(oPC, 0, CLASS_TYPE_WIZARD);
    NWNX_Creature_AddFeat(oPC, FEAT_SUMMON_FAMILIAR);
    NWNX_Creature_SetFamiliarCreatureType(oPC, FAMILIAR_CREATURE_TYPE_RAVEN);
    SummonFamiliar(oPC);
    object oPet = RWCPFind(oPC);
    Check(GetIsObjectValid(oPet), "the player has a familiar");
    SetName(oPet, "Quoth Blackwing");
    Check(!RWCPReady(oPC, oPet), "familiars don't talk while it's off");

    CheckInt(RWCPNamed(oPet, "Quoth, come here"), TRUE, "a comma after the familiar's name");
    CheckInt(RWCPNamed(oPet, "quoth come here"), TRUE, "a familiar's name with no comma");
    CheckInt(RWCPNamed(oPet, "Hello Quoth Blackwing!"), TRUE, "the familiar's full name");
    CheckInt(RWCPNamed(oPet, "Quothe is a bard"), FALSE, "a longer name isn't theirs");
    CheckInt(RWCPNamed(oPet, "I like Quoth"), FALSE, "talking about the familiar");

    SetLocalInt(GetModule(), "rw_cp_enabled", TRUE);
    CheckInt(RWCPReady(oPC, oPet), TRUE, "the owner can talk to them");
    SetLocalInt(oPC, "rw_off", TRUE);
    CheckInt(RWCPReady(oPC, oPet), FALSE, "not once they turn AI off in Player Options");
    DeleteLocalInt(oPC, "rw_off");
    CheckInt(RWCPReady(oOther, oPet), FALSE, "another player can't");
    CheckInt(RWCPOrder(oPC, oPet, "companion:stay"), TRUE, "told to stay");
    CheckInt(GetLocalInt(oPet, "NW_ASSOCIATE_MASTER") & 0x08000000 ? TRUE : FALSE, TRUE, "they stand their ground");
    CheckInt(RWCPOrder(oPC, oPet, "companion:follow"), TRUE, "told to follow");
    CheckInt(GetLocalInt(oPet, "NW_ASSOCIATE_MASTER") & 0x08000000 ? TRUE : FALSE, FALSE, "they follow again");
    CheckInt(RWCPOrder(oPC, oPet, "cpinv:0"), FALSE, "nothing else is accepted");
    CheckInt(RWCPOrder(oOther, oPet, "companion:stay"), FALSE, "another player can't order them around");
    DeleteLocalInt(GetModule(), "rw_cp_enabled");
    DestroyObject(oPet);
}

void main()
{
    object oModule = GetModule();
    CheckInt(RWOn(), FALSE, "henchman AI is off unless the server asks for it");
    CheckString(GetLocalString(oModule, "rw_session"), "", "no session was started");
    ExecuteScript("rw_tick", oModule);
    CheckInt(GetLocalInt(oModule, "rw_tick"), 0, "the timer does nothing while it's off");

    object oPC = MakePC();
    object oOther = MakePC();
    oTomi = CreateObject(OBJECT_TYPE_CREATURE, "hen_tomi", GetLocation(oPC));
    RWHandleChat(oPC, "Tomi, hello");
    Check(!GetIsObjectValid(GetLocalObject(oPC, "rw_talk_target")), "talking to a henchman does nothing while it's off");
    CheckInt(GetLocalInt(oModule, "rw_sequence"), 0, "nothing is sent while it's off");

    SetLocalString(oTomi, "rw_id", "hen_tomi");
    Addressed("Tomi, who are you?", TRUE);
    Addressed("tomi who are you?", TRUE);
    Addressed("Hello Tomi!", TRUE);
    Addressed("Hey, Tomi, how are things?", TRUE);
    Addressed("Hello Tomi! Well met.", TRUE);
    Addressed("Tomi! Over here", TRUE);
    Addressed("Hello Tomison! Well met.", FALSE);
    Addressed("Tomi", TRUE);
    Addressed("I saw Tomi earlier", FALSE);
    Addressed("Tomison, wait", FALSE);
    Addressed("hello", FALSE);
    Addressed("", FALSE);

    SetLocalObject(oModule, "rw_npc_hen_tomi", oTomi);
    CheckInt(FloatToInt(RWHearingRange()), 20, "henchmen hear Talk up to 20 metres away");
    CheckInt(RWCanHear(oPC, oTomi, RWHearingRange()), TRUE, "a player close by can talk to them");
    SetLocalInt(oPC, "rw_off", TRUE);
    CheckInt(RWPlayerAIOff(oPC), TRUE, "Player Options can turn it off for one player");
    CheckInt(RWCanHear(oPC, oTomi, RWHearingRange()), FALSE, "then henchmen don't hear them");
    DeleteLocalInt(oPC, "rw_off");
    DeleteLocalObject(oModule, "rw_npc_hen_tomi");

    Check(!GetIsObjectValid(RWLeader(oTomi)), "nobody can give orders to a henchman who isn't hired");
    AddHenchman(oPC, oTomi);
    Check(RWLeader(oTomi) == oPC, "whoever hired them can give orders");
    AddToParty(oPC, oOther);
    Check(RWLeader(oTomi) == oPC, "the party leader can't");

    SetLocalObject(oModule, "rw_npc_hen_tomi", oTomi);
    CheckInt(RWPartyCanHear(oPC, oTomi), TRUE, "whoever hired them can talk in party chat");
    CheckInt(RWPartyCanHear(oOther, oTomi), TRUE, "so can the rest of the party, from anywhere");
    RemoveFromParty(oOther);
    CheckInt(RWPartyCanHear(oOther, oTomi), FALSE, "but not someone who left the party");
    AddToParty(oOther, oPC);
    DeleteLocalObject(oModule, "rw_npc_hen_tomi");

    CheckString(RWSpokenPunctuation("<cABC>Hi <CUSTOM1></c>"), "cABCHi CUSTOM1/c", "answers can't carry colours or tokens");

    // This runs while handling chat. A script that goes over the limit is stopped, and so is whatever called it.
    int nBefore = NWNX_Util_GetInstructionsExecuted();
    CheckInt(StoryStage(oPC), 0, "a quest they don't have isn't mentioned");
    int nUsed = NWNX_Util_GetInstructionsExecuted() - nBefore;
    Check(nUsed < NWNX_Util_GetInstructionLimit() / 10, "reading the journal takes under a tenth of what a script may do", "used " + IntToString(nUsed));
    CheckString(sSpeakerIs, GetGender(oPC) == GENDER_FEMALE ? "a woman" : "a man", "Tomi knows whether to say m'lord or m'lady");
    SetQuestEntry(oPC, "q_auril", 1);
    CheckInt(StoryStage(oPC), 1, "an active quest is read from the journal");
    SetQuestEntry(oPC, "q_auril", 2);
    CheckInt(StoryStage(oPC), 2, "only the current entry is read");
    SetQuestEntry(oPC, "q_auril", 3);
    CheckInt(StoryStage(oPC), 0, "a finished quest isn't mentioned");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "q_auril"), 3, "reading the journal changes nothing");

    Familiar(oPC, oOther);
    RemoveHenchman(oPC, oTomi);
    DestroyObject(oTomi);
    RemovePC(oOther);
    RemovePC(oPC);
    EndSuite();
}
