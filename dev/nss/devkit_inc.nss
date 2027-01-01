// Cheats for testing on a dev server. Nothing in dev/ is packed into the module.
// Every command goes through DevkitCommand, from /dev in chat or from dev/kit.py.
#include "inc_henchman"
#include "inc_quest"
#include "inc_debug"
#include "nwnx_creature"
#include "devkit_lock"
#include "nw_inc_nui"

const string DEVKIT_HELP = "state | who | areas [text] | near [metres]\n"
    + "tp <area> [x y] | goto <npc> | bring <npc> | talk <npc>\n"
    + "speed [times] | god [off] | invis [off] | heal | rest | reveal\n"
    + "level <1-12> | xp <amount> | gold <amount> | item <resref> [count]\n"
    + "spawn <resref> [hostile] | kill [npc] | killall [metres] | hurt [hit points]\n"
    + "shop [blueprint] | chest [item resref]\n"
    + "hire <name> | dismiss | quest [tag] [stage]\n"
    + "option <name> [number, or clear] | int <name> [number] | modint <name> [number]\n"
    + "windows | closewindows | script <name> [npc] | hour <0-23> | save";

// Word n of a line, counting from 0.
string DevkitWord(string sLine, int n)
{
    int nEnd;
    while (TRUE)
    {
        while (GetStringLeft(sLine, 1) == " ") sLine = GetSubString(sLine, 1, 9999);
        nEnd = FindSubString(sLine, " ");
        if (n == 0) return nEnd < 0 ? sLine : GetStringLeft(sLine, nEnd);
        if (nEnd < 0) return "";
        sLine = GetSubString(sLine, nEnd, 9999);
        n--;
    }
    return "";
}

// Everything after the first word, so names can have spaces.
string DevkitRest(string sLine)
{
    int nEnd = FindSubString(sLine, " ");
    return nEnd < 0 ? "" : GetSubString(sLine, nEnd + 1, 9999);
}

int DevkitHas(string sText, string sPart)
{
    return FindSubString(GetStringLowerCase(sText), GetStringLowerCase(sPart)) >= 0;
}

string DevkitPlace(object o)
{
    vector v = GetPosition(o);
    return GetResRef(GetArea(o)) + " " + FloatToString(v.x, 0, 1) + " " + FloatToString(v.y, 0, 1);
}

// An exact resref wins. Otherwise the first area with the text in its resref or name.
object DevkitArea(string sText)
{
    object oFound, oArea = GetFirstArea();
    while (GetIsObjectValid(oArea))
    {
        if (GetResRef(oArea) == GetStringLowerCase(sText)) return oArea;
        if (!GetIsObjectValid(oFound) && GetStringLeft(GetResRef(oArea), 1) != "_"
            && (DevkitHas(GetResRef(oArea), sText) || DevkitHas(GetName(oArea), sText))) oFound = oArea;
        oArea = GetNextArea();
    }
    return oFound;
}

// Somewhere people can stand: a waypoint, then a door, then a creature, then the middle.
location DevkitSpot(object oArea)
{
    object oWay, oDoor, oMob, o = GetFirstObjectInArea(oArea);
    while (GetIsObjectValid(o))
    {
        int nType = GetObjectType(o);
        if (nType == OBJECT_TYPE_WAYPOINT && !GetIsObjectValid(oWay)) oWay = o;
        if (nType == OBJECT_TYPE_DOOR && !GetIsObjectValid(oDoor)) oDoor = o;
        if (nType == OBJECT_TYPE_CREATURE && !GetIsPC(o) && !GetIsObjectValid(oMob)) oMob = o;
        o = GetNextObjectInArea(oArea);
    }
    if (GetIsObjectValid(oWay)) return GetLocation(oWay);
    if (GetIsObjectValid(oDoor)) return GetLocation(oDoor);
    if (GetIsObjectValid(oMob)) return GetLocation(oMob);
    return Location(oArea, Vector(GetAreaSize(AREA_WIDTH, oArea) * 5.0, GetAreaSize(AREA_HEIGHT, oArea) * 5.0), 0.0);
}

