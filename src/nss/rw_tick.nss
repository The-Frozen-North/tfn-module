// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Once a second while Role Weaver is on.
#include "rw_companion"
#include "rw_health"

// Each delayed job has a separate NWScript instruction budget. Drop work
// from a previous tick if a busy server has already started the next one.
int RWTickCurrent(int tick)
{
    return RWOn() && GetLocalInt(GetModule(),"rw_tick")==tick;
}

void RWAnnounce(int tick)
{
    if(!RWTickCurrent(tick))return;
    json hello = RWBase("hello", OBJECT_INVALID);
    hello = JsonObjectSet(hello,"conversation_protocol",JsonInt(2));
    hello = JsonObjectSet(hello,"conversation",RWConversationPolicy());
    hello = JsonObjectSet(hello,"conversation_revision",JsonString(GetLocalString(GetModule(),"rw_talk_revision")));
    hello = JsonObjectSet(hello,"actions_protocol",JsonInt(6));
    hello = JsonObjectSet(hello,"companion_protocol",JsonInt(1));
    hello = JsonObjectSet(hello,"companion_admin_protocol",JsonInt(1));
    hello = JsonObjectSet(hello,"companion_enabled",JsonInt(GetLocalInt(GetModule(),"rw_cp_enabled")));
    hello = JsonObjectSet(hello,"companion_generation",JsonString(GetLocalString(GetModule(),"rw_cpp_generation")));
    RWEmit(RWHealth(hello));
    object pc=GetFirstPC();
    while(GetIsObjectValid(pc))
    {
        if(GetLocalInt(pc,"rw_cp_talk_until"))RWCPTick(pc);
        pc=GetNextPC();
    }
}

void RWActorStep(string id,int tick)
{
    if(!RWTickCurrent(tick))return;
    object npc=RWFind(id);
    if(!GetIsObjectValid(npc))
    {
        // Anyone who respawns has the same tag, so this picks up the new one.
        npc=GetObjectByTag(id);
        if(GetIsObjectValid(npc) && GetObjectType(npc)==OBJECT_TYPE_CREATURE && GetResRef(npc)==id)RWBind(npc,id);
        return;
    }
    // A traveller's old sight map is invalid as soon as they change areas.
    if(GetLocalObject(npc,"rw_last_scan_area")!=GetArea(npc))
    {
        SetLocalObject(npc,"rw_last_scan_area",GetArea(npc));
        DeleteLocalInt(npc,"rw_perception_tick");
    }
    // The AI stays quiet while a DM is playing them.
    if(GetIsDMPossessed(npc))
    {
        if(GetLocalString(npc,"rw_mode")!="dm")RWMode(npc,"dm");
    }
    else if(GetLocalString(npc,"rw_mode")=="dm")
    {
        string mode=GetLocalString(GetModule(),"rw_mode_"+id);
        RWMode(npc,mode==""?"auto":mode);
    }
    if(GetLocalInt(npc,"rwo_busy"))ExecuteScript("rw_orders",npc);
    if(GetLocalInt(npc,"rw_use_pending"))ExecuteScript("rw_item_ai",npc);
    RWState(npc);
}

int RWSay(object npc,json cmd)
{
    object listener=StringToObject(RWS(cmd,"listener"));
    string speech=RWS(cmd,"text");
    // They answer in the channel they were spoken to in.
    int party=GetIsPC(listener) && GetLocalInt(listener,"rw_talk_party") && GetLocalObject(listener,"rw_talk_target")==npc;
    if(GetLocalString(npc,"rw_mode")!="auto" || GetIsDMPossessed(npc) || GetIsDead(npc) || GetIsInCombat(npc)
        || !GetIsPC(listener) || (party ? !RWPartyCanHear(listener,npc) : !RWCanHear(listener,npc,RWHearingRange()))
        || RWS(cmd,"conversation_revision")!=GetLocalString(GetModule(),"rw_talk_revision")
        || GetStringLength(speech)<1 || GetStringLength(speech)>1000
        || !(party ? RWPartySpeak(speech,npc,listener) : RWSpeakTo(speech,npc,listener)))return FALSE;
    if(RWS(cmd,"order_action")!="")
    {
        SetLocalString(npc,"rwo_cmd",JsonDump(cmd));SetLocalString(npc,"rwo_job","start");
        ExecuteScript("rw_orders",npc);
    }
    if(RWS(cmd,"item_action")!="")
    {
        SetLocalString(npc,"rw_item_cmd",JsonDump(cmd));SetLocalString(npc,"rw_item_job","commit");
        ExecuteScript("rw_item_ai",npc);
    }
    return TRUE;
}

// Greet, bow or salute. PlayAnimation leaves whatever they're doing alone, so a hired
// henchman keeps following.
int RWGesture(object npc,json cmd)
{
    int animation=-1;
    if(RWS(cmd,"target")=="greet")animation=ANIMATION_FIREFORGET_GREETING;
    if(RWS(cmd,"target")=="bow")animation=ANIMATION_FIREFORGET_BOW;
    if(RWS(cmd,"target")=="salute")animation=ANIMATION_FIREFORGET_SALUTE;
    object listener=StringToObject(RWS(cmd,"listener"));
    if(animation<0 || RWS(cmd,"world")!=RWWorld() || GetLocalString(npc,"rw_mode")!="auto" || GetIsDMPossessed(npc)
        || GetIsDead(npc) || GetIsInCombat(npc) || GetLocalInt(npc,"rwo_busy") || GetLocalInt(npc,"rw_use_pending")
        || !GetIsPC(listener) || !RWCanHear(listener,npc,RWHearingRange()))return FALSE;
    if(GetCurrentAction(npc)==ACTION_INVALID)AssignCommand(npc,SetFacingPoint(GetPosition(listener)));
    AssignCommand(npc,PlayAnimation(animation));
    SetLocalString(npc,"rw_action_request",RWS(cmd,"request"));
    SetLocalString(npc,"rw_action_status","completed");
    return TRUE;
}

