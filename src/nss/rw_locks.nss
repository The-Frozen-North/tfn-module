// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Opening, unlocking and disarming for whoever hired them. Only native skill actions
// may change a lock or a trap. Never substitute a roll or fire a script by hand.
#include "rw_core"
#include "nwnx_creature"

int RWFieldVisible(object n,object o)
{
    return GetIsObjectValid(o) && GetArea(n)==GetArea(o)
        && GetDistanceBetween(n,o)<=RW_ORDER_RANGE && LineOfSightObject(n,o);
}
// Our treasure containers give every player their own loot from OnUsed. A henchman can
// deal with the lock, but the player has to do the opening. treas_locked switches the
// chest to one of the other two once it's unlocked.
int RWFieldPersonal(object o)
{
    if(GetObjectType(o)!=OBJECT_TYPE_PLACEABLE || GetHasInventory(o))return FALSE;
    string hook=GetEventScript(o,EVENT_SCRIPT_PLACEABLE_ON_USED);
    return hook=="treas_locked" || hook=="treas_fopen" || hook=="treas_open";
}
int RWFieldTarget(object n,object o)
{
    if(!RWFieldVisible(n,o))return FALSE;
    int personal=RWFieldPersonal(o);
    if(GetPlotFlag(o) && !personal)return FALSE;
    if(GetObjectType(o)==OBJECT_TYPE_TRIGGER)
        return GetIsTrapped(o) && GetTrapActive(o) && GetTrapDetectedBy(o,n);
    if(GetObjectType(o)==OBJECT_TYPE_DOOR)return !GetIsObjectValid(GetTransitionTarget(o));
    return GetObjectType(o)==OBJECT_TYPE_PLACEABLE && (GetHasInventory(o) || personal) && GetUseableFlag(o);
}
int RWFieldPlain(object box)
{
    return GetObjectType(box)==OBJECT_TYPE_PLACEABLE && GetHasInventory(box)
        && GetEventScript(box,EVENT_SCRIPT_PLACEABLE_ON_OPEN)==""
        && GetEventScript(box,EVENT_SCRIPT_PLACEABLE_ON_USED)==""
        && GetEventScript(box,EVENT_SCRIPT_PLACEABLE_ON_INVENTORYDISTURBED)=="";
}
int RWFieldTrap(object o){return GetIsTrapped(o) && GetTrapActive(o);}
int RWFieldKnownTrap(object n,object pc,object o)
{return RWFieldTrap(o) && (GetTrapDetectedBy(o,n) || GetTrapDetectedBy(o,pc));}

