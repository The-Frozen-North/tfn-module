// The descriptions in tlk_overrides.nss, for players whose game isn't in English.
//
// tlk_overrides sets the English text for everyone. A player who uses another
// language gets a translation on top of it at login, from inc_tlk_*.nss.
#include "nwnx_player"
#include "inc_tlk_de"
#include "inc_tlk_es"
#include "inc_tlk_fr"
#include "inc_tlk_it"
#include "inc_tlk_pl"

// Our text for nStrRef in one of the PLAYER_LANGUAGE_* languages.
// "" if there's no translation, or the language is English or unknown.
string GetTlkTranslation(int nStrRef, int nLanguage)
{
    switch (nLanguage)
    {
        case PLAYER_LANGUAGE_FRENCH:  return TlkFrench(nStrRef);
        case PLAYER_LANGUAGE_GERMAN:  return TlkGerman(nStrRef);
        case PLAYER_LANGUAGE_ITALIAN: return TlkItalian(nStrRef);
        case PLAYER_LANGUAGE_SPANISH: return TlkSpanish(nStrRef);
        case PLAYER_LANGUAGE_POLISH:  return TlkPolish(nStrRef);
    }
    return "";
}

void TranslateTlkOverride(object oPC, int nStrRef, int nLanguage)
{
    string sText = GetTlkTranslation(nStrRef, nLanguage);
    if (sText != "") NWNX_Player_SetTlkOverride(oPC, nStrRef, sText);
}

// Lasts until the player logs out, so call it on every login.
void TranslateTlkOverrides(object oPC, int nLanguage)
{
    TranslateTlkOverride(oPC, 40067, nLanguage);  // stealth
    TranslateTlkOverride(oPC, 6026, nLanguage);   // flurry of blows
    TranslateTlkOverride(oPC, 6099, nLanguage);   // barkskin
    TranslateTlkOverride(oPC, 3782, nLanguage);   // darkfire
    TranslateTlkOverride(oPC, 3764, nLanguage);   // flame weapon
    TranslateTlkOverride(oPC, 54, nLanguage);     // divine favor
    TranslateTlkOverride(oPC, 3770, nLanguage);   // greater magic weapon
    TranslateTlkOverride(oPC, 3772, nLanguage);   // magic vestment
    TranslateTlkOverride(oPC, 2689, nLanguage);   // bigby's forceful hand
    TranslateTlkOverride(oPC, 6114, nLanguage);   // circle of death
    TranslateTlkOverride(oPC, 2371, nLanguage);   // greater sanctuary
    TranslateTlkOverride(oPC, 6518, nLanguage);   // true seeing
    TranslateTlkOverride(oPC, 6544, nLanguage);   // find traps
    TranslateTlkOverride(oPC, 2812, nLanguage);   // divine might
    TranslateTlkOverride(oPC, 2814, nLanguage);   // divine shield
    TranslateTlkOverride(oPC, 8781, nLanguage);   // divine wrath
    TranslateTlkOverride(oPC, 9018, nLanguage);   // champion of torm
    TranslateTlkOverride(oPC, 111717, nLanguage); // heroic shield
    TranslateTlkOverride(oPC, 111713, nLanguage); // purple dragon knight
    TranslateTlkOverride(oPC, 111773, nLanguage); // material item property
}
