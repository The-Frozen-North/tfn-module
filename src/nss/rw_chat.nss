// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Called by on_nwnx_chat for player Talk while Role Weaver is on.
#include "rw_chat_inc"
void main()
{
    RWHandleChat(NWNX_Chat_GetSender(), NWNX_Chat_GetMessage());
}
