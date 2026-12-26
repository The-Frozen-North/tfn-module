// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Runs once when the module loads. Does nothing unless the server sets TFN_ROLEWEAVER=y.
#include "rw_core"
#include "nwnx_util"
void main()
{
    object m = GetModule();
    if (RWOn() || GetStringLowerCase(NWNX_Util_GetEnvironmentVariable("TFN_ROLEWEAVER")) != "y") return;
    if (!NWNX_PluginExists("NWNX_Redis"))
    {
        WriteTimestampedLogEntry("Role Weaver is switched on, but NWNX_Redis isn't. Leaving it off.");
        return;
    }
    SetLocalString(m, "rw_session", GetRandomUUID());
    SetLocalInt(m, "rw_on", TRUE);
    WriteTimestampedLogEntry("Role Weaver is on");
    ExecuteScript("rw_tick", m);
}