// A command only counts for this server run and this body, and only for 5 seconds.
int RWCommand(json cmd,int tick)
{
    object m=GetModule();
    string kind=RWS(cmd,"kind");
    int fresh=RWS(cmd,"session")==GetLocalString(m,"rw_session") && RWI(cmd,"expires")>=tick && RWI(cmd,"expires")<=tick+5;
    if(!fresh)return FALSE;
    if(kind=="conversation_settings")
        return RWS(cmd,"world")==RWWorld() && RWApplyConversationPolicy(JsonObjectGet(cmd,"settings"),RWS(cmd,"revision"));

    if(kind=="companion_config")
    {
        if(RWS(cmd,"world")!=RWWorld())return FALSE;
        SetLocalInt(m,"rw_cp_enabled",RWI(cmd,"enabled")==1);
        SetLocalString(m,"rw_cpp_generation",RWS(cmd,"preferences_generation"));
        return TRUE;
    }

    object npc=RWFind(RWS(cmd,"npc"));
    if(!GetIsObjectValid(npc) || RWI(cmd,"epoch")!=GetLocalInt(npc,"rw_epoch"))return FALSE;
    if(kind=="say")return RWSay(npc,cmd);
    if(kind=="mode")
    {
        string mode=RWS(cmd,"mode");
        if((mode!="auto" && mode!="paused") || GetIsDMPossessed(npc))return FALSE;
        SetLocalString(m,"rw_mode_"+RWS(cmd,"npc"),mode);
        RWMode(npc,mode);
        return TRUE;
    }
    // Orders given in a fight skip the talking.
    if(RWS(cmd,"conversation_revision")!=GetLocalString(m,"rw_talk_revision"))return FALSE;
    if(kind=="controlled_action")return RWS(cmd,"action")=="gesture" && RWGesture(npc,cmd);
    if(kind=="field_order")
    {
        SetLocalString(npc,"rwo_cmd",JsonDump(cmd));SetLocalString(npc,"rwo_job","start");
        ExecuteScript("rw_orders",npc);
        return GetLocalInt(npc,"rwo_busy")!=0;
    }
    if(kind=="item_order")
    {
        DeleteLocalInt(npc,"rw_item_ok");
        SetLocalString(npc,"rw_item_cmd",JsonDump(cmd));SetLocalString(npc,"rw_item_job","commit");
        ExecuteScript("rw_item_ai",npc);
        return GetLocalInt(npc,"rw_item_ok");
    }
    return FALSE;
}

// At most 16 commands a second, in order. Once the queue is empty the remaining
// batches skip Redis until the next heartbeat.
void RWCommandBatch(int tick)
{
    object m=GetModule();
    if(!RWTickCurrent(tick) || GetLocalInt(m,"rw_queue_drained")==tick)return;
    int i;
    for (i = 0; i < 4; i++)
    {
        int result = NWNX_Redis_LPOP(RWKey("commands"));
        if (NWNX_Redis_GetResultType(result) != NWNX_REDIS_RESULT_STRING)
        {
            SetLocalInt(m,"rw_queue_drained",tick);
            return;
        }
        json cmd = JsonParse(NWNX_Redis_GetResultAsString(result));
        if(RWS(cmd,"kind")=="companion_reply")
        {
            // Sends its own answer back.
            if(RWS(cmd,"world")==RWWorld() && RWS(cmd,"session")==GetLocalString(m,"rw_session")
                && RWI(cmd,"expires")>=tick && RWI(cmd,"expires")<=tick+5)RWCPReply(cmd);
            continue;
        }
        int ok = RWCommand(cmd,tick);
        if(RWS(cmd,"request")=="")continue;
        json ack = RWBase("ack", RWFind(RWS(cmd,"npc")));
        ack = JsonObjectSet(ack, "request", JsonString(RWS(cmd, "request")));
        ack = JsonObjectSet(ack, "ok", JsonInt(ok));
        RWEmit(ack);
    }
}

void main()
{
    object m=GetModule();
    if(OBJECT_SELF!=m || !RWOn())return;
    // Arm the next heartbeat before doing any work that can fail. Never
    // run an area scan, Redis call or world hook in this scheduling script.
    DelayCommand(1.0, ExecuteScript("rw_tick", m));
    int tick=GetLocalInt(m,"rw_tick")+1;
    SetLocalInt(m,"rw_tick",tick);
    DelayCommand(0.0,RWAnnounce(tick));

    int i=0;
    string left=RW_NPCS;
    while(left!="")
    {
        int comma=FindSubString(left,",");
        DelayCommand(0.02+0.03*IntToFloat(i%16),RWActorStep(GetStringLeft(left,comma),tick));
        left=GetSubString(left,comma+1,GetStringLength(left));
        i++;
    }
    for(i=0;i<4;i++)DelayCommand(0.54+0.05*IntToFloat(i),RWCommandBatch(tick));
}
