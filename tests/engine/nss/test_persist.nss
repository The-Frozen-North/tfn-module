// Everything saved on a character or CD key has to come back the same.
#include "inc_test"
#include "inc_general"
#include "inc_key"

void main()
{
    object oPC = MakePC(), oOther = MakePC();

    CheckInt(SQLocalsPlayer_GetInt(oPC, "x"), 0, "an unset int is 0");
    SQLocalsPlayer_SetInt(oPC, "x", -5);
    CheckInt(SQLocalsPlayer_GetInt(oPC, "x"), -5, "int");
    SQLocalsPlayer_SetInt(oPC, "x", 2147483647);
    CheckInt(SQLocalsPlayer_GetInt(oPC, "x"), 2147483647, "largest int, overwriting");
    SQLocalsPlayer_SetFloat(oPC, "x", 1.25);
    CheckFloat(SQLocalsPlayer_GetFloat(oPC, "x"), 1.25, "float");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "x"), 2147483647, "an int and a float can share a name");
    SQLocalsPlayer_SetString(oPC, "s", "it's \"quoted\"; DROP TABLE x;--");
    CheckString(SQLocalsPlayer_GetString(oPC, "s"), "it's \"quoted\"; DROP TABLE x;--", "string with quotes");
    SQLocalsPlayer_SetObject(oPC, "o", oOther);
    Check(SQLocalsPlayer_GetObject(oPC, "o") == oOther, "object");
    vector v = Vector(1.5, -2.5, 3.5);
    SQLocalsPlayer_SetVector(oPC, "v", v);
    Check(SQLocalsPlayer_GetVector(oPC, "v") == v, "vector");
    location l = GetLocation(oPC), l2;
    SQLocalsPlayer_SetLocation(oPC, "l", l);
    l2 = SQLocalsPlayer_GetLocation(oPC, "l");
    Check(GetAreaFromLocation(l2) == GetAreaFromLocation(l) && GetDistanceBetweenLocations(l, l2) < 0.1, "location");
    CheckInt(SQLocalsPlayer_GetInt(oOther, "x"), 0, "players don't share values");
    SQLocalsPlayer_DeleteInt(oPC, "x");
    CheckInt(SQLocalsPlayer_GetInt(oPC, "x"), 0, "delete");
    CheckFloat(SQLocalsPlayer_GetFloat(oPC, "x"), 1.25, "deleting an int leaves the float");

    // These build "WHERE AND ...", which SQLite rejects.
    SQLocalsPlayer_SetInt(oPC, "n1", 1);
    KnownBug(SQLocalsPlayer_IsSet(oPC, "n1", SQLOCALSPLAYER_TYPE_INT), "IsSet", "always false: broken SQL in inc_sql");
    KnownBug(SQLocalsPlayer_Count(oPC, SQLOCALSPLAYER_TYPE_INT) > 0, "Count by type", "always 0: broken SQL in inc_sql");
    SQLocalsPlayer_Delete(oPC, SQLOCALSPLAYER_TYPE_INT, "n1");
    KnownBug(SQLocalsPlayer_GetInt(oPC, "n1") == 0, "Delete by type and name", "deletes nothing: broken SQL in inc_sql");

    CheckInt(IncrementPlayerStatistic(oPC, "deaths", 2) >= 0, TRUE, "statistics can be added to");
    IncrementPlayerStatistic(oPC, "deaths");
    CheckInt(GetPlayerStatistic(oPC, "deaths"), 3, "character statistic");
    CheckInt(GetPlayerStatistic(oPC, "deaths", TRUE), 3, "CD key statistic");
    CheckInt(GetPlayerStatistic(oOther, "deaths", TRUE), 0, "CD keys are separate");
    SetPlayerStatisticString(oPC, "who", "Bob");
    CheckString(GetPlayerStatisticString(oPC, "who"), "Bob", "text statistic");

    SetCdkeyInt(oPC, "tests", "n", 42);
    CheckInt(GetCdkeyInt(oPC, "tests", "n"), 42, "CD key int");
    SetCdkeyString(oPC, "tests", "s", "it's");
    CheckString(GetCdkeyString(oPC, "tests", "s"), "it's", "CD key string");
    CheckInt(GetCdkeyInt(oOther, "tests", "n"), 0, "CD key values aren't shared");

    object oKey = CreateItemOnObject("nw_it_mpotion001", oPC, 1, "test_key");
    AddKeyToPlayer(oPC, oKey);
    Check(GetHasKey(oPC, "test_key"), "a key goes in the key bag");
    KnownBug(GetNumKeysOwned(oPC) == 1, "keys can be counted", "always 0: broken SQL, and it matches on * instead of %");
    RemoveKeyFromPlayer(oPC, "test_key");
    Check(!GetHasKey(oPC, "test_key"), "and comes out again");

    RemovePC(oPC);
    RemovePC(oOther);
    EndSuite();
}