// A creature by tag, resref or part of its name. The player's own area first, then everywhere.
object DevkitNPC(object oPC, string sText)
{
    int i = 1;
    object o = GetNearestObject(OBJECT_TYPE_CREATURE, oPC, i);
    while (GetIsObjectValid(o))
    {
        if (GetTag(o) == sText || GetResRef(o) == sText || DevkitHas(GetName(o), sText)) return o;
        o = GetNearestObject(OBJECT_TYPE_CREATURE, oPC, ++i);
    }
    o = GetObjectByTag(sText);
    if (GetIsObjectValid(o)) return o;
    object oArea = GetFirstArea();
    while (GetIsObjectValid(oArea))
    {
        o = GetFirstObjectInArea(oArea, OBJECT_TYPE_CREATURE);
        while (GetIsObjectValid(o))
        {
            if (!GetIsPC(o) && (GetResRef(o) == sText || DevkitHas(GetName(o), sText))) return o;
            o = GetNextObjectInArea(oArea, OBJECT_TYPE_CREATURE);
        }
        oArea = GetNextArea();
    }
    return OBJECT_INVALID;
}

void DevkitJump(object oWho, location lWhere)
{
    AssignCommand(oWho, ClearAllActions(TRUE));
    AssignCommand(oWho, JumpToLocation(lWhere));
}

void DevkitKill(object o)
{
    SetImmortal(o, FALSE);
    SetPlotFlag(o, FALSE);
    ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(GetCurrentHitPoints(o) + 11, DAMAGE_TYPE_DIVINE, DAMAGE_POWER_ENERGY), o);
}

void DevkitDropEffects(object o, string sTag)
{
    effect e = GetFirstEffect(o);
    while (GetIsEffectValid(e))
    {
        if (GetEffectTag(e) == sTag) RemoveEffect(o, e);
        e = GetNextEffect(o);
    }
}

string DevkitWindows(object oPC)
{
    string sOut;
    int i, nToken = NuiGetNthWindow(oPC, 0);
    while (nToken > 0)
    {
        sOut += (i ? ", " : "") + NuiGetWindowId(oPC, nToken);
        nToken = NuiGetNthWindow(oPC, ++i);
    }
    return sOut;
}

string DevkitState(object oPC)
{
    json j = JsonObject();
    j = JsonObjectSet(j, "name", JsonString(GetName(oPC)));
    j = JsonObjectSet(j, "player", JsonString(GetPCPlayerName(oPC)));
    j = JsonObjectSet(j, "area", JsonString(GetResRef(GetArea(oPC))));
    vector v = GetPosition(oPC);
    j = JsonObjectSet(j, "x", JsonFloat(v.x));
    j = JsonObjectSet(j, "y", JsonFloat(v.y));
    j = JsonObjectSet(j, "level", JsonInt(GetHitDice(oPC)));
    j = JsonObjectSet(j, "xp", JsonInt(GetXP(oPC)));
    j = JsonObjectSet(j, "gold", JsonInt(GetGold(oPC)));
    j = JsonObjectSet(j, "hp", JsonInt(GetCurrentHitPoints(oPC)));
    j = JsonObjectSet(j, "max_hp", JsonInt(GetMaxHitPoints(oPC)));
    j = JsonObjectSet(j, "dead", JsonBool(GetIsDead(oPC)));
    j = JsonObjectSet(j, "in_combat", JsonBool(GetIsInCombat(oPC)));
    j = JsonObjectSet(j, "in_conversation", JsonBool(IsInConversation(oPC)));
    json jHench = JsonArray();
    int i = 1;
    object oHench = GetHenchman(oPC, i);
    while (GetIsObjectValid(oHench))
    {
        jHench = JsonArrayInsert(jHench, JsonString(GetTag(oHench)));
        oHench = GetHenchman(oPC, ++i);
    }
    j = JsonObjectSet(j, "henchmen", jHench);
    j = JsonObjectSet(j, "windows", JsonString(DevkitWindows(oPC)));
    j = JsonObjectSet(j, "ai_on", JsonBool(GetLocalInt(GetModule(), "rw_on")));
    return JsonDump(j);
}

