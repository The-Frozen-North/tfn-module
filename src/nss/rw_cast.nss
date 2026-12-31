// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// A fresh spellbook and pack for the current leader. No granted spell uses,
// simulated healing or scripted damage. NWN casts, spends and resolves effects.
#include "rw_supplies"

int RWCRemedy(object item)
{
    if(GetBaseItemType(item)!=BASE_ITEM_POTIONS)return FALSE;
    itemproperty ip=GetFirstItemProperty(item);int i;
    while(GetIsItemPropertyValid(ip) && i<16)
    {
        if(GetItemPropertyType(ip)==ITEM_PROPERTY_CAST_SPELL && RWIHealing(RWISpell(ip)) && RWICharge(item,ip))return TRUE;
        ip=GetNextItemProperty(item);i++;
    }
    return FALSE;
}
json RWCPackView(object n,json view)
{
    object item=GetFirstItemInInventory(n);int i,kits,potions;json pack=JsonArray();
    DeleteLocalObject(n,"rwc_kit");
    while(GetIsObjectValid(item) && i<128)
    {
        if(RWIPossession(n,item))
        {
            int count=GetItemStackSize(item);
            if(GetBaseItemType(item)==BASE_ITEM_HEALERSKIT)
            {
                kits+=count;SetLocalObject(n,"rwc_kit",item);
            }
            if(RWCRemedy(item))potions+=count;
            if(JsonGetLength(pack)<32)pack=JsonArrayInsert(pack,JsonString(GetStringLeft(GetName(item),48)+" x"+IntToString(count)));
        }
        item=GetNextItemInInventory(n);i++;
    }
    view=JsonObjectSet(view,"pack",pack);
    view=JsonObjectSet(view,"kits",JsonInt(kits));
    view=JsonObjectSet(view,"potions",JsonInt(potions));
    view=JsonObjectSet(view,"kit_ok",JsonInt(kits>0 && !GetIsInCombat(n)));
    return view;
}
int RWCMask(int s)
{
    string raw=GetStringLowerCase(Get2DAString("spells","TargetType",s));
    if(GetStringLeft(raw,2)!="0x")return StringToInt(raw);
    int i,mask;
    for(i=2;i<GetStringLength(raw);i++)
    {
        int digit=FindSubString("0123456789abcdef",GetSubString(raw,i,1));
        if(digit<0)return 0;
        mask=mask*16+digit;
    }
    return mask;
}
int RWCHostile(int s){return Get2DAString("spells","HostileSetting",s)!="0";}
int RWCCasts(object n,int c,int s,int meta,int domain)
{
    if(c!=CLASS_TYPE_INVALID)return GetSpellUsesLeft(n,c,s,meta,domain);
    int i,ready;
    for(i=0;i<GetSpellAbilityCount(n) && i<64;i++)
        if(GetSpellAbilitySpell(n,i)==s && GetSpellAbilityReady(n,i)==1)ready++;
    return ready;
}
json RWCSpell(object n,json rows,int c,int s,int meta,int domain,int shared,int level)
{
    if(s<0 || s==SPELL_ACTIVATE_ITEM_SELF2 || s==SPELL_ACTIVATE_ITEM_PORTAL)return rows;
    string tag="rwc_seen_"+IntToString(c)+"_"+IntToString(s)+"_"+IntToString(meta)+"_"+IntToString(domain);
    if(GetLocalInt(n,tag)==GetLocalInt(n,"rwc_scan"))return rows;
    SetLocalInt(n,tag,GetLocalInt(n,"rwc_scan"));
    string ref=Get2DAString("spells","Name",s);
    if(ref=="" || ref=="****" || ref=="-1")return rows;
    string name=GetStringByStrRef(StringToInt(ref));
    if(name=="")return rows;
    string k="rwc_s"+IntToString(JsonGetLength(rows));
    SetLocalInt(n,k,s);SetLocalInt(n,k+"c",c);SetLocalInt(n,k+"m",meta);SetLocalInt(n,k+"d",domain);
    int remaining=RWCCasts(n,c,s,meta,domain);
    SetLocalInt(n,k+"left",remaining);
    json row=JsonObject();
    row=JsonObjectSet(row,"name",JsonString(GetStringLeft(name,64)));
    row=JsonObjectSet(row,"left",JsonInt(remaining));
    if(shared)row=JsonObjectSet(row,"pool",JsonString(Get2DAString("classes","Label",c)+" level "+IntToString(level)));
    if(RWIHealing(s))row=JsonObjectSet(row,"heal",JsonInt(RWIHealing(s)));
    if(RWCHostile(s))row=JsonObjectSet(row,"hostile",JsonInt(1));
    row=JsonObjectSet(row,"mask",JsonInt(RWCMask(s)));
    return JsonArrayInsert(rows,row);
}
json RWCBook(object n)
{
    json rows=JsonArray();int pos,level,i,scanned;
    SetLocalInt(n,"rwc_scan",GetLocalInt(n,"rwc_scan")+1);
    for(pos=1;pos<=8;pos++)
    {
        int c=GetClassByPosition(pos,n);
        if(c==CLASS_TYPE_INVALID)break;
        if(Get2DAString("classes","SpellCaster",c)!="1")continue;
        int mem=Get2DAString("classes","MemorizesSpells",c)=="1";
        for(level=0;level<10;level++)
        {
            int count=mem?GetMemorizedSpellCountByLevel(n,c,level):GetKnownSpellCount(n,c,level);
            for(i=0;i<count && scanned<128 && JsonGetLength(rows)<64;i++)
            {
                scanned++;
                if(!mem)rows=RWCSpell(n,rows,c,GetKnownSpellId(n,c,level,i),0,0,TRUE,level);
                else
                {
                    int s=GetMemorizedSpellId(n,c,level,i);
                    if(s>=0)rows=RWCSpell(n,rows,c,s,GetMemorizedSpellMetaMagic(n,c,level,i),
                        GetMemorizedSpellIsDomainSpell(n,c,level,i)==1?level:0,FALSE,level);
                }
            }
        }
    }
    for(i=0;i<GetSpellAbilityCount(n) && i<64 && JsonGetLength(rows)<64;i++)
        rows=RWCSpell(n,rows,CLASS_TYPE_INVALID,GetSpellAbilitySpell(n,i),0,0,FALSE,0);
    SetLocalInt(n,"rwc_count",JsonGetLength(rows));return rows;
}
// Self, current leader or living party members for aid. A hostile spell
// requires a mutually visible enemy creature, never a PC or player associate.
string RWCTarget(object n,object pc,object t)
{
    if(!GetIsObjectValid(t) || GetObjectType(t)!=OBJECT_TYPE_CREATURE || GetIsDM(t) || GetIsDMPossessed(t)
        || GetIsDead(t) || GetIsPossessedFamiliar(t) || GetArea(t)!=GetArea(n))return "";
    if(t==n)return "self";
    if(!RWFieldVisible(n,t))return "";
    if(t==pc)return "leader";
    if(!GetObjectSeen(t,n) || !GetObjectSeen(t,pc) || !LineOfSightObject(pc,t))return "";
    object owner=GetMaster(t);
    if(GetIsEnemy(t,n) && GetIsEnemy(t,pc) && !GetIsPC(t) && !GetIsObjectValid(owner))return "enemy";
    if(GetIsEnemy(t,n) || GetIsEnemy(t,pc))return "";
    if(GetIsPC(t))owner=t;
    if(GetIsPC(owner) && (owner==pc || GetFactionLeader(owner)==GetFactionLeader(pc)))return "ally";
    return "";
}
int RWCHealable(object t)
{
    return GetCurrentHitPoints(t)<GetMaxHitPoints(t) && GetRacialType(t)!=RACIAL_TYPE_UNDEAD
        && GetRacialType(t)!=RACIAL_TYPE_CONSTRUCT;
}
json RWCView(object n,object pc,json view)
{
    view=RWCPackView(n,view);
    json spells=RWCBook(n),targets=JsonArray();
    int i;
    for(i=0;i<34 && JsonGetLength(targets)<14;i++)
    {
        object t;
        if(i==0)t=pc;
        else if(i==1)t=n;
        else
        {
            t=GetNearestObject(OBJECT_TYPE_CREATURE,n,i-1);
            if(!GetIsObjectValid(t) || GetDistanceBetween(n,t)>RW_ORDER_RANGE)break;
            if(t==pc || t==n)continue;
        }
        string kind=RWCTarget(n,pc,t);
        if(kind=="")continue;
        string k="rwc_t"+IntToString(JsonGetLength(targets));
        SetLocalObject(n,k,t);SetLocalString(n,k+"kind",kind);
        json row=JsonObject();row=JsonObjectSet(row,"kind",JsonString(kind));
        row=JsonObjectSet(row,"name",JsonString(GetStringLeft(GetName(t),64)));
        row=JsonObjectSet(row,"wounded",JsonInt(RWCHealable(t)));
        targets=JsonArrayInsert(targets,row);
    }
    SetLocalInt(n,"rwc_targets",JsonGetLength(targets));
    view=JsonObjectSet(view,"combat",JsonInt(GetIsInCombat(n) || GetIsInCombat(pc)));
    view=JsonObjectSet(view,"spells",spells);
    return JsonObjectSet(view,"creatures",targets);
}
int RWCStart(object n,object pc,string choice,int tick)
{
    int j,i;
    for(j=0;j<GetLocalInt(n,"rwc_targets");j++)
    {
        string key="rwc_t"+IntToString(j),suffix=":"+IntToString(j);
        if(GetStringRight(choice,GetStringLength(suffix))!=suffix)continue;
        object t=GetLocalObject(n,key);string kind=RWCTarget(n,pc,t);
        if(kind=="" || kind!=GetLocalString(n,key+"kind"))return FALSE;
        int kit=choice=="order:kit"+suffix;
        object item=GetLocalObject(n,"rwc_kit");string k;
        if(kit)
        {
            if(kind=="enemy" || GetIsInCombat(n) || !RWCHealable(t)
                || !RWIPossession(n,item) || GetBaseItemType(item)!=BASE_ITEM_HEALERSKIT)return FALSE;
        }
        else
        {
            for(i=0;i<GetLocalInt(n,"rwc_count");i++)
                if(choice=="order:cast:"+IntToString(i)+suffix){k="rwc_s"+IntToString(i);break;}
            if(k=="")return FALSE;
        }
        int c=GetLocalInt(n,k+"c"),s=GetLocalInt(n,k),meta=GetLocalInt(n,k+"m"),domain=GetLocalInt(n,k+"d");
        int remaining;
        if(!kit)
        {
            if(GetLocalInt(n,k+"left")<1 || RWCHostile(s)!=(kind=="enemy")
                || !(RWCMask(s)&(t==n?1:2)) || (RWIHealing(s) && !RWCHealable(t)))return FALSE;
            remaining=RWCCasts(n,c,s,meta,domain);
            if(remaining<1)return FALSE;
        }
        int current=GetCurrentAction(n);
        if(current!=ACTION_INVALID && current!=ACTION_ATTACKOBJECT && current!=ACTION_FOLLOW
            && current!=ACTION_MOVETOPOINT && current!=ACTION_RANDOMWALK)return FALSE;
        SetLocalObject(n,"rwc_resume",GetAttackTarget(n));
        SetLocalInt(n,"rwo_follow",current==ACTION_FOLLOW);
        SetLocalInt(n,"rwo_busy",tick+18);SetLocalInt(n,"rwo_stage",3);
        SetLocalInt(n,"rwc_healing",kit || RWIHealing(s));SetLocalInt(n,"rwc_hp",GetCurrentHitPoints(t));
        SetLocalInt(n,"rwc_before",remaining);SetLocalString(n,"rwc_key",k);
        SetLocalObject(n,"rwo_target",t);SetLocalString(n,"rwc_kind",kind);
        SetLocalInt(n,"rwo_prior",GetLastAssociateCommand(n));SetLocalObject(n,"rwo_pc",pc);
        SetLocalInt(n,"rwo_epoch",GetLocalInt(n,"rw_epoch"));SetLocalString(n,"rwo_session",GetLocalString(GetModule(),"rw_session"));
        AssignCommand(n,ClearAllActions(FALSE));
        if(kit)AssignCommand(n,ActionUseSkill(SKILL_HEAL,t,0,item));
        else AssignCommand(n,ActionCastSpellAtObject(s,t,meta,FALSE,domain,PROJECTILE_PATH_TYPE_DEFAULT,FALSE,c));
        return TRUE;
    }
    return FALSE;
}
string RWCResult(object n,object pc,int tick)
{
    object t=GetLocalObject(n,"rwo_target");string k=GetLocalString(n,"rwc_key");
    if(!GetIsObjectValid(t) || GetArea(t)!=GetArea(n))return "I've lost sight of the target.";
    if(GetLocalInt(n,"rwc_healing") && GetCurrentHitPoints(t)>GetLocalInt(n,"rwc_hp"))return GetName(t)+" looks better.";
    if(k!="" && RWCCasts(n,GetLocalInt(n,k+"c"),GetLocalInt(n,k),GetLocalInt(n,k+"m"),GetLocalInt(n,k+"d"))<GetLocalInt(n,"rwc_before"))
        return "I've spent the spell.";
    if(RWCTarget(n,pc,t)!=GetLocalString(n,"rwc_kind"))return "I can't reach that target now.";
    if(tick>=GetLocalInt(n,"rwo_busy") || (tick+13>=GetLocalInt(n,"rwo_busy") && GetCurrentAction(n)==ACTION_INVALID))
        return "I couldn't confirm it worked.";
    return "";
}
