#include "nwnx_creature"
void Gift(object n, string ref, int qty, int slot, string title="")
{
    object it=CreateItemOnObject(ref,n,qty);
    if(!GetIsObjectValid(it)){WriteTimestampedLogEntry("WINTER_LANTERNS missing "+ref);return;}
    SetIdentified(it,TRUE);
    SetDroppableFlag(it,TRUE);
    SetPickpocketableFlag(it,FALSE);
    if(GetItemStackSize(it)!=qty)SetItemStackSize(it,qty);
    if(title!="")SetName(it,title);
    if(ref=="nw_wthmdt002")SetDescription(it,"Silver crescents worked into each blue grip catch the moonlight. Ilyra calls this set Moonfall. These throwing daggers use dart rules.");
    if(ref=="x0_it_mthnmisc17")
    {
        itemproperty prop=GetFirstItemProperty(it);
        while(GetIsItemPropertyValid(prop))
        {
            RemoveItemProperty(it,prop);
            prop=GetNextItemProperty(it);
        }
        SetDescription(it,"A little ferry lute with a dented brass bell tied to its neck. Nell muffles it with a sock when the company needs quiet.");
    }
    if(slot>=0 && !NWNX_Creature_RunEquip(n,it,slot))WriteTimestampedLogEntry("WINTER_LANTERNS carried instead of equipped "+ref);
}
void Train(object n,int skill)
{
    if(GetSkillRank(skill,n,TRUE)<6)NWNX_Creature_SetSkillRank(n,skill,6);
}
void main()
{
    object n=OBJECT_SELF;
    string id=GetLocalString(n,"rw_id"), src=GetLocalString(n,"rw_source");
    if(GetIsPC(n) || GetIsDM(n) || GetIsDMPossessed(n) || GetIsDead(n) || GetIsObjectValid(GetMaster(n))
        || GetLocalString(n,"rw_import_profile")!="" || GetLocalString(n,"rw_live_owner")!=""
        || GetLocalString(n,"rw_creature")=="" || (src!="dm_persistent" && src!="dm_temporary")
        || GetLocalInt(n,"wl_outfitted") || GetHitDice(n)!=3)return;
    if(id=="wl_mara" && GetClassByPosition(1,n)==2 && GetRacialType(n)==6 && GetGender(n)==1)
    {
        SetLocalInt(n,"wl_outfitted",TRUE);
        SetCreatureBodyPart(CREATURE_PART_HEAD,3,n);
        SetColor(n,COLOR_CHANNEL_HAIR,9);
        SetColor(n,COLOR_CHANNEL_SKIN,1);
        SetDescription(n,"A red cord circles each wrist. Six different buttons march down her coat, and she has a seventh ready between her teeth.");
        SetDeity(n,"Ilmater");
        Train(n,SKILL_HEAL);
        Train(n,SKILL_CONCENTRATION);
        Gift(n,"nw_maarcl035",1,INVENTORY_SLOT_CHEST);
        Gift(n,"nw_wblmml002",1,INVENTORY_SLOT_RIGHTHAND);
        Gift(n,"nw_ashlw001",1,INVENTORY_SLOT_LEFTHAND);
        Gift(n,"nw_wbwmxl002",1,-1);
        Gift(n,"nw_wambo001",99,INVENTORY_SLOT_BOLTS);
        Gift(n,"misc30",10,-1);
        Gift(n,"cure_potion2",10,-1);
        return;
    }
    if(id=="wl_korr" && GetClassByPosition(1,n)==0 && GetRacialType(n)==5 && GetGender(n)==0)
    {
        SetLocalInt(n,"wl_outfitted",TRUE);
        SetCreatureBodyPart(CREATURE_PART_HEAD,5,n);
        SetColor(n,COLOR_CHANNEL_HAIR,23);
        SetColor(n,COLOR_CHANNEL_SKIN,14);
        SetDescription(n,"A carved boat peeks from the big man's pocket. A child's drawing has been folded carefully into the lining of his coat.");
        Train(n,SKILL_DISCIPLINE);
        Gift(n,"nw_maarcl049",1,INVENTORY_SLOT_CHEST);
        Gift(n,"nw_wswmgs002",1,INVENTORY_SLOT_RIGHTHAND);
        Gift(n,"apparel73",1,INVENTORY_SLOT_CLOAK);
        Gift(n,"misc30",10,-1);
        Gift(n,"cure_potion2",10,-1);
        return;
    }
    if(id=="wl_dorrin" && GetClassByPosition(1,n)==4 && GetRacialType(n)==0 && GetGender(n)==0)
    {
        SetLocalInt(n,"wl_outfitted",TRUE);
        SetCreatureBodyPart(CREATURE_PART_HEAD,3,n);
        SetColor(n,COLOR_CHANNEL_HAIR,15);
        SetColor(n,COLOR_CHANNEL_SKIN,1);
        SetDescription(n,"Chalk dust settles in the braids of a copper beard. A small brass rule hangs from his belt. One eyebrow is noticeably shorter.");
        Train(n,SKILL_DISCIPLINE);
        Gift(n,"nw_maarcl053",1,INVENTORY_SLOT_CHEST);
        Gift(n,"nw_waxmbt002",1,INVENTORY_SLOT_RIGHTHAND);
        Gift(n,"armor24",1,INVENTORY_SLOT_LEFTHAND);
        Gift(n,"misc30",10,-1);
        Gift(n,"cure_potion2",10,-1);
        return;
    }
    if(id=="wl_ilyra" && GetClassByPosition(1,n)==8 && GetRacialType(n)==1 && GetGender(n)==1)
    {
        SetLocalInt(n,"wl_outfitted",TRUE);
        SetCreatureBodyPart(CREATURE_PART_HEAD,8,n);
        SetColor(n,COLOR_CHANNEL_HAIR,93);
        SetColor(n,COLOR_CHANNEL_SKIN,9);
        SetDescription(n,"Quiet boots, a blue feather and a brass key worn smooth from turning it over in her fingers. Silver crescents decorate her bandolier.");
        Train(n,SKILL_OPEN_LOCK);
        Train(n,SKILL_SEARCH);
        Train(n,SKILL_DISABLE_TRAP);
        Train(n,SKILL_HIDE);
        Train(n,SKILL_MOVE_SILENTLY);
        Gift(n,"nw_maarcl045",1,INVENTORY_SLOT_CHEST);
        Gift(n,"apparel28",1,INVENTORY_SLOT_BOOTS);
        Gift(n,"nw_wswmdg002",1,INVENTORY_SLOT_RIGHTHAND);
        Gift(n,"nw_wthmdt002",30,-1,"Moonfall Throwing Daggers +1");
        Gift(n,"nw_wbwmsh002",1,-1);
        Gift(n,"nw_wamar001",99,INVENTORY_SLOT_ARROWS);
        Gift(n,"misc22",10,-1);
        Gift(n,"misc30",10,-1);
        Gift(n,"cure_potion2",10,-1);
        return;
    }
    if(id=="wl_tavian" && GetClassByPosition(1,n)==10 && GetRacialType(n)==6 && GetGender(n)==0)
    {
        SetLocalInt(n,"wl_outfitted",TRUE);
        SetCreatureBodyPart(CREATURE_PART_HEAD,12,n);
        SetColor(n,COLOR_CHANNEL_HAIR,3);
        SetColor(n,COLOR_CHANNEL_SKIN,7);
        SetDescription(n,"Ink stains three fingers. The little book tucked into his sash bears a hand-lettered title, Excellent Mistakes, Volume III.");
        SetDeity(n,"Mystra");
        Train(n,SKILL_CONCENTRATION);
        Train(n,SKILL_SPELLCRAFT);
        Gift(n,"armor121",1,INVENTORY_SLOT_CHEST);
        Gift(n,"apparel48",1,INVENTORY_SLOT_ARMS);
        Gift(n,"nw_wdbmqs002",1,INVENTORY_SLOT_RIGHTHAND);
        Gift(n,"nw_wbwmsl001",1,-1);
        Gift(n,"nw_wambu001",99,INVENTORY_SLOT_BULLETS);
        Gift(n,"misc30",10,-1);
        Gift(n,"cure_potion2",10,-1);
        return;
    }
    if(id=="wl_nell" && GetClassByPosition(1,n)==1 && GetRacialType(n)==6 && GetGender(n)==1)
    {
        SetLocalInt(n,"wl_outfitted",TRUE);
        SetCreatureBodyPart(CREATURE_PART_HEAD,7,n);
        SetColor(n,COLOR_CHANNEL_HAIR,23);
        SetColor(n,COLOR_CHANNEL_SKIN,12);
        SetDescription(n,"She taps time on a dented tin cup. Her worn songbook contains several pages headed Names Still Owed a Verse.");
        Train(n,SKILL_PERFORM);
        Train(n,SKILL_PERSUADE);
        Gift(n,"nw_maarcl044",1,INVENTORY_SLOT_CHEST);
        Gift(n,"nw_wswmrp002",1,INVENTORY_SLOT_RIGHTHAND);
        Gift(n,"nw_wbwsh001",1,-1);
        Gift(n,"nw_wamar001",99,INVENTORY_SLOT_ARROWS);
        Gift(n,"x0_it_mthnmisc17",1,-1,"The Ferry Bell");
        Gift(n,"misc30",10,-1);
        Gift(n,"cure_potion2",10,-1);
        string original=GetEventScript(n,EVENT_SCRIPT_CREATURE_ON_END_COMBATROUND);
        if(original!="wl_verse")SetLocalString(n,"wl_normal_round",original);
        SetEventScript(n,EVENT_SCRIPT_CREATURE_ON_END_COMBATROUND,"wl_verse");
        return;
    }
}
