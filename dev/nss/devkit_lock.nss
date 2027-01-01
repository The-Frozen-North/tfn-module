// Who may use the devkit: players whose public CD key is in TFN_DEVKIT_CDKEYS. An empty list means nobody.
#include "nwnx_util"

const string DEVKIT_LOCKED = "ERROR locked. Log in with a CD key listed in TFN_DEVKIT_CDKEYS first";

string DevkitKeys()
{
    return NWNX_Util_GetEnvironmentVariable("TFN_DEVKIT_CDKEYS");
}

int DevkitAllowed(object oPC)
{
    if (!GetIsPC(oPC)) return FALSE;
    string sKey = GetPCPublicCDKey(oPC);
    // 8 characters, so an empty or cut key can't match.
    return GetStringLength(sKey) == 8 && FindSubString("," + DevkitKeys() + ",", "," + sKey + ",") >= 0;
}

// The allowed player that requests from dev/kit.py act on.
object DevkitPlayer()
{
    object oPC = GetFirstPC();
    while (GetIsObjectValid(oPC))
    {
        if (DevkitAllowed(oPC)) return oPC;
        oPC = GetNextPC();
    }
    return OBJECT_INVALID;
}
