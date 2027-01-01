// Runs what dev/kit.py asks for. It writes development/devkit_req.txt: a request number, then a line that is
// "ping", "cmd <command>" or "run <script>". The answer goes to the server log as one line of JSON.
// Only ping works until a player with an allowed CD key is logged in.
#include "devkit_inc"

void DevkitAnswer(string sId, string sText)
{
    WriteTimestampedLogEntry("[DEVKIT] " + sId + " " + JsonDump(JsonString(sText)));
}

void DevkitRun(string sId, string sLine)
{
    if (sLine == "ping")
    {
        DevkitAnswer(sId, "on");
        return;
    }
    object oPC = DevkitPlayer();
    if (!GetIsObjectValid(oPC))
    {
        DevkitAnswer(sId, DEVKIT_LOCKED);
        return;
    }
    if (GetStringLeft(sLine, 4) == "cmd ")
    {
        DevkitAnswer(sId, DevkitCommand(oPC, GetSubString(sLine, 4, 9999)));
        return;
    }
    DeleteLocalString(OBJECT_SELF, "devkit_out");
    ExecuteScript(DevkitWord(sLine, 1), oPC);
    DevkitAnswer(sId, GetLocalString(OBJECT_SELF, "devkit_out"));
}

void main()
{
    DelayCommand(0.2, ExecuteScript("devkit_tick", OBJECT_SELF));
    string sFile = ResManGetFileContents("devkit_req", RESTYPE_TXT);
    int nEnd = FindSubString(sFile, "\n");
    if (nEnd < 1) return;
    string sId = GetStringLeft(sFile, nEnd);
    if (sId == GetLocalString(OBJECT_SELF, "devkit_last")) return;
    SetLocalString(OBJECT_SELF, "devkit_last", sId);
    // On its own, so a script that fails can't stop the timer.
    DelayCommand(0.0, DevkitRun(sId, GetSubString(sFile, nEnd + 1, 9999)));
}
