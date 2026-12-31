// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// A henchman using their own potions, kits and other items, only when whoever hired
// them asks. They never decide to do it by themselves.
// An offer belongs to one speaker, turn, item instance and power. No object IDs
// or script names from a model are ever resolved here.
#include "rw_core"
#include "rw_supplies"

int RWIHas(object n,int kind)
{
    effect e=GetFirstEffect(n);
    while(GetIsEffectValid(e))
    {
        if(GetEffectType(e)==kind)return TRUE;
        e=GetNextEffect(n);
    }
    return FALSE;
}
int RWIEligible(object n)
{
    return RWOn() && !GetLocalInt(n,"rwo_busy") && RWFind(GetLocalString(n,"rw_id"))==n
        && GetLocalString(n,"rw_mode")=="auto" && !GetIsDMPossessed(n) && !GetIsDead(n)
        && GetCurrentHitPoints(n)>0 && !IsInConversation(n);
}
int RWISpeaker(object n,object pc)
{
    return GetIsPC(pc) && RWLeader(n)==pc && !GetIsDM(pc) && !GetIsDead(pc) && !GetIsDMPossessed(pc)
        && !GetIsEnemy(pc,n) && RWCanHear(pc,n,RWHearingRange());
}
int RWIRemedy(int s)
{
    if(s==SPELL_NEUTRALIZE_POISON)return EFFECT_TYPE_POISON;
    if(s==SPELL_REMOVE_DISEASE)return EFFECT_TYPE_DISEASE;
    if(s==SPELL_REMOVE_CURSE)return EFFECT_TYPE_CURSE;
    if(s==SPELL_REMOVE_BLINDNESS_AND_DEAFNESS)return EFFECT_TYPE_BLINDNESS;
    if(s==SPELL_REMOVE_FEAR)return EFFECT_TYPE_FRIGHTENED;
    if(s==SPELL_LESSER_RESTORATION || s==SPELL_RESTORATION || s==SPELL_GREATER_RESTORATION)
        return EFFECT_TYPE_ABILITY_DECREASE;
    return -1;
}
int RWIBuff(int s)
{
    if(s==SPELL_HASTE)return 50;
    if(s==SPELL_GREATER_STONESKIN || s==SPELL_STONESKIN)return 48;
    if(s==SPELL_BARKSKIN || s==SPELL_SHIELD || s==SPELL_SHIELD_OF_FAITH || s==SPELL_MAGE_ARMOR)return 45;
    if(s==SPELL_AID || s==SPELL_BLESS || s==SPELL_DIVINE_FAVOR || s==SPELL_DEATH_ARMOR)return 42;
    if(s==SPELL_DEATH_WARD || s==SPELL_FREEDOM_OF_MOVEMENT || s==SPELL_NEGATIVE_ENERGY_PROTECTION
        || s==SPELL_RESISTANCE || s==SPELL_SPELL_RESISTANCE || s==SPELL_PROTECTION_FROM_EVIL)return 40;
    if(s==SPELL_BULLS_STRENGTH || s==SPELL_CATS_GRACE || s==SPELL_ENDURANCE)return 38;
    if(s==SPELL_ENDURE_ELEMENTS || s==SPELL_RESIST_ELEMENTS || s==SPELL_PROTECTION_FROM_ELEMENTS
        || s==SPELL_SPELL_MANTLE || s==SPELL_LESSER_SPELL_MANTLE)return 35;
    return 0;
}
int RWISelfPower(object n,int s)
{
    if(s<0)return FALSE;
    if(RWIHealing(s))
        return GetRacialType(n)!=RACIAL_TYPE_UNDEAD && GetRacialType(n)!=RACIAL_TYPE_CONSTRUCT;
    // Respect the world's spell table. Scripted unique powers still use the
    // existing explicit blueprint permission, never this automatic path.
    if(s==SPELL_ACTIVATE_ITEM_SELF2 || s==SPELL_ACTIVATE_ITEM_PORTAL)return FALSE;
    if(Get2DAString("spells","HostileSetting",s)!="0")return FALSE;
    string mask=Get2DAString("spells","TargetType",s);
    if(mask=="" || mask=="****")return FALSE;
    if(GetStringLowerCase(GetStringLeft(mask,2))=="0x")
        return FindSubString("13579bdf",GetStringLowerCase(GetStringRight(mask,1)))>=0;
    return (StringToInt(mask)&1)!=0;
}
int RWINeed(object n,int s)
{
    if(RWIHealing(s))return GetCurrentHitPoints(n)<GetMaxHitPoints(n);
    int remedy=RWIRemedy(s);
    if(remedy>=0)return RWIHas(n,remedy) || ((s==SPELL_RESTORATION || s==SPELL_GREATER_RESTORATION)
        && RWIHas(n,EFFECT_TYPE_NEGATIVELEVEL));
    if(s==SPELL_HASTE && RWIHas(n,EFFECT_TYPE_HASTE))return FALSE;
    if(s==SPELL_STONESKIN && GetHasSpellEffect(SPELL_GREATER_STONESKIN,n))return FALSE;
    return !GetHasSpellEffect(s,n);
}
itemproperty RWIPowerAt(object item,int index)
{
    itemproperty ip=GetFirstItemProperty(item);int i;
    for(i=0;i<index && GetIsItemPropertyValid(ip);i++)ip=GetNextItemProperty(item);
    return ip;
}
void RWIOutcome(object n,string result)
{
    object pc=GetLocalObject(n,"rw_item_report");
    string note=GetLocalString(n,"rw_used_name")+" - "+result;
    SetLocalString(n,"rw_item_result",note);
    SetLocalInt(n,"rw_result_until",GetLocalInt(GetModule(),"rw_tick")+90);
    if(GetIsPC(pc) && RWLeader(n)==pc && GetArea(pc)==GetArea(n))
        SendMessageToPC(pc,GetName(n)+": "+note);
    DeleteLocalObject(n,"rw_item_report");
    DeleteLocalObject(n,"rw_used_object");
    DeleteLocalInt(n,"rw_use_pending");
}
void RWIMonitor(object n,int tick)
{
    object item=GetLocalObject(n,"rw_used_object");
    int spell=GetLocalInt(n,"rw_used_spell");
    if((spell<0 || RWIHealing(spell)) && GetCurrentHitPoints(n)>GetLocalInt(n,"rw_used_hp"))
        {RWIOutcome(n,"health improved.");return;}
    if(spell>=0 && RWIBuff(spell) && GetHasSpellEffect(spell,n)){RWIOutcome(n,"effect active.");return;}
    if(!GetIsObjectValid(item))
    {
        if(tick>=GetLocalInt(n,"rw_use_pending"))RWIOutcome(n,"no longer carried. The effect is unconfirmed.");
        return;
    }
    if(GetItemPossessor(item)!=n){RWIOutcome(n,"changed hands.");return;}
    int index=GetLocalInt(n,"rw_used_index");
    int spent=GetItemStackSize(item)<GetLocalInt(n,"rw_used_stack") || GetItemCharges(item)<GetLocalInt(n,"rw_used_charges");
    if(index>=0 && GetLocalInt(n,"rw_used_daily")>0)
    {
        itemproperty ip=RWIPowerAt(item,index);
        if(GetIsItemPropertyValid(ip) && GetItemPropertyUsesPerDayRemaining(item,ip)<GetLocalInt(n,"rw_used_daily"))spent=TRUE;
    }
    if(spent){RWIOutcome(n,"used a dose or charge.");return;}
    if(tick>=GetLocalInt(n,"rw_use_pending"))RWIOutcome(n,"use was not confirmed.");
}
// Ongoing attacks, following and random walks do not yield to a queued item.
// Interrupt only those actions and resume them if their target is still valid.
void RWIResume(object n,int previous,object target)
{
    if(GetIsDead(n) || GetIsDMPossessed(n) || GetLocalString(n,"rw_mode")!="auto")return;
    if(previous==ACTION_RANDOMWALK && !GetIsInCombat(n)){ActionRandomWalk();return;}
    if(!GetIsObjectValid(target) || GetIsDead(target) || GetArea(n)!=GetArea(target))return;
    if(previous==ACTION_ATTACKOBJECT && GetIsEnemy(target,n))ActionAttack(target);
    if(previous==ACTION_FOLLOW && target==GetMaster(n))ActionForceFollowObject(target,3.0);
}
int RWIActivate(object n,object item,int index,int s,int tick,object pc)
{
    if(!RWIPossession(n,item) || GetLocalInt(n,"rw_use_pending") || tick<GetLocalInt(n,"rw_use_next"))return FALSE;
    int current=GetCurrentAction(n);
    if(current==ACTION_CASTSPELL || current==ACTION_ITEMCASTSPELL || current==ACTION_HEAL
        || current==ACTION_REST || current==ACTION_DIALOGOBJECT)return FALSE;
    int daily=0;
    if(index<0)
    {
        if(GetBaseItemType(item)!=BASE_ITEM_HEALERSKIT || GetIsInCombat(n)
            || GetCurrentHitPoints(n)>=GetMaxHitPoints(n))return FALSE;
    }
    else
    {
        itemproperty ip=RWIPowerAt(item,index);
        if(!GetIsItemPropertyValid(ip) || GetItemPropertyType(ip)!=ITEM_PROPERTY_CAST_SPELL
            || RWISpell(ip)!=s || !RWISelfPower(n,s) || !RWICharge(item,ip) || !RWINeed(n,s))return FALSE;
        daily=GetItemPropertyUsesPerDayRemaining(item,ip);
    }
    object target=current==ACTION_ATTACKOBJECT?GetAttackTarget(n):GetMaster(n);
    int resume=current==ACTION_RANDOMWALK || current==ACTION_ATTACKOBJECT || current==ACTION_FOLLOW;
    if(resume && current!=ACTION_RANDOMWALK && !GetIsObjectValid(target))return FALSE;
    if(resume)AssignCommand(n,ClearAllActions(FALSE));
    if(index<0)AssignCommand(n,ActionUseSkill(SKILL_HEAL,n,0,item));
    else
    {
        itemproperty selected=RWIPowerAt(item,index);
        AssignCommand(n,ActionUseItemOnObject(item,selected,n,0,TRUE));
    }
    if(resume)AssignCommand(n,ActionDoCommand(RWIResume(n,current,target)));
    SetLocalInt(n,"rw_used_hp",GetCurrentHitPoints(n));
    SetLocalObject(n,"rw_used_object",item);
    SetLocalObject(n,"rw_item_report",pc);
    SetLocalInt(n,"rw_used_spell",s);SetLocalInt(n,"rw_used_index",index);
    SetLocalString(n,"rw_used_name",GetStringLeft(GetName(item),80));
    SetLocalInt(n,"rw_used_stack",GetItemStackSize(item));
    SetLocalInt(n,"rw_used_charges",GetItemCharges(item));SetLocalInt(n,"rw_used_daily",daily);
    SetLocalInt(n,"rw_use_pending",tick+12);SetLocalInt(n,"rw_use_next",tick+6);
    DeleteLocalString(n,"rw_item_turn");
    return TRUE;
}

