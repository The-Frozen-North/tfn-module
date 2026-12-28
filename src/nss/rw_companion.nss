// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Familiars that talk. Only to their owner, and only about talking, following and staying.
#include "rw_core"
#include "rw_address"

object RWCPFind(object owner)
{
    return GetAssociate(ASSOCIATE_TYPE_FAMILIAR,owner);
}
string RWCPOwnerKey(object owner) {return GetPCPublicCDKey(owner)+":"+GetName(owner);}

// Answers carry the token and sequence they were asked with, so a late one is dropped.
void RWCPInvalidate(object owner)
{
    SetLocalString(owner,"rw_cp_token",IntToString(Random(2000000000))+"_"+IntToString(Random(2000000000)));
    SetLocalInt(owner,"rw_cp_sequence",GetLocalInt(owner,"rw_cp_sequence")+1);
}
void RWCPEndTalk(object owner)
{
    if(GetLocalInt(owner,"rw_cp_talk_until"))RWCPInvalidate(owner);
    DeleteLocalObject(owner,"rw_cp_talk_target");
    DeleteLocalObject(owner,"rw_cp_talk_area");
    DeleteLocalInt(owner,"rw_cp_talk_until");
    DeleteLocalString(owner,"rw_cp_talk_policy");
    DeleteLocalInt(owner,"rw_cp_party");
}
int RWCPReady(object owner,object familiar)
{
    return GetLocalInt(GetModule(),"rw_cp_enabled")
        && GetIsPC(owner) && !GetIsDM(owner) && !GetIsDead(owner) && !RWPlayerAIOff(owner)
        && GetIsObjectValid(familiar) && RWCPFind(owner)==familiar && GetMaster(familiar)==owner
        && !GetIsDead(familiar) && !GetIsDMPossessed(familiar) && !GetIsPossessedFamiliar(familiar)
        && !GetIsInCombat(familiar) && !GetIsInCombat(owner) && GetCommandable(familiar)
        && !IsInConversation(owner) && !IsInConversation(familiar)
        && GetArea(familiar)==GetArea(owner);
}
int RWCPNear(object owner,object familiar,float range)
{
    return GetDistanceBetween(owner,familiar)<=range && LineOfSightObject(owner,familiar);
}

json RWCPEvent(string kind,object owner,object familiar)
{
    json e=RWBase(kind,OBJECT_INVALID);
    e=JsonObjectSet(e,"owner",JsonString(RWCPOwnerKey(owner)));
    e=JsonObjectSet(e,"object",JsonString(ObjectToString(familiar)));
    e=JsonObjectSet(e,"name",JsonString(GetName(familiar)));
    e=JsonObjectSet(e,"creature",JsonString("familiar:"+IntToString(GetFamiliarCreatureType(owner))));
    e=JsonObjectSet(e,"species",JsonString(GetResRef(familiar)));
    e=JsonObjectSet(e,"token",JsonString(GetLocalString(owner,"rw_cp_token")));
    e=JsonObjectSet(e,"sequence",JsonInt(GetLocalInt(owner,"rw_cp_sequence")));
    e=JsonObjectSet(e,"opted_in",JsonInt(TRUE));
    return JsonObjectSet(e,"active",JsonInt(RWCPReady(owner,familiar)));
}

int RWCPCurrentTalk(object owner,object familiar)
{
    if(!GetLocalInt(owner,"rw_cp_talk_until"))return FALSE;
    if(!RWCPReady(owner,familiar) || GetLocalObject(owner,"rw_cp_talk_target")!=familiar
        || GetLocalObject(owner,"rw_cp_talk_area")!=GetArea(owner)
        || GetLocalInt(owner,"rw_cp_talk_until")<=GetLocalInt(GetModule(),"rw_tick")
        || GetLocalString(owner,"rw_cp_talk_policy")!=GetLocalString(GetModule(),"rw_talk_revision")
        || (!GetLocalInt(owner,"rw_cp_party") && !RWCPNear(owner,familiar,RWHearingRange())))
    {RWCPEndTalk(owner);return FALSE;}
    return TRUE;
}
void RWCPBeginTalk(object owner,object familiar,int bParty=FALSE)
{
    RWEndTalk(owner);
    SetLocalInt(owner,"rw_cp_party",bParty);
    SetLocalObject(owner,"rw_cp_talk_target",familiar);
    SetLocalObject(owner,"rw_cp_talk_area",GetArea(owner));
    SetLocalInt(owner,"rw_cp_talk_until",GetLocalInt(GetModule(),"rw_tick")+RWTalkTimeout());
    SetLocalString(owner,"rw_cp_talk_policy",GetLocalString(GetModule(),"rw_talk_revision"));
}

