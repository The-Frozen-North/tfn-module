// What spells do to items and creatures. Combat AI stays untested on purpose, but what a spell
// puts on its target is plain data and can be checked here.
#include "inc_test"

// The cost value of the first property of this type and subtype on the item, or -1 if it has none.
// Pass nSubType -1 for properties that have no subtype.
int PropertyValue(object oItem, int nType, int nSubType)
{
    itemproperty ip = GetFirstItemProperty(oItem);
    while (GetIsItemPropertyValid(ip))
    {
        if (GetItemPropertyType(ip) == nType && (nSubType == -1 || GetItemPropertySubType(ip) == nSubType))
            return GetItemPropertyCostTableValue(ip);
        ip = GetNextItemProperty(oItem);
    }
    return -1;
}

void CheckBlessWeapon(object oCaster, object oWeapon)
{
    CheckInt(PropertyValue(oWeapon, ITEM_PROPERTY_DAMAGE_BONUS_VS_RACIAL_GROUP, IP_CONST_RACIALTYPE_UNDEAD),
             IP_CONST_DAMAGEBONUS_2d6, "Bless Weapon adds 2d6 damage against undead");
    CheckInt(PropertyValue(oWeapon, ITEM_PROPERTY_ENHANCEMENT_BONUS, -1), 1,
             "Bless Weapon adds +1 enhancement");
    DestroyObject(oCaster);
    EndSuite();
}

void main()
{
    object oCaster = MakeCreature();
    SetAILevel(oCaster, AI_LEVEL_HIGH); // nobody is in the area, so it wouldn't act otherwise
    object oWeapon = CreateItemOnObject("nw_wswls001", oCaster);
    Check(GetIsObjectValid(oWeapon), "longsword for the caster");
    AssignCommand(oCaster, ActionCastSpellAtObject(SPELL_BLESS_WEAPON, oWeapon, METAMAGIC_ANY, TRUE,
                                                   0, PROJECTILE_PATH_TYPE_DEFAULT, TRUE));
    DelayCommand(6.0, CheckBlessWeapon(oCaster, oWeapon));
}