// Hires a henchman the way the dialogue scripts do, without the talk or the price.
string DevkitHire(object oPC, string sName)
{
    if (GetStringLeft(sName, 4) != "hen_") sName = "hen_" + sName;
    object oHench = GetObjectByTag(sName);
    if (!GetIsObjectValid(oHench)) oHench = CreateObject(OBJECT_TYPE_CREATURE, sName, GetLocation(oPC));
    if (!GetIsObjectValid(oHench)) return "ERROR no henchman called " + sName;
    DevkitJump(oHench, GetLocation(oPC));
    SetMaster(oHench, oPC);
    if (GetMaster(oHench) != oPC) return "ERROR " + sName + " wasn't hired. Dead, or the party is full?";
    ExecuteScript("hen_ai_ask", oHench);
    return "hired " + sName;
}

// Returns what happened. Anything that went wrong starts with ERROR.
string DevkitCommand(object oPC, string sLine)
{
    if (!DevkitAllowed(oPC)) return DEVKIT_LOCKED;
    string sCmd = GetStringLowerCase(DevkitWord(sLine, 0));
    string sA = DevkitWord(sLine, 1);
    string sB = DevkitWord(sLine, 2);
    string sRest = DevkitRest(sLine);
    object o;
    int i;

    if (sCmd == "" || sCmd == "help") return DEVKIT_HELP;
    if (sCmd == "who")
    {
        string sOut;
        o = GetFirstPC();
        while (GetIsObjectValid(o))
        {
            sOut += GetPCPlayerName(o) + " as " + GetName(o) + " in " + DevkitPlace(o) + "\n";
            o = GetNextPC();
        }
        return sOut == "" ? "nobody is on" : sOut;
    }
    if (sCmd == "areas")
    {
        string sOut;
        o = GetFirstArea();
        while (GetIsObjectValid(o))
        {
            if (sRest == "" || DevkitHas(GetResRef(o), sRest) || DevkitHas(GetName(o), sRest))
                sOut += GetResRef(o) + "  " + GetName(o) + "\n";
            o = GetNextArea();
        }
        return sOut == "" ? "ERROR no area has that in its name" : sOut;
    }
    if (sCmd == "hour") { SetTime(StringToInt(sA), 0, 0, 0); return "it's " + IntToString(GetTimeHour()) + ":00"; }
    if (sCmd == "modint")
    {
        if (sB != "") SetLocalInt(GetModule(), sA, StringToInt(sB));
        return sA + " = " + IntToString(GetLocalInt(GetModule(), sA));
    }

    if (sCmd == "state") return DevkitState(oPC);
    if (!GetIsObjectValid(GetArea(oPC))) return "ERROR the player is still loading an area";

    if (sCmd == "near")
    {
        float fRange = sA == "" ? 20.0 : StringToFloat(sA);
        string sOut;
        i = 1;
        o = GetNearestObject(OBJECT_TYPE_CREATURE | OBJECT_TYPE_DOOR | OBJECT_TYPE_PLACEABLE, oPC, i);
        while (GetIsObjectValid(o) && GetDistanceBetween(o, oPC) <= fRange && i < 60)
        {
            sOut += FloatToString(GetDistanceBetween(o, oPC), 0, 1) + "m  " + GetTag(o) + "  " + GetName(o) + "\n";
            o = GetNearestObject(OBJECT_TYPE_CREATURE | OBJECT_TYPE_DOOR | OBJECT_TYPE_PLACEABLE, oPC, ++i);
        }
        return sOut == "" ? "nothing there" : sOut;
    }
    if (sCmd == "tp")
    {
        o = DevkitArea(sA);
        string sX = sB, sY = DevkitWord(sLine, 3);
        if (!GetIsObjectValid(o) || (sB != "" && sY == "")) { o = DevkitArea(sRest); sX = ""; }
        if (!GetIsObjectValid(o)) return "ERROR no area called " + sRest + ". Try: areas <part of the name>";
        DevkitJump(oPC, sX == "" ? DevkitSpot(o) : Location(o, Vector(StringToFloat(sX), StringToFloat(sY)), 0.0));
        return "going to " + GetResRef(o) + " (" + GetName(o) + ")";
    }
    if (sCmd == "goto" || sCmd == "bring" || sCmd == "talk")
    {
        o = sRest == "" ? OBJECT_INVALID : DevkitNPC(oPC, sRest);
        if (!GetIsObjectValid(o)) return "ERROR nobody called " + sRest;
        if (sCmd == "bring") { DevkitJump(o, GetLocation(oPC)); return "bringing " + GetName(o); }
        if (GetArea(o) != GetArea(oPC) || GetDistanceBetween(o, oPC) > 3.0) DevkitJump(oPC, GetLocation(o));
        if (sCmd == "goto") return "going to " + GetName(o) + " in " + DevkitPlace(o);
        if (GetArea(o) != GetArea(oPC)) return "ERROR going to " + GetName(o) + " first. Talk again once the area has loaded";
        AssignCommand(o, ClearAllActions(TRUE));
        AssignCommand(o, DelayCommand(0.5, ActionStartConversation(oPC, "", FALSE, FALSE)));
        return "talking to " + GetName(o);
    }
    if (sCmd == "speed")
    {
        float f = sA == "" ? 4.0 : StringToFloat(sA);
        if (f < 0.1 || f > 10.0) return "ERROR speed is 0.1 to 10. 1 is normal";
        NWNX_Creature_SetMovementRateFactorCap(oPC, f > 1.5 ? f : 1.5);
        NWNX_Creature_SetMovementRateFactor(oPC, f);
        return "speed is " + FloatToString(f, 0, 1);
    }
    if (sCmd == "god") { SetPlotFlag(oPC, sA != "off"); return "god " + (sA == "off" ? "off" : "on"); }
    if (sCmd == "invis")
    {
        DevkitDropEffects(oPC, "devkit_invis");
        if (sA != "off") ApplyEffectToObject(DURATION_TYPE_PERMANENT, TagEffect(SupernaturalEffect(EffectEthereal()), "devkit_invis"), oPC);
        return "invis " + (sA == "off" ? "off" : "on");
    }
    if (sCmd == "heal")
    {
        if (GetIsDead(oPC)) ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectResurrection(), oPC);
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectHeal(GetMaxHitPoints(oPC)), oPC);
        return "healed";
    }
    if (sCmd == "rest") { ForceRest(oPC); return "rested"; }
    if (sCmd == "reveal") { ExploreAreaForPlayer(GetArea(oPC), oPC); return "map revealed"; }
    if (sCmd == "level")
    {
        i = StringToInt(sA);
        if (i < 1 || i > 12) return "ERROR level is 1 to 12";
        SetXP(oPC, i * (i - 1) * 500);
        return "XP is enough for level " + sA + ". Level up with the button in game";
    }
    if (sCmd == "xp") { GiveXPToCreature(oPC, StringToInt(sA)); return "XP is " + IntToString(GetXP(oPC)); }
    if (sCmd == "gold") { GiveGoldToCreature(oPC, StringToInt(sA)); return "gold is " + IntToString(GetGold(oPC)); }
    if (sCmd == "item")
    {
        o = CreateItemOnObject(sA, oPC, sB == "" ? 1 : StringToInt(sB));
        if (!GetIsObjectValid(o)) return "ERROR no item blueprint called " + sA;
        SetIdentified(o, TRUE);
        return "made " + GetName(o);
    }
    if (sCmd == "spawn")
    {
        o = CreateObject(OBJECT_TYPE_CREATURE, sA, GetLocation(oPC));
        if (!GetIsObjectValid(o)) return "ERROR no creature blueprint called " + sA;
        if (sB == "hostile") ChangeToStandardFaction(o, STANDARD_FACTION_HOSTILE);
        return "made " + GetName(o);
    }
    if (sCmd == "hurt")
    {
        // More than the character has kills it, which tests death.
        ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(sA == "" ? 10 : StringToInt(sA), DAMAGE_TYPE_DIVINE), oPC);
        return "hit points are " + IntToString(GetCurrentHitPoints(oPC));
    }
    if (sCmd == "shop")
    {
        o = CreateObject(OBJECT_TYPE_STORE, sA == "" ? "merchant1" : sA, GetLocation(oPC));
        if (!GetIsObjectValid(o)) return "ERROR no shop blueprint called " + sA;
        DestroyObject(o, 600.0);
        DelayCommand(0.5, OpenStore(o, oPC));
        return "opening " + GetName(o);
    }
    if (sCmd == "chest")
    {
        o = CreateObject(OBJECT_TYPE_PLACEABLE, "plc_chest1", GetLocation(oPC));
        if (!GetIsObjectValid(o)) return "ERROR no chest blueprint";
        SetName(o, "Dev chest");
        if (!GetIsObjectValid(CreateItemOnObject(sA == "" ? "nw_it_torch001" : sA, o))) return "ERROR no item blueprint called " + sA;
        DestroyObject(o, 300.0);
        return "made Dev chest";
    }
    if (sCmd == "kill")
    {
        o = sRest == "" ? GetNearestCreature(CREATURE_TYPE_REPUTATION, REPUTATION_TYPE_ENEMY, oPC, 1, CREATURE_TYPE_IS_ALIVE, TRUE) : DevkitNPC(oPC, sRest);
        if (!GetIsObjectValid(o)) return "ERROR nothing to kill";
        AssignCommand(oPC, DevkitKill(o));    // the player gets the credit
        return "killed " + GetName(o);
    }
    if (sCmd == "killall")
    {
        float fRange = sA == "" ? 30.0 : StringToFloat(sA);
        int n;
        i = 1;
        o = GetNearestCreature(CREATURE_TYPE_REPUTATION, REPUTATION_TYPE_ENEMY, oPC, i, CREATURE_TYPE_IS_ALIVE, TRUE);
        while (GetIsObjectValid(o) && GetDistanceBetween(o, oPC) <= fRange)
        {
            AssignCommand(oPC, DevkitKill(o));
            n++;
            o = GetNearestCreature(CREATURE_TYPE_REPUTATION, REPUTATION_TYPE_ENEMY, oPC, ++i, CREATURE_TYPE_IS_ALIVE, TRUE);
        }
        return "killed " + IntToString(n);
    }
    if (sCmd == "hire") return DevkitHire(oPC, GetStringLowerCase(sA));
    if (sCmd == "dismiss")
    {
        int n;
        o = GetHenchman(oPC);
        while (GetIsObjectValid(o) && n < 10)
        {
            ClearMaster(o, FALSE);
            n++;
            o = GetHenchman(oPC);
        }
        return "dismissed " + IntToString(n);
    }
    if (sCmd == "quest")
    {
        if (sA == "") return "ERROR give a quest tag, such as quest b_goblin 1";
        if (sB != "") SetQuestEntry(oPC, sA, StringToInt(sB));
        return sA + " is at stage " + IntToString(GetQuestEntry(oPC, sA));
    }
    if (sCmd == "option")
    {
        string sKey = GetPCPublicCDKey(oPC, TRUE);
        if (sB == "clear") DeleteCampaignVariable(sKey, sA);
        else if (sB != "") SetCampaignInt(sKey, sA, StringToInt(sB));
        return sA + " = " + IntToString(GetCampaignInt(sKey, sA));
    }
    if (sCmd == "int")
    {
        if (sB != "") SetLocalInt(oPC, sA, StringToInt(sB));
        return sA + " = " + IntToString(GetLocalInt(oPC, sA));
    }
    if (sCmd == "windows") { string sOpen = DevkitWindows(oPC); return sOpen == "" ? "no windows are open" : sOpen; }
    if (sCmd == "closewindows")
    {
        while (NuiGetNthWindow(oPC, 0) > 0 && i++ < 30) NuiDestroy(oPC, NuiGetNthWindow(oPC, 0));
        return "closed " + IntToString(i);
    }
    if (sCmd == "script")
    {
        o = sB == "" ? oPC : DevkitNPC(oPC, sB);
        if (!GetIsObjectValid(o)) return "ERROR nobody called " + sB;
        ExecuteScript(sA, o);
        return "ran " + sA + " on " + GetName(o);
    }
    if (sCmd == "save") { ExportSingleCharacter(oPC); return "saved"; }
    return "ERROR no command called " + sCmd + ". Try: help";
}
