// The dev server runs this before on_mod_load. docker-compose-devkit.yml names it, nothing in the module does.
#include "devkit_lock"
#include "nwnx_admin"

void main()
{
    if (FindSubString(NWNX_Administration_GetServerName(), "DEV") < 0)
    {
        WriteTimestampedLogEntry("[DEVKIT] this isn't a DEV server, so the devkit stays off");
        return;
    }
    if (DevkitKeys() == "")
    {
        WriteTimestampedLogEntry("[DEVKIT] TFN_DEVKIT_CDKEYS is empty, so the devkit stays off");
        return;
    }
    object oModule = GetModule();
    SetLocalString(oModule, "devkit_chat_old", GetEventScript(oModule, EVENT_SCRIPT_MODULE_ON_PLAYER_CHAT));
    SetEventScript(oModule, EVENT_SCRIPT_MODULE_ON_PLAYER_CHAT, "devkit_chat");
    SetLocalInt(oModule, "devkit", TRUE);
    WriteTimestampedLogEntry("[DEVKIT] on");
    DelayCommand(0.5, ExecuteScript("devkit_tick", oModule));
}
