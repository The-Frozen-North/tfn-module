// Test helpers. Lives outside src/, so none of this ships with the module.
//
// A suite is a script named test_*. It calls the Check functions and finishes
// with EndSuite(). run.py reads the results from the server log.
#include "nwnx_testplayer"
#include "nwnx_creature"

void Report(string sResult, string sWhat, string sDetail = "")
{
    WriteTimestampedLogEntry("[TEST] " + sResult + " " + GetLocalString(GetModule(), "test_suite") + ": " + sWhat +
        (sDetail == "" ? "" : " -- " + sDetail));
}

void Check(int bOk, string sWhat, string sDetail = "")
{
    Report(bOk ? "PASS" : "FAIL", sWhat, bOk ? "" : sDetail);
}

// For behaviour we know is wrong. Passing means someone fixed it: change it to Check then.
void KnownBug(int bOk, string sWhat, string sDetail = "")
{
    Report(bOk ? "FAIL" : "KNOWN", sWhat, bOk ? "this known bug is fixed, change KnownBug to Check" : sDetail);
}

void CheckInt(int nGot, int nWant, string sWhat)
{
    Check(nGot == nWant, sWhat, "got " + IntToString(nGot) + ", expected " + IntToString(nWant));
}

void CheckString(string sGot, string sWant, string sWhat)
{
    Check(sGot == sWant, sWhat, "got '" + sGot + "', expected '" + sWant + "'");
}

void CheckFloat(float fGot, float fWant, string sWhat, float fSlack = 0.01)
{
    Check(fabs(fGot - fWant) <= fSlack, sWhat, "got " + FloatToString(fGot, 0, 4) + ", expected " + FloatToString(fWant, 0, 4));
}

location TestLocation(float x = 5.0, float y = 5.0)
{
    return Location(GetObjectByTag("_BASE"), Vector(x, y, 0.0), 0.0);
}

object MakeCreature(string sResRef = "nw_commale")
{
    object o = CreateObject(OBJECT_TYPE_CREATURE, sResRef, TestLocation());
    if (!GetIsObjectValid(o)) Report("FAIL", "could not create " + sResRef);
    return o;
}

// A human player with 10 in every ability and a CD key of its own, so no two tests share saved data.
object MakePC(int nXP = 0)
{
    object oModule = GetModule();
    int n = GetLocalInt(oModule, "test_pcs") + 1;
    SetLocalInt(oModule, "test_pcs", n);

    object oPC = MakeCreature();
    int i;
    for (i = ABILITY_STRENGTH; i <= ABILITY_CHARISMA; i++) NWNX_Creature_SetRawAbilityScore(oPC, i, 10);
    if (!NWNX_TestPlayer_Attach(oPC, "Tester" + IntToString(n), "TESTKEY" + IntToString(n)))
        Report("FAIL", "could not attach a test player");
    NWNX_TestPlayer_GiveReputation(oPC);
    if (nXP > 0) SetXP(oPC, nXP);
    return oPC;
}

void RemovePC(object oPC)
{
    NWNX_TestPlayer_Detach(oPC);
    DestroyObject(oPC);
}

void EndSuite()
{
    Report("END", "finished");
    SetLocalInt(GetModule(), "test_running", FALSE);
}