object RWFieldTools(object n)
{
    object t=GetFirstItemInInventory(n);int i;
    while(GetIsObjectValid(t) && i<96)
    {
        if(GetBaseItemType(t)==BASE_ITEM_THIEVESTOOLS && !GetLocalInt(t,"rw_no_item_use")
            && !GetPlotFlag(t) && !GetItemCursedFlag(t) && GetIdentified(t))return t;
        t=GetNextItemInInventory(n);i++;
    }
    return OBJECT_INVALID;
}
// One attempt per stage. Empty means pending. A separate result is returned
// only after the engine reports the changed state or the attempt times out.
string RWFieldStep(object n,object pc,object o,string verb)
{
    int tick=GetLocalInt(GetModule(),"rw_tick"),phase=GetLocalInt(n,"rw_field_phase");
    int elapsed=tick-GetLocalInt(n,"rw_field_at");
    if(verb=="disarm" && phase==1 && GetIsObjectValid(o) && !RWFieldTrap(o))
        return "There's no active trap there now.";
    if(!RWFieldTarget(n,o) || (verb!="disarm" && GetDistanceBetween(n,o)>2.5))return "I can't reach it from here.";
    if(RWFieldTrap(o))
    {
        if(phase==1)return elapsed>=10?"I couldn't disarm it. Stand clear.":"";
        int known=RWFieldKnownTrap(n,pc,o);
        if(verb!="disarm")return known?"It's trapped. Shall I try to disarm it first?":"I can't safely work on that one.";
        // The leader can point out an already discovered trap. Otherwise a
        // specific request to check a visible chest needs a real Search roll.
        if(!known && (GetObjectType(o)!=OBJECT_TYPE_PLACEABLE || GetDistanceBetween(n,o)>2.5
            || !GetTrapDetectable(o) || !GetIsSkillSuccessful(n,SKILL_SEARCH,GetTrapDetectDC(o))))
            return "I couldn't find a trap on it.";
        if(!GetTrapDisarmable(o))return "I can't disarm that trap.";
        if(GetSkillRank(SKILL_DISABLE_TRAP,n,TRUE)<1)return "I haven't learned how to disarm traps.";
        if(phase==0)
        {
            SetLocalInt(n,"rw_field_phase",1);SetLocalInt(n,"rw_field_at",tick);
            AssignCommand(n,ClearAllActions(TRUE));AssignCommand(n,ActionUseSkill(SKILL_DISABLE_TRAP,o));
        }
        return "";
    }
    if(GetObjectType(o)==OBJECT_TYPE_TRIGGER)return "I'll leave that alone.";
    if(verb=="disarm")return "I couldn't find a trap on it.";
    if(GetLocked(o))
    {
        // Dynamically locked treasure may not support re-locking. NWN can
        // still resolve Open Lock against its current lock and DC.
        if(GetLockKeyRequired(o) || (!GetLockLockable(o) && !RWFieldPersonal(o)))return "That lock needs a key.";
        if(GetSkillRank(SKILL_OPEN_LOCK,n,TRUE)<1)return "I haven't learned to pick locks.";
        if(phase==0)
        {
            object tools=RWFieldTools(n);
            SetLocalInt(n,"rw_field_phase",2);SetLocalInt(n,"rw_field_at",tick);
            AssignCommand(n,ClearAllActions(TRUE));AssignCommand(n,ActionUseSkill(SKILL_OPEN_LOCK,o,0,tools));
        }
        else if(phase!=2 || elapsed>=10 || (elapsed>=2 && GetCurrentAction(n)==ACTION_INVALID))
            return "I couldn't get the lock to turn.";
        return "";
    }
    if(verb=="unlock")return "It's unlocked.";
    if(RWFieldPersonal(o))
    {
        // Only the opening player can claim personal loot. OnUsed may never
        // mark this object open. Do not force a GUI or inspect any private bag.
        if(phase==4)return "The lock is clear. The contents are yours to check.";
        if(GetDistanceBetween(pc,o)>2.0 || !LineOfSightObject(pc,o))
            return "It's unlocked. Come stand beside the chest and ask me to open it again.";
        if(GetCurrentAction(pc)!=ACTION_INVALID || IsInConversation(pc) || NWNX_Creature_GetIsBartering(pc))
            return "It's unlocked. Finish what you're doing and try opening it.";
        SetLocalInt(n,"rw_field_phase",4);
        AssignCommand(pc,ActionInteractObject(o));return "";
    }
    if(GetIsOpen(o))return "open";
    if(phase==3)return elapsed>=6?"It didn't open. You may have to try it yourself.":"";
    SetLocalInt(n,"rw_field_phase",3);SetLocalInt(n,"rw_field_at",tick);
    if(GetObjectType(o)==OBJECT_TYPE_DOOR)
    {
        AssignCommand(n,ClearAllActions(TRUE));AssignCommand(n,ActionOpenDoor(o));
    }
    else if(RWFieldPlain(o))AssignCommand(o,ActionPlayAnimation(ANIMATION_PLACEABLE_OPEN));
    else
    {
        // Scripted treasure can depend on the actual player. NPC interaction
        // alone does not open a loot window. Never force the window or move a
        // distant player. Use normal interaction only for an idle, adjacent PC.
        if(GetDistanceBetween(pc,o)>2.0 || !LineOfSightObject(pc,o) || GetCurrentAction(pc)!=ACTION_INVALID
            || IsInConversation(pc) || GetEventScript(o,EVENT_SCRIPT_PLACEABLE_ON_USED)!="")
            return "It's unlocked. You'll need to open it yourself.";
        AssignCommand(pc,ActionInteractObject(o));
    }
    return "";
}
