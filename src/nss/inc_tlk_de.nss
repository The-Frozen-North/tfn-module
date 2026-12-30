// German text for the descriptions we changed. Read by inc_tlk.nss.
// Accented letters are written as cp1252 escapes, like \xe9. See docs/systems/spells-and-combat.md.

string TlkGerman(int nStrRef)
{
    switch (nStrRef)
    {
        case 40067: // stealth
            return "Im Schleichmodus ist Euer Charakter kaum zu entdecken. Kreaturen w\xfcrfeln mit Lauschen und Entdecken gegen Eure Fertigkeiten Leise bewegen und Verstecken. Misslingt Euch der Fertigkeitswurf, werdet Ihr von ihnen bemerkt.";
        case 6026: // flurry of blows
            return "Talentart: Klasse\n" +
                   "Voraussetzung: M\xf6nch der Stufe 1.\n" +
                   "Einzelheiten: M\xf6nche erhalten einen zus\xe4tzlichen Angriff pro Runde, wenn sie mit waffenlosen Angriffen, Kamas, Kampfst\xe4ben oder Shuriken k\xe4mpfen. Alle Angriffe in dieser Runde erleiden jedoch einen Malus von -2 auf den Angriffswurf.\n" +
                   "Einsatz: Kampf.";
        case 6099: // barkskin
            return "Zauberstufe(n): Druide 2\n" +
                   "Angeborene Stufe: 2\n" +
                   "Schule: Verwandlung\n" +
                   "Deskriptor(en): Keine\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Ber\xfchrung\n" +
                   "Wirkungsbereich / Ziel: Einzelziel\n" +
                   "Dauer: 1 Stunde / Stufe\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Harmlos\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Rindenhaut h\xe4rtet die Haut der Zielkreatur und verleiht ihr einen nat\xfcrlichen R\xfcstungsbonus auf die R\xfcstungsklasse, der von der Stufe des Zauberwirkers abh\xe4ngt:\n" +
                   "Stufe 1-6: +2\n" +
                   "Stufe 7-12: +3\n" +
                   "Stufe 13+: +4";
        case 3782: // darkfire
            return "Zauberstufe(n): Kleriker 3\n" +
                   "Angeborene Stufe: 3\n" +
                   "Schule: Hervorrufung\n" +
                   "Deskriptor(en): Feuer\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Ber\xfchrung\n" +
                   "Wirkungsbereich / Ziel: Kreatur, Nahkampfwaffe\n" +
                   "Dauer: 1 Stunde / Stufe\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Keiner\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Mit diesem Zauber setzt der Zauberwirker eine nichtmagische Waffe in Brand. Die Waffe verursacht 1W6 Punkte Feuerschaden. Der Zauberwirker kann entweder eine bestimmte Nahkampfwaffe in seinem Inventar als Ziel w\xe4hlen oder eine Kreatur, um die Waffe zu verzaubern, die sie f\xfchrt.";
        case 3764: // flame weapon
            return "Zauberstufe(n): Magier / Hexenmeister 2\n" +
                   "Angeborene Stufe: 2\n" +
                   "Schule: Hervorrufung\n" +
                   "Deskriptor(en): Waffenverzauberung\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Ber\xfchrung\n" +
                   "Wirkungsbereich / Ziel: Kreatur oder Nahkampfwaffe\n" +
                   "Dauer: 1 Minute / Stufe\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Keiner\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Setzt eine Nahkampfwaffe in Flammen, sodass sie 1W4 Punkte Feuerschaden verursacht. Ziel dieses Zaubers kann eine bestimmte Waffe oder eine Kreatur sein.";
        case 54: // divine favor
            return "Zauberstufe(n): Kleriker 1, Paladin 1\n" +
                   "Angeborene Stufe: 1\n" +
                   "Schule: Hervorrufung\n" +
                   "Deskriptor(en):\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Pers\xf6nlich\n" +
                   "Wirkungsbereich / Ziel: Zauberwirker\n" +
                   "Dauer: 1 Minute\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Keiner\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Der Zauberwirker erh\xe4lt f\xfcr je vier Zauberstufen einen Bonus von +1 auf Angriffsw\xfcrfe und Waffenschaden (mindestens +1, h\xf6chstens +5).";
        case 3770: // greater magic weapon
            return "Zauberstufe(n): Barde 3, Kleriker 4, Paladin 3, Magier / Hexenmeister 3\n" +
                   "Angeborene Stufe: 3\n" +
                   "Schule: Verwandlung\n" +
                   "Deskriptor(en): Waffenverzauberung\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Kurz\n" +
                   "Wirkungsbereich / Ziel: Kreatur oder Nahkampfwaffe\n" +
                   "Dauer: 1 Stunde / Stufe\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Keiner\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Ihr verleiht der ber\xfchrten Waffe einen Verbesserungsbonus von +2. Ihr k\xf6nnt entweder die Waffe, auf die Ihr den Zauber wirken wollt, direkt als Ziel w\xe4hlen oder eine Kreatur, deren Waffe in der Haupthand dann betroffen ist.";
        case 3772: // magic vestment
            return "Zauberstufe(n): Kleriker 3\n" +
                   "Angeborene Stufe: 3\n" +
                   "Schule: Verwandlung\n" +
                   "Deskriptor(en): R\xfcstungsverzauberung\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Ber\xfchrung\n" +
                   "Wirkungsbereich / Ziel: Kreatur, R\xfcstung oder Schild\n" +
                   "Dauer: 1 Stunde / Stufe\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Keiner\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Ihr verleiht der ber\xfchrten R\xfcstung oder dem ber\xfchrten Schild einen RK-Bonus von +1 pro 4 Zauberstufen (h\xf6chstens +5).";
        case 2689: // bigby's forceful hand
            return "Zauberstufe(n): Magier / Hexenmeister 6\n" +
                   "Angeborene Stufe: 6\n" +
                   "Schule: Hervorrufung\n" +
                   "Deskriptor(en):\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Lang\n" +
                   "Wirkungsbereich / Ziel: Einzelziel\n" +
                   "Dauer: 1 Runde / Stufe\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Keiner\n" +
                   "Zauberresistenz: Ja\n" +
                   "\n" +
                   "Eine riesige Hand erscheint und versucht, ein Ziel umzurennen. Die Hand erh\xe4lt einen Bonus von +9 auf den St\xe4rkewurf. Ein umgeranntes Ziel wird zu Boden geworfen und ist f\xfcr die Dauer des Zaubers benommen.";
        case 6114: // circle of death
            return "Zauberstufe(n): Magier / Hexenmeister 6\n" +
                   "Angeborene Stufe: 6\n" +
                   "Schule: Nekromantie\n" +
                   "Deskriptor(en): Tod\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Mittel\n" +
                   "Wirkungsbereich / Ziel: Kolossal\n" +
                   "Dauer: Sofort\n" +
                   "Zus\xe4tzliche Gegenzauber: Todesschutz\n" +
                   "Rettungswurf: Z\xe4higkeit hebt auf\n" +
                   "Zauberresistenz: Ja\n" +
                   "\n" +
                   "Eine Welle negativer Energie geht vom Zielort aus. Eine Anzahl feindlicher Kreaturen in H\xf6he von 1W4 pro Zauberstufe muss einen Z\xe4higkeitswurf bestehen oder sterben, beginnend mit den Kreaturen mit den wenigsten Trefferw\xfcrfeln.";
        case 2371: // greater sanctuary
            return "Zauberstufe(n): Kleriker 6, Magier / Hexenmeister 8\n" +
                   "Angeborene Stufe: 7\n" +
                   "Schule: Verwandlung\n" +
                   "Deskriptor(en):\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Pers\xf6nlich\n" +
                   "Wirkungsbereich / Ziel: Zauberwirker\n" +
                   "Dauer: 1 Runde / Stufe\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Keiner\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Der Zauberwirker wird \xe4therisch. Keine andere Kreatur kann ihn entdecken. Ein Angriff oder eine feindselige Handlung beendet den \xe4therischen Zustand.\n" +
                   "\n" +
                   "Die Wirkung dieses Zaubers nimmt bei wiederholter Anwendung ab, bis auf 25% der Dauer. Dies wird zur\xfcckgesetzt, wenn die betroffene Kreatur rastet.";
        case 6518: // true seeing
            return "Zauberstufe(n): Kleriker 5, Druide 7, Magier / Hexenmeister 6\n" +
                   "Angeborene Stufe: 5\n" +
                   "Schule: Erkenntnismagie\n" +
                   "Deskriptor(en):\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Ber\xfchrung\n" +
                   "Wirkungsbereich / Ziel: Einzelziel\n" +
                   "Dauer: 1 Minute / Stufe\n" +
                   "Zus\xe4tzliche Gegenzauber: M\xe4chtige Schattenbeschw\xf6rung\n" +
                   "Rettungswurf: Harmlos\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Die Zielkreatur kann durch Dunkelheit und Unsichtbarkeit hindurchsehen und erh\xe4lt einen Bonus von +20 auf alle W\xfcrfe f\xfcr Entdecken und Suchen.";
        case 6544: // find traps
            return "Zauberstufe(n): Barde 3, Kleriker 2, Magier / Hexenmeister 3\n" +
                   "Angeborene Stufe: 2\n" +
                   "Schule: Erkenntnismagie\n" +
                   "Deskriptor(en):\n" +
                   "Komponente(n): Verbal, Gestik\n" +
                   "Reichweite: Pers\xf6nlich\n" +
                   "Wirkungsbereich / Ziel: Kolossal\n" +
                   "Dauer: Sofort\n" +
                   "Zus\xe4tzliche Gegenzauber:\n" +
                   "Rettungswurf: Harmlos\n" +
                   "Zauberresistenz: Nein\n" +
                   "\n" +
                   "Der Zauberwirker erf\xe4hrt von allen Fallen im Wirkungsbereich, und der Zauber versucht, sie zu entsch\xe4rfen.";
        case 111773: // material item property
            return "Besonderes:";
    }
    return "";
}