// Once a second, but only while somebody is talking to their familiar. The service
// won't answer without a recent state.
void RWCPTick(object owner)
{
    object familiar=RWCPFind(owner);
    if(RWCPCurrentTalk(owner,familiar))RWEmit(RWCPEvent("companion_state",owner,familiar));
}

int RWCPOrder(object owner,object familiar,string verb)
{
    if(!RWCPReady(owner,familiar) || (verb!="companion:follow" && verb!="companion:stay"))return FALSE;
    SetLocalString(familiar,"rw_cp_order",verb);
    DeleteLocalInt(familiar,"rw_cp_order_ok");
    ExecuteScript("rw_cp_order",familiar);
    int ok=GetLocalInt(familiar,"rw_cp_order_ok");
    DeleteLocalString(familiar,"rw_cp_order");DeleteLocalInt(familiar,"rw_cp_order_ok");
    return ok;
}
int RWCPNamed(object familiar,string text)
{
    if(!GetIsObjectValid(familiar))return FALSE;
    string exact=RWTrimAddress(text), address=RWAddress(text);
    if(RWNameMatch(address,exact,familiar))return TRUE;
    string name=RWTrimAddress(GetName(familiar)), shortName=RWShortName(name);
    return RWStartsWithName(exact,name) || RWStartsWithName(exact,shortName)
        || RWStartsWithName(address,name) || RWStartsWithName(address,shortName);
}

// Send a line to the owner's familiar. FALSE when it can't listen right now.
// In party chat (bParty) distance and line of sight don't matter, and it answers there.
int RWCPSend(object owner,object familiar,string text,int bParty=FALSE)
{
    if(!RWCPReady(owner,familiar) || (!bParty && !RWCPNear(owner,familiar,RWHearingRange())))return FALSE;
    RWCPInvalidate(owner);
    RWCPBeginTalk(owner,familiar,bParty);
    json e=RWCPEvent("companion_chat",owner,familiar);
    DeleteLocalInt(familiar,"rw_perception_tick");
    e=JsonObjectSet(e,"surroundings",RWSurroundings(familiar));
    e=JsonObjectSet(e,"perception_protocol",JsonInt(3));
    e=JsonObjectSet(e,"perception_tick",JsonInt(GetLocalInt(familiar,"rw_perception_tick")));
    e=JsonObjectSet(e,"perception_truncated",JsonInt(GetLocalInt(familiar,"rw_perception_truncated")));
    e=JsonObjectSet(e,"self_condition",JsonString(RWVisibleCondition(familiar)));
    e=JsonObjectSet(e,"area",JsonString(GetName(GetArea(familiar))));
    e=JsonObjectSet(e,"story",RWStory(owner));
    RWEmit(JsonObjectSet(e,"text",JsonString(text)));
    return TRUE;
}

void RWCPReply(json cmd)
{
    object familiar=StringToObject(RWS(cmd,"object"));object owner=GetMaster(familiar);
    string verb=RWS(cmd,"action"),text=RWS(cmd,"text");
    int ok=RWCPCurrentTalk(owner,familiar) && RWCPOwnerKey(owner)==RWS(cmd,"owner")
        && GetLocalString(owner,"rw_cp_token")==RWS(cmd,"token")
        && GetLocalInt(owner,"rw_cp_sequence")==RWI(cmd,"sequence")
        && GetLocalString(owner,"rw_cp_ack")!=RWS(cmd,"request")
        && text!="" && GetStringLength(text)<=1000;
    if(ok && verb!="")ok=RWCPOrder(owner,familiar,verb);
    if(ok)
    {
        SetLocalString(owner,"rw_cp_ack",RWS(cmd,"request"));
        ok=GetLocalInt(owner,"rw_cp_party") ? RWPartySpeak(text,familiar,owner) : RWSpeakTo(text,familiar,owner);
    }
    json ack=JsonObjectSet(cmd,"kind",JsonString("companion_ack"));
    RWEmit(JsonObjectSet(ack,"ok",JsonInt(ok)));
}
