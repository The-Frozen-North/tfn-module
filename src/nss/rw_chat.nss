// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Called by on_nwnx_chat for player Talk and party chat while Role Weaver is on.
#include "rw_chat_inc"
void main()
{
    if (NWNX_Chat_GetChannel() == NWNX_CHAT_CHANNEL_PLAYER_PARTY)
        RWHandlePartyChat(NWNX_Chat_GetSender(), NWNX_Chat_GetMessage());
    else
        RWHandleChat(NWNX_Chat_GetSender(), NWNX_Chat_GetMessage());
}
