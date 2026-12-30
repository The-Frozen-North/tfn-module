// The descriptions we change, in English for everyone and translated per player.
// A real client has to show them, so this only checks what the server holds and sends.
#include "inc_test"
#include "inc_tlk"

void CheckDescription(int nStrRef, string sEnglish, string sName)
{
    Check(FindSubString(GetStringByStrRef(nStrRef), sEnglish) >= 0, sName + " in English", GetStringByStrRef(nStrRef));
    CheckString(GetTlkTranslation(nStrRef, PLAYER_LANGUAGE_ENGLISH), "", sName + " isn't translated for English players");
    CheckString(GetTlkTranslation(nStrRef, PLAYER_LANGUAGE_INVALID), "", sName + " isn't translated when the language is unknown");
    int n;
    for (n = PLAYER_LANGUAGE_FRENCH; n <= PLAYER_LANGUAGE_POLISH; n++)
    {
        string sText = GetTlkTranslation(nStrRef, n);
        Check(sText != "" && sText != GetStringByStrRef(nStrRef), sName + " in language " + IntToString(n));
    }
}

void main()
{
    CheckDescription(40067, "Move Silently and Hide", "stealth");
    CheckDescription(6026, "shurikens", "flurry of blows");
    CheckDescription(6099, "Level 1-6: +2", "barkskin");
    CheckDescription(3782, "2 Turns / Level", "darkfire");
    CheckDescription(3764, "2 Turns / Level", "flame weapon");
    CheckDescription(54, "every four caster levels", "divine favor");
    CheckDescription(3770, "+2 enhancement bonus.", "greater magic weapon");
    CheckDescription(3772, "per 4 caster levels", "magic vestment");
    CheckDescription(2689, "+9 bonus", "bigby's forceful hand");
    CheckDescription(6114, "lowest Hit Dice.", "circle of death");
    CheckDescription(2371, "1 round / level", "greater sanctuary");
    CheckDescription(6518, "+20 bonus", "true seeing");
    CheckDescription(6544, "attempted to be disarmed", "find traps");
    CheckDescription(2812, "for 1 turn, plus", "divine might");
    CheckDescription(2814, "for 1 turn, plus", "divine shield");
    CheckDescription(8781, "5 rounds per 2 points", "divine wrath");
    CheckDescription(9018, "5 rounds per 2 points", "champion of torm");
    CheckDescription(111717, "until you shield someone else", "heroic shield");
    CheckDescription(111713, "until another is shielded", "purple dragon knight");
    CheckDescription(111773, "Special:", "material item property");

    Check(FindSubString(GetStringByStrRef(6190), "This spell will unlock") >= 0, "knock keeps the game's text");
    Check(FindSubString(GetStringByStrRef(2371), "diminishing") < 0, "greater sanctuary promises no shorter repeat casts");
    Check(FindSubString(GetStringByStrRef(6187), "diminishing") < 0, "invisibility keeps the game's text");

    object oPC = MakePC();
    int n;
    for (n = PLAYER_LANGUAGE_FRENCH; n <= PLAYER_LANGUAGE_POLISH; n++) TranslateTlkOverrides(oPC, n);
    ExecuteScript("tlk_translate", oPC);
    Check(GetIsObjectValid(oPC), "a player can be sent every language");
    RemovePC(oPC);
    EndSuite();
}
