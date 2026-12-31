// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Shared, read-only recognition of usable items and healing effects.
int RWIPossession(object n, object item)
{
    return GetIsObjectValid(item) && GetObjectType(item)==OBJECT_TYPE_ITEM
        && GetItemPossessor(item)==n && GetIdentified(item) && !GetPlotFlag(item)
        && !GetItemCursedFlag(item) && GetDroppableFlag(item) && !GetHasInventory(item)
        && !GetLocalInt(item,"rw_no_item_use") && GetItemStackSize(item)>0;
}
int RWICharge(object item,itemproperty ip)
{
    int cost=GetItemPropertyCostTableValue(ip);
    if(cost>=2 && cost<=6)return GetItemCharges(item)>=7-cost;
    if(cost>=8 && cost<=12)return GetItemPropertyUsesPerDayRemaining(item,ip)>0;
    return cost==1 || cost==7 || cost==13;
}
int RWISpell(itemproperty ip)
{
    int sub=GetItemPropertySubType(ip);
    if(sub==IP_CONST_CASTSPELL_UNIQUE_POWER || sub==IP_CONST_CASTSPELL_UNIQUE_POWER_SELF_ONLY
        || sub==IP_CONST_CASTSPELL_ACTIVATE_ITEM)return -1;
    string raw=Get2DAString("iprp_spells","SpellIndex",GetItemPropertySubType(ip));
    if(raw=="" || raw=="****")return -1;
    return StringToInt(raw);
}
int RWIHealing(int s)
{
    if(s==SPELL_CURE_MINOR_WOUNDS)return 1;
    if(s==SPELL_CURE_LIGHT_WOUNDS)return 2;
    if(s==SPELL_CURE_MODERATE_WOUNDS)return 3;
    if(s==SPELL_CURE_SERIOUS_WOUNDS)return 4;
    if(s==SPELL_CURE_CRITICAL_WOUNDS)return 5;
    if(s==SPELL_HEAL)return 6;
    return 0;
}
