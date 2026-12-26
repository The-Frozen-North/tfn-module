// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Follow and stay for a familiar, with the same flags the radial menu sets.
#include "nw_i0_generic"
void main()
{
    object owner=GetMaster();string order=GetLocalString(OBJECT_SELF,"rw_cp_order");
    if(!GetIsPC(owner) || GetAssociate(ASSOCIATE_TYPE_FAMILIAR,owner)!=OBJECT_SELF
        || GetIsDead(OBJECT_SELF) || GetIsPossessedFamiliar(OBJECT_SELF)
        || GetIsDMPossessed(OBJECT_SELF) || GetIsInCombat(OBJECT_SELF) || !GetCommandable())return;
    if(order!="companion:follow" && order!="companion:stay")return;
    ClearAllActions(TRUE);
    ResetHenchmenState();
    SetAssociateState(NW_ASC_MODE_STAND_GROUND,order=="companion:stay");
    SetAssociateState(NW_ASC_MODE_DEFEND_MASTER,FALSE);
    if(order=="companion:follow")ActionForceFollowObject(owner,3.0);
    SetLocalInt(OBJECT_SELF,"rw_cp_order_ok",TRUE);
}
