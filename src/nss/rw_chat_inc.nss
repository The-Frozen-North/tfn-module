// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
#include "rw_companion"

int RWOtherPlayerNear(object speaker)
{
    object pc=GetFirstPC();
    while(GetIsObjectValid(pc))
    {
        if(pc!=speaker && !GetIsDM(pc) && GetArea(pc)==GetArea(speaker)
            && GetDistanceBetween(pc,speaker)<=RW_OTHERS_RANGE)return TRUE;
        pc=GetNextPC();
    }
    return FALSE;
}

// The NPC this line is for, or OBJECT_INVALID. Saying a name starts talking to
// them. After that you can leave the name out, unless another player is close enough
// that you might be talking to them instead.
object RWChatTarget(object speaker, string text)
{
    DeleteLocalInt(speaker, "rw_named_other");
    object target = OBJECT_INVALID;
    string address = RWAddress(text);
    string exact = RWTrimAddress(text);
    int matches=0, knownOther=FALSE;
    string left=RW_NPCS;
    while(left!="")
    {
        int comma=FindSubString(left,",");
        object npc=RWFind(GetStringLeft(left,comma));
        left=GetSubString(left,comma+1,GetStringLength(left));
        if(!GetIsObjectValid(npc) || !RWNameMatch(address,exact,npc))continue;
        knownOther=TRUE;
        if(!RWCanHear(speaker,npc,RWHearingRange()))continue;
        matches++;target=npc;
    }
    // Addressing an actual nearby player must not leak into the selected NPC conversation.
    object pc=GetFirstPC();
    while(GetIsObjectValid(pc))
    {
        if(pc!=speaker && GetArea(pc)==GetArea(speaker) && GetDistanceBetween(pc,speaker)<=RWHearingRange()
            && RWNameMatch(address,exact,pc)) {knownOther=TRUE;matches++;target=OBJECT_INVALID;}
        pc=GetNextPC();
    }
    if(knownOther)SetLocalInt(speaker, "rw_named_other", TRUE);
    if(matches>1) {RWEndTalk(speaker);return OBJECT_INVALID;}
    if (GetIsObjectValid(target))
    {
        if (!RWDirectAddress() && RWCurrentTalk(speaker) != target)
        { RWEndTalk(speaker); return OBJECT_INVALID; }
        if (RWBeginTalk(speaker, target))return target;
        return OBJECT_INVALID;
    }
    // Unknown comma clauses such as "Yes, thank you" are ordinary follow-up speech.
    // A colon address or a recognized other character still explicitly changes the target.
    if (knownOther || (address!="" && FindSubString(text,":")>=0))
    { RWEndTalk(speaker);return OBJECT_INVALID; }
    target = RWCurrentTalk(speaker);
    if (GetIsObjectValid(target))
    {
        if (RWOtherPlayerNear(speaker) || !RWCanHear(speaker,target,RWFollowupRange(speaker,target))) return OBJECT_INVALID;
        RWBeginTalk(speaker,target);
    }
    return target;
}

// A player said something in Talk. Tells, party, shouts and DM chat never get here.
void RWHandleChat(object speaker, string text)
{
    object m = GetModule();
    if (!RWOn() || !GetIsPC(speaker) || GetIsDM(speaker) || GetIsDMPossessed(speaker)
        || GetIsPossessedFamiliar(speaker) || GetIsDead(speaker)) return;
    // They turned it off in Player Options, so nothing they say goes anywhere.
    if (RWPlayerAIOff(speaker)) { RWEndTalk(speaker); RWCPEndTalk(speaker); return; }
    string end = RWTrimAddress(text);
    if (end == "goodbye" || end == "bye" || end == "farewell") { RWEndTalk(speaker);RWCPEndTalk(speaker);return; }
    // Commands and out of character talk stay out of it.
    if (end == "" || FindSubString("/([!", GetStringLeft(text, 1)) >= 0 || GetStringLength(text) > 1000) return;
    object familiar = RWCPFind(speaker);
    if (RWCPNamed(familiar, text) && RWCPSend(speaker, familiar, text)) return;
    object npc = RWChatTarget(speaker, text);
    // Still talking to their familiar, unless that line was for somebody else.
    if (RWCPCurrentTalk(speaker, familiar))
    {
        if (GetIsObjectValid(npc) || GetLocalInt(speaker, "rw_named_other")
            || (RWAddress(text) != "" && FindSubString(text, ":") >= 0)) RWCPEndTalk(speaker);
        else
        {
            if (!RWOtherPlayerNear(speaker) && RWCPNear(speaker, familiar, RWCloseRange())) RWCPSend(speaker, familiar, text);
            return;
        }
    }
    if (!GetIsObjectValid(npc) || GetIsDMPossessed(npc) || GetLocalString(npc, "rw_mode") != "auto") return;
    // The service only answers when it knows how they're doing right now.
    RWState(npc);
    json payload = RWBase("chat", npc);
    payload = JsonObjectSet(payload, "conversation_revision", JsonString(GetLocalString(m,"rw_talk_revision")));
    int sequence = GetLocalInt(m, "rw_sequence") + 1;
    SetLocalInt(m, "rw_sequence", sequence);
    payload = JsonObjectSet(payload, "event_id", JsonString(GetLocalString(m, "rw_session") + ":" + IntToString(sequence)));
    SetLocalString(npc,"rw_enc_chat_event",RWS(payload,"event_id"));
    SetLocalObject(npc,"rw_enc_chat_pc",speaker);
    if(RWLeader(npc)==speaker)
    {
        payload=JsonObjectSet(payload,"story",RWStory(speaker));
        SetLocalString(npc,"rwo_job","offer");ExecuteScript("rw_orders",npc);
        string field=GetLocalString(npc,"rwo_view");
        if(field!="")payload=JsonObjectSet(payload,"field_orders",JsonParse(field));
        DeleteLocalString(npc,"rwo_view");
        SetLocalString(npc,"rw_item_job","offer");ExecuteScript("rw_item_ai",npc);
        string personal=GetLocalString(npc,"rw_item_view");
        if(personal!="")payload=JsonObjectSet(payload,"personal_items",JsonParse(personal));
        DeleteLocalString(npc,"rw_item_view");
    }
    // Only used to keep each player's memories apart. The service hashes it.
    payload = JsonObjectSet(payload, "player", JsonString(GetPCPublicCDKey(speaker) + ":" + GetName(speaker)));
    payload = JsonObjectSet(payload, "listener", JsonString(ObjectToString(speaker)));
    payload = JsonObjectSet(payload, "text", JsonString(text));
    payload = JsonObjectSet(payload, "speech_format", JsonInt(1));
    RWEmit(payload);
}
