// The first henchman asks once, per account, whether to turn AI talk on.
#include "inc_test"
#include "inc_hench_ai"
#include "inc_henchman"

void main()
{
    object oModule = GetModule();
    object oPC = MakePC();
    object oHench = CreateObject(OBJECT_TYPE_CREATURE, "hen_tomi", TestLocation());
    Check(GetIsObjectValid(oHench), "the test henchman exists");
    SetMaster(oHench, oPC);
    string sKey = GetPCPublicCDKey(oPC, TRUE);

    SetLocalInt(oModule, "rw_on", FALSE);
    ExecuteScript("hen_ai_ask", oHench);
    CheckInt(GetCampaignInt(sKey, "option_rw_asked"), FALSE, "no offer while Role Weaver is off");
    CheckInt(NuiFindWindow(oPC, "hen_ai_ask"), 0, "no window while Role Weaver is off");

    SetLocalInt(oModule, "rw_on", TRUE);
    ExecuteScript("hen_ai_ask", oHench);
    int nToken = NuiFindWindow(oPC, "hen_ai_ask");
    Check(nToken > 0, "the first henchman opens the AI offer");
    CheckInt(GetCampaignInt(sKey, "option_rw_asked"), TRUE, "the offer is remembered on the account");

    ExecuteScript("hen_ai_ask", oHench);
    CheckInt(NuiFindWindow(oPC, "hen_ai_ask"), nToken, "a later hire doesn't open it again");
    CheckInt(HenchmanAIAsked(oPC), TRUE, "the account is marked as asked");

    CheckInt(GetCampaignInt(sKey, "option_rw_off"), FALSE, "AI talk starts on");
    AnswerHenchmanAIOffer(oPC, nToken, "leave_off");
    CheckInt(GetCampaignInt(sKey, "option_rw_off"), TRUE, "Leave it off turns AI talk off");
    CheckInt(GetLocalInt(oPC, "rw_off"), TRUE, "the player sees it off straight away");
    CheckInt(NuiFindWindow(oPC, "hen_ai_ask"), 0, "answering closes the window");

    AnswerHenchmanAIOffer(oPC, nToken, "turn_on");
    CheckInt(GetCampaignInt(sKey, "option_rw_off"), FALSE, "Turn it on clears the off option");
    CheckInt(GetLocalInt(oPC, "rw_off"), FALSE, "the player sees it on straight away");

    DeleteCampaignVariable(sKey, "option_rw_asked");
    DeleteCampaignVariable(sKey, "option_rw_off");
    ClearMaster(oHench, FALSE);
    DestroyObject(oHench);
    RemovePC(oPC);
    DeleteLocalInt(oModule, "rw_on");
    EndSuite();
}
