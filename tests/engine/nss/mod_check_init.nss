// Replaces the module's mod_check_init on the test server only. It runs on the
// module heartbeat, waits for on_mod_load to finish, then runs every suite in TFN_TESTS.
#include "inc_test"
#include "nwnx_admin"
#include "nwnx_util"
#include "util_i_csvlists"

void Next(int n)
{
    object oModule = GetModule();
    if (GetLocalInt(oModule, "test_running"))
    {
        DelayCommand(0.5, Next(n));
        return;
    }
    string sSuite = GetListItem(NWNX_Util_GetEnvironmentVariable("TFN_TESTS"), n);
    if (sSuite == "")
    {
        WriteTimestampedLogEntry("[TEST] DONE");
        DelayCommand(1.0, NWNX_Administration_ShutdownServer());
        return;
    }
    SetLocalString(oModule, "test_suite", sSuite);
    SetLocalInt(oModule, "test_running", TRUE);
    Report("START", "started");
    ExecuteScript(sSuite, oModule);
    DelayCommand(0.5, Next(n + 1));
}

void main()
{
    object oModule = GetModule();
    if (GetLocalInt(oModule, "treasure_ready") != 1) return;
    SetEventScript(oModule, EVENT_SCRIPT_MODULE_ON_HEARTBEAT, "");
    NWNX_Util_SetInstructionLimit(-1);
    DelayCommand(1.0, Next(0));
}
