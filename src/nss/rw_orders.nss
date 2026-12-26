// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Things a hired henchman does when told to: open, unlock and disarm, cast and heal.
// Run once on directed chat, again on accepted speech, then only while busy.
#include "rw_locks"
#include "rw_cast"

int RWOReady(object n,object pc,int allowFight=FALSE)
{
    return RWOn() && GetIsPC(pc) && RWLeader(n)==pc && RWFind(GetLocalString(n,"rw_id"))==n
        && GetCommandable(n) && GetLocalString(n,"rw_mode")=="auto" && !GetIsDMPossessed(n) && !GetIsDead(n)
        && !GetIsDM(pc) && !GetIsDMPossessed(pc) && !GetIsDead(pc) && !GetIsPossessedFamiliar(pc)
        && (allowFight || (!GetIsInCombat(n) && !GetIsInCombat(pc))) && !IsInConversation(n) && !IsInConversation(pc)
        && !GetIsEnemy(n,pc) && GetArea(n)==GetArea(pc) && GetDistanceBetween(n,pc)<=RW_ORDER_RANGE+2.0
        && !GetLocalInt(n,"rw_use_pending");
}
json RWOAdd(object n,json rows,string kind,object o)
{
    string id=IntToString(JsonGetLength(rows));
    SetLocalObject(n,"rwo_ref"+id,o);
    SetLocalString(n,"rwo_type"+id,kind);
    json row=JsonObject();row=JsonObjectSet(row,"kind",JsonString(kind));
    row=JsonObjectSet(row,"name",JsonString(GetStringLeft(GetName(o),64)));
    row=JsonObjectSet(row,"metres",JsonInt(FloatToInt(GetDistanceBetween(n,o)+0.5)));
    if(kind=="trap")row=JsonObjectSet(row,"name",JsonString("Floor trap"));
    if(GetLocalObject(n,"rwo_focus")==o && GetLocalObject(n,"rwo_focus_pc")==GetLocalObject(n,"rw_enc_chat_pc")
        && GetLocalInt(n,"rwo_focus_until")>=GetLocalInt(GetModule(),"rw_tick"))
        row=JsonObjectSet(row,"focused",JsonInt(1));
    if(RWFieldPersonal(o))row=JsonObjectSet(row,"personal",JsonInt(1));
    row=JsonObjectSet(row,"open",JsonInt(GetIsOpen(o)));
    row=JsonObjectSet(row,"trap",JsonInt(RWFieldKnownTrap(n,GetLocalObject(n,"rw_enc_chat_pc"),o)));
    return JsonArrayInsert(rows,row);
}
void RWOOffer(object n,object pc,int tick)
{
    DeleteLocalString(n,"rwo_turn");DeleteLocalString(n,"rwo_view");
    if(!RWOReady(n,pc,TRUE))return;
    json view=JsonObject(),rows=JsonArray();
    if(GetLocalObject(n,"rwo_report_to")==pc && tick<=GetLocalInt(n,"rwo_report_until"))
        view=JsonObjectSet(view,"result",JsonString(GetLocalString(n,"rwo_report")));
    if(GetLocalInt(n,"rwo_busy"))
    {
        view=JsonObjectSet(view,"result",JsonString("Still working on your previous request."));
        SetLocalString(n,"rwo_view",JsonDump(view));return;
    }
    view=RWCView(n,pc,view);
    int i,doors=0,chests=0,traps=0;
    for(i=1;!RWI(view,"combat") && i<=64;i++)
    {
        object o=GetNearestObject(OBJECT_TYPE_DOOR|OBJECT_TYPE_PLACEABLE|OBJECT_TYPE_TRIGGER,n,i);
        if(!GetIsObjectValid(o) || GetDistanceBetween(n,o)>RW_ORDER_RANGE)break;
        int type=GetObjectType(o);
        if(type==OBJECT_TYPE_TRIGGER && traps<4 && RWFieldTarget(n,o))
        {rows=RWOAdd(n,rows,"trap",o);traps++;}
        else if(type==OBJECT_TYPE_DOOR && doors<5 && RWFieldTarget(n,o))
        {rows=RWOAdd(n,rows,"door",o);doors++;}
        else if(type==OBJECT_TYPE_PLACEABLE && chests<6 && RWFieldTarget(n,o))
        {rows=RWOAdd(n,rows,"chest",o);chests++;}
    }
    SetLocalInt(n,"rwo_count",JsonGetLength(rows));
    SetLocalInt(n,"rwo_expires",tick+45);
    SetLocalObject(n,"rwo_master",GetMaster(n));
    SetLocalString(n,"rwo_turn",GetLocalString(n,"rw_enc_chat_event"));
    view=JsonObjectSet(view,"targets",rows);SetLocalString(n,"rwo_view",JsonDump(view));
}
void RWOEnd(object n,object pc,string result,int restore=TRUE)
{
    DeleteLocalInt(n,"rwo_busy");
    if(restore)
    {
        AssignCommand(n,ClearAllActions(TRUE));
        object enemy=GetLocalObject(n,"rwc_resume");DeleteLocalObject(n,"rwc_resume");
        if(GetLocalInt(n,"rwo_stage")==3 && GetIsObjectValid(enemy) && !GetIsDead(enemy)
            && GetArea(n)==GetArea(enemy) && GetIsEnemy(enemy,n))AssignCommand(n,ActionAttack(enemy));
        else if(GetLocalInt(n,"rwo_follow") && !GetIsInCombat(n))AssignCommand(n,ActionForceFollowObject(GetMaster(n),3.0));
    }
    if(result!="" && GetIsPC(pc))
    {
        SetLocalObject(n,"rwo_report_to",pc);SetLocalString(n,"rwo_report",result);
        SetLocalInt(n,"rwo_report_until",GetLocalInt(GetModule(),"rw_tick")+120);
        SendMessageToPC(pc,GetName(n)+": "+result);
    }
}
void RWOTick(object n,int tick)
{
    object pc=GetLocalObject(n,"rwo_pc");
    int casting=GetLocalInt(n,"rwo_stage")==3;
    if(!RWOReady(n,pc,casting) || GetMaster(n)!=GetLocalObject(n,"rwo_master")
        || GetLocalInt(n,"rw_epoch")!=GetLocalInt(n,"rwo_epoch")
        || GetLocalString(GetModule(),"rw_session")!=GetLocalString(n,"rwo_session")
        || GetLastAssociateCommand(n)!=GetLocalInt(n,"rwo_prior"))
    {
        // Do not clear a player's newer order, possession or combat queue.
        if(GetLastAssociateCommand(n)==GetLocalInt(n,"rwo_prior") && !GetIsInCombat(n)
            && !GetIsDMPossessed(n) && !GetIsPossessedFamiliar(n) && GetLocalString(n,"rw_mode")=="auto")
            AssignCommand(n,ClearAllActions(TRUE));
        RWOEnd(n,pc,"",FALSE);return;
    }
    if(casting)
    {
        string outcome=RWCResult(n,pc,tick);
        if(outcome!="")RWOEnd(n,pc,outcome);
        return;
    }
    if(tick>=GetLocalInt(n,"rwo_busy")){RWOEnd(n,pc,"I couldn't finish that errand.");return;}
    object target=GetLocalObject(n,"rwo_target");
    string verb=GetLocalString(n,"rwo_verb");
    if(verb=="disarm" && GetLocalInt(n,"rw_field_phase")==1 && !GetIsObjectValid(target))
    {RWOEnd(n,pc,"The trap is gone now.");return;}
    if(!RWFieldVisible(n,target)){RWOEnd(n,pc,"I've lost sight of it.");return;}
    if((verb!="disarm" || GetObjectType(target)==OBJECT_TYPE_PLACEABLE) && GetDistanceBetween(n,target)>2.5)return;
    string result=RWFieldStep(n,pc,target,verb);
    if(result=="")return;
    if(result=="open")result="It's open.";
    RWOEnd(n,pc,result);
}
void RWOStart(object n,object pc,int tick,json cmd)
{
    string turn=RWS(cmd,"order_event"),choice=RWS(cmd,"order_action");
    int casting=GetStringLeft(choice,11)=="order:cast:" || GetStringLeft(choice,10)=="order:kit:";
    if(turn=="" || turn!=GetLocalString(n,"rwo_turn") || turn!=GetLocalString(n,"rw_enc_chat_event")
        || pc!=GetLocalObject(n,"rw_enc_chat_pc") || !RWOReady(n,pc,casting) || GetLocalInt(n,"rwo_busy")
        || GetLocalObject(n,"rwo_master")!=GetMaster(n) || tick>GetLocalInt(n,"rwo_expires"))return;
    DeleteLocalString(n,"rwo_turn");
    if(casting)
    {
        if(!RWCStart(n,pc,choice,tick))SendMessageToPC(pc,GetName(n)+": I can't do that right now.");
        return;
    }
    int i;
    for(i=0;i<GetLocalInt(n,"rwo_count");i++)
    {
        string k=IntToString(i),prefix="order:"+k+":";
        if(GetStringLeft(choice,GetStringLength(prefix))!=prefix)continue;
        string verb=GetStringRight(choice,GetStringLength(choice)-GetStringLength(prefix));
        object o=GetLocalObject(n,"rwo_ref"+k);
        string kind=GetLocalString(n,"rwo_type"+k);
        if(verb!="open" && verb!="unlock" && verb!="disarm")return;
        if(kind=="trap" && verb!="disarm")return;
        if(!RWFieldTarget(n,o) || (verb=="disarm" && kind!="chest" && !RWFieldKnownTrap(n,pc,o)))break;
        int current=GetCurrentAction(n);
        if(current!=ACTION_INVALID && current!=ACTION_FOLLOW && current!=ACTION_MOVETOPOINT
            && current!=ACTION_RANDOMWALK){SendMessageToPC(pc,GetName(n)+": Give me a moment first.");return;}
        if(kind=="chest" || kind=="door")
        {
            SetLocalObject(n,"rwo_focus",o);SetLocalObject(n,"rwo_focus_pc",pc);
            SetLocalInt(n,"rwo_focus_until",tick+90);
        }
        SetLocalInt(n,"rwo_busy",tick+30);SetLocalInt(n,"rwo_stage",0);SetLocalInt(n,"rw_field_phase",0);
        SetLocalInt(n,"rwo_epoch",GetLocalInt(n,"rw_epoch"));SetLocalString(n,"rwo_session",GetLocalString(GetModule(),"rw_session"));
        SetLocalInt(n,"rwo_prior",GetLastAssociateCommand(n));SetLocalInt(n,"rwo_follow",current==ACTION_FOLLOW);
        SetLocalObject(n,"rwo_pc",pc);SetLocalObject(n,"rwo_target",o);
        SetLocalString(n,"rwo_verb",verb);
        AssignCommand(n,ClearAllActions(TRUE));
        // Native disarm approaches the near edge. Never send the rogue to the centre of a trap.
        if(verb!="disarm" || kind=="chest")AssignCommand(n,ActionMoveToObject(o,TRUE,1.5));
        return;
    }
    SendMessageToPC(pc,GetName(n)+": I can't reach that now.");
}
void main()
{
    object n=OBJECT_SELF;int tick=GetLocalInt(GetModule(),"rw_tick");
    string job=GetLocalString(n,"rwo_job");DeleteLocalString(n,"rwo_job");
    if(job=="offer")RWOOffer(n,GetLocalObject(n,"rw_enc_chat_pc"),tick);
    else if(job=="start")
    {
        json cmd=JsonParse(GetLocalString(n,"rwo_cmd"));DeleteLocalString(n,"rwo_cmd");
        RWOStart(n,StringToObject(RWS(cmd,"listener")),tick,cmd);
    }
    else if(GetLocalInt(n,"rwo_busy"))RWOTick(n,tick);
}