json RWIAdd(object n,json rows,object item,int index,int s,string power)
{
    int count=JsonGetLength(rows);
    if(count>=32)return rows;
    string label=GetStringLeft(GetName(item),80);
    string key="rw_option_"+IntToString(count);
    int potion=GetBaseItemType(item)==BASE_ITEM_POTIONS;
    string kind=index<0?"kit":(RWIHealing(s)?"heal":(RWIRemedy(s)>=0?"remedy":(RWIBuff(s)?"buff":"power")));
    int i;
    for(i=0;i<count;i++)
    {
        string old="rw_option_"+IntToString(i);
        if(GetLocalInt(n,old+"_s")==s && GetName(GetLocalObject(n,old))==label)return rows;
    }
    SetLocalObject(n,key,item);SetLocalInt(n,key+"_i",index);SetLocalInt(n,key+"_s",s);
    json row=JsonObject();
    row=JsonObjectSet(row,"name",JsonString(label));
    row=JsonObjectSet(row,"kind",JsonString(kind));
    row=JsonObjectSet(row,"power",JsonString(GetStringLeft(power,80)));
    row=JsonObjectSet(row,"potion",JsonInt(potion));
    return JsonArrayInsert(rows,row);
}
void RWIScan(object n,int tick)
{
    int maximum=GetMaxHitPoints(n);
    if(maximum<1)return;
    int health=(100*GetCurrentHitPoints(n))/maximum;
    json rows=JsonArray();
    object item=GetFirstItemInInventory(n);
    int slot=0,done=FALSE,scanned=0,props=0;
    while(scanned<142 && props<512)
    {
        if(!GetIsObjectValid(item))done=TRUE;
        if(done){if(slot>=14)break;item=GetItemInSlot(slot,n);slot++;}
        scanned++;
        if(RWIPossession(n,item))
        {
            if(GetBaseItemType(item)==BASE_ITEM_HEALERSKIT && !GetIsInCombat(n) && health<100)
                rows=RWIAdd(n,rows,item,-1,-1,"Heal skill");
            itemproperty ip=GetFirstItemProperty(item);
            int index=0;
            while(index<64 && GetIsItemPropertyValid(ip) && props<512)
            {
                props++;
                if(GetItemPropertyType(ip)==ITEM_PROPERTY_CAST_SPELL && RWICharge(item,ip))
                {
                    int s=RWISpell(ip);
                    if(RWISelfPower(n,s) && RWINeed(n,s))
                    {
                        string power=GetStringByStrRef(StringToInt(Get2DAString("iprp_spells","Name",GetItemPropertySubType(ip))));
                        rows=RWIAdd(n,rows,item,index,s,power);
                    }
                }
                index++;ip=GetNextItemProperty(item);
            }
        }
        if(!done)item=GetNextItemInInventory(n);
    }
    json view=JsonObject();
    view=JsonObjectSet(view,"leader",JsonInt(RWLeader(n)==GetLocalObject(n,"rw_enc_chat_pc")));
    view=JsonObjectSet(view,"combat",JsonInt(GetIsInCombat(n)));
    view=JsonObjectSet(view,"healthy",JsonInt(health>=100));
    view=JsonObjectSet(view,"busy",JsonInt(GetLocalInt(n,"rw_use_pending")>0 || tick<GetLocalInt(n,"rw_use_next")));
    if(tick<GetLocalInt(n,"rw_result_until"))view=JsonObjectSet(view,"last",JsonString(GetLocalString(n,"rw_item_result")));
    view=JsonObjectSet(view,"options",rows);
    SetLocalInt(n,"rw_item_count",JsonGetLength(rows));
    SetLocalString(n,"rw_item_view",JsonDump(view));
    SetLocalString(n,"rw_item_turn",GetLocalString(n,"rw_enc_chat_event"));
    SetLocalObject(n,"rw_item_owner",GetMaster(n));
    SetLocalInt(n,"rw_offer_until",tick+35);
}
int RWICommit(object n,object pc,int tick,json cmd)
{
    string turn=RWS(cmd,"item_event");
    if(turn=="" || turn!=GetLocalString(n,"rw_item_turn") || turn!=GetLocalString(n,"rw_enc_chat_event")
        || pc!=GetLocalObject(n,"rw_enc_chat_pc"))return FALSE;
    DeleteLocalString(n,"rw_item_turn");
    if(!RWIEligible(n) || !RWISpeaker(n,pc) || tick>GetLocalInt(n,"rw_offer_until")
        || GetLocalObject(n,"rw_item_owner")!=GetMaster(n))return FALSE;
    string choice=RWS(cmd,"item_action");
    int i=StringToInt(GetSubString(choice,9,4));
    if(i<0 || i>=GetLocalInt(n,"rw_item_count") || choice!="personal:"+IntToString(i))return FALSE;
    string key="rw_option_"+IntToString(i);
    return RWIActivate(n,GetLocalObject(n,key),GetLocalInt(n,key+"_i"),GetLocalInt(n,key+"_s"),tick,pc);
}
void main()
{
    object n=OBJECT_SELF;
    string job=GetLocalString(n,"rw_item_job");
    DeleteLocalString(n,"rw_item_job");
    int tick=GetLocalInt(GetModule(),"rw_tick");
    if(job=="commit")
    {
        json cmd=JsonParse(GetLocalString(n,"rw_item_cmd"));
        DeleteLocalString(n,"rw_item_cmd");
        object pc=StringToObject(RWS(cmd,"listener"));
        if(RWICommit(n,pc,tick,cmd))SetLocalInt(n,"rw_item_ok",TRUE);
        else if(GetIsPC(pc) && RWLeader(n)==pc)
            SendMessageToPC(pc,GetName(n)+" could not use that item just now.");
        return;
    }
    if(job=="offer")
    {
        DeleteLocalString(n,"rw_item_view");DeleteLocalString(n,"rw_item_turn");
        if(RWIEligible(n) && RWISpeaker(n,GetLocalObject(n,"rw_enc_chat_pc")))RWIScan(n,tick);
        return;
    }
    if(GetLocalInt(n,"rw_use_pending"))RWIMonitor(n,tick);
}
