#include "nwnx_admin"
#include "nwnx_util"
#include "inc_webhook"

void main()
{
    object oModule = GetModule();

    if (GetLocalInt(oModule, "treasure_ready") == 1)
    {
        // on_mod_load calls this directly when TFN_FAST_READY=1; otherwise the
        // first heartbeat reaches it.
        if (GetLocalInt(oModule, "init_complete") == 1) return;

        NWNX_Util_SetInstructionLimit(-1);
        NWNX_Administration_SetPlayerPassword(GetLocalString(oModule, "PlayerPassword"));
        NWNX_Administration_SetDMPassword(GetLocalString(oModule, "DMPassword"));
        SetEventScript(oModule, EVENT_SCRIPT_MODULE_ON_HEARTBEAT, "on_mod_heartb");
        ServerWebhook("The Frozen North is ready!", "The Frozen North server is ready for players to login.");
        SetLocalInt(oModule, "init_complete", 1);
        WriteTimestampedLogEntry("Module startup complete.");
        return;
    }

    SpeakString("Initializing...", TALKVOLUME_SHOUT);
}
