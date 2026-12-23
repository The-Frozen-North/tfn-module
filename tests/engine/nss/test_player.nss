// Does a TestPlayer behave like a player as far as our scripts can tell?
#include "inc_test"
#include "inc_sql"

void main()
{
    object oPC = MakeCreature();
    Check(!GetIsPC(oPC), "a plain creature is not a PC");
    int nId = NWNX_TestPlayer_Attach(oPC, "Someone", "ABCDEFGH");
    Check(nId > 0, "attach returns a player id");
    Check(GetIsPC(oPC), "GetIsPC");
    CheckString(GetPCPlayerName(oPC), "Someone", "GetPCPlayerName");
    CheckString(GetPCPublicCDKey(oPC), "ABCDEFGH", "GetPCPublicCDKey");
    Check(GetFirstPC() == oPC, "GetFirstPC finds it");
    CheckInt(NWNX_TestPlayer_GetCount(), 1, "one test player");

    SetXP(oPC, 3000);
    CheckInt(GetXP(oPC), 3000, "XP can be set");
    int nGold = GetGold(oPC);
    GiveGoldToCreature(oPC, 50);
    CheckInt(GetGold(oPC) - nGold, 50, "gold can be given");
    Check(GetIsObjectValid(CreateItemOnObject("nw_wswdg001", oPC)), "items can be given");

    SQLocalsPlayer_SetInt(oPC, "test", 7);
    CheckInt(SQLocalsPlayer_GetInt(oPC, "test"), 7, "saved values work");

    AddJournalQuestEntry("q_wailing", 1, oPC, FALSE, FALSE, TRUE);
    CheckInt(GetLocalInt(oPC, "NW_JOURNAL_ENTRYq_wailing"), 1, "journal entries work");

    NWNX_TestPlayer_ClearMessages(oPC);
    SendMessageToPC(oPC, "hello");
    FloatingTextStringOnCreature("hello", oPC, FALSE);
    Report("INFO", "messages counted after SendMessageToPC and floating text",
        "major 9: " + IntToString(NWNX_TestPlayer_GetMessageCount(oPC, 9)) + ", major 18: " + IntToString(NWNX_TestPlayer_GetMessageCount(oPC, 18)));

    object oSecond = MakePC();
    CheckInt(NWNX_TestPlayer_GetCount(), 2, "two test players at once");
    Check(GetPCPublicCDKey(oSecond) != GetPCPublicCDKey(oPC), "each has its own CD key");

    Check(NWNX_TestPlayer_Detach(oPC), "detach");
    Check(!GetIsPC(oPC), "detached creature is not a PC");
    DestroyObject(oPC);
    RemovePC(oSecond);
    CheckInt(NWNX_TestPlayer_GetCount(), 0, "no test players left");
    EndSuite();
}
