// The once-ever offer to turn AI talk on when a player hires their first henchman.
#include "nw_inc_nui"

int HenchmanAIAsked(object oPC)
{
    return GetCampaignInt(GetPCPublicCDKey(oPC, TRUE), "option_rw_asked");
}

void SetHenchmanAITalk(object oPC, int bOff)
{
    string sKey = GetPCPublicCDKey(oPC, TRUE);
    if (bOff) SetCampaignInt(sKey, "option_rw_off", TRUE);
    else DeleteCampaignVariable(sKey, "option_rw_off");

    // Keep the answer and rw_talk_inc's cache in step.
    SetLocalInt(oPC, "rw_off", bOff);
    SetLocalInt(oPC, "rw_off_loaded", TRUE);
}

int ShowHenchmanAIOffer(object oHench)
{
    object oPC = GetMaster(oHench);
    if (!GetIsPC(oPC)) return FALSE;
    if (!GetLocalInt(GetModule(), "rw_on")) return FALSE;
    if (HenchmanAIAsked(oPC)) return FALSE;

    string sText = GetName(oHench) + " can answer you in Talk if you turn AI on. "
        + "What you say to them goes to the AI.\n\n"
        + "You can change this any time in Player Options, under \"NPCs Talk With AI\".";

    json jCol = JsonArray();
    json jText = NuiWidth(NuiHeight(NuiText(JsonString(sText), FALSE, NUI_SCROLLBARS_NONE), 130.0), 360.0);
    jCol = JsonArrayInsert(jCol, jText);

    json jRow = JsonArray();
    jRow = JsonArrayInsert(jRow, NuiSpacer());
    jRow = JsonArrayInsert(jRow, NuiWidth(NuiHeight(NuiId(NuiButton(JsonString("Turn it on")), "turn_on"), 35.0), 130.0));
    jRow = JsonArrayInsert(jRow, NuiSpacer());
    jRow = JsonArrayInsert(jRow, NuiWidth(NuiHeight(NuiId(NuiButton(JsonString("Leave it off")), "leave_off"), 35.0), 130.0));
    jRow = JsonArrayInsert(jRow, NuiSpacer());
    jCol = JsonArrayInsert(jCol, NuiRow(jRow));

    json jWindow = NuiWindow(
        NuiCol(jCol),
        JsonString("Talk with " + GetName(oHench) + "?"),
        NuiRect(-1.0, -1.0, 400.0, 220.0),
        JsonBool(FALSE),
        JsonBool(FALSE),
        JsonBool(FALSE),
        JsonBool(FALSE),
        JsonBool(TRUE));

    int nToken = NuiCreate(oPC, jWindow, "hen_ai_ask");
    if (nToken <= 0) return FALSE;

    SetLocalString(oPC, "hen_ai_name", GetName(oHench));
    SetCampaignInt(GetPCPublicCDKey(oPC, TRUE), "option_rw_asked", TRUE);
    return TRUE;
}

void AnswerHenchmanAIOffer(object oPC, int nToken, string sElement)
{
    string sName = GetLocalString(oPC, "hen_ai_name");
    if (sElement == "turn_on")
    {
        SetHenchmanAITalk(oPC, FALSE);
        NuiDestroy(oPC, nToken);
        SendMessageToPC(oPC, sName + " can answer you with AI now. You can turn it off again in Player Options.");
    }
    else if (sElement == "leave_off")
    {
        SetHenchmanAITalk(oPC, TRUE);
        NuiDestroy(oPC, nToken);
        SendMessageToPC(oPC, sName + " won't answer with AI. You can turn it on later in Player Options.");
    }
}
