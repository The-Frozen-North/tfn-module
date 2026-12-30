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
                   "Dauer: 2 Minuten / Stufe\n" +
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
                   "Dauer: 2 Minuten / Stufe\n" +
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
                   "Der Zauberwirker wird \xe4therisch. Keine andere Kreatur kann ihn entdecken. Ein Angriff oder eine feindselige Handlung beendet den \xe4therischen Zustand.";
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
        case 2812: // divine might
            return "Talentart: Allgemein\n" +
                   "Voraussetzung: Untote vertreiben, CHA 13+, ST\xc4 13+, Heftiger Angriff.\n" +
                   "Einzelheiten: Der Charakter kann einen seiner Versuche, Untote zu vertreiben, einsetzen, um 1 Minute plus eine Anzahl von Runden in H\xf6he seines Charismabonus lang seinen Charismabonus auf jeden Waffenschaden zu addieren.\n" +
                   "Einsatz: Ausgew\xe4hlt.";
        case 2814: // divine shield
            return "Talentart: Allgemein\n" +
                   "Voraussetzung: Untote vertreiben, CHA 13+, ST\xc4 13+, Heftiger Angriff.\n" +
                   "Einzelheiten: Der Charakter kann einen seiner Versuche, Untote zu vertreiben, einsetzen, um 1 Minute plus eine Anzahl von Runden in H\xf6he seines Charismabonus lang seinen Charismabonus auf seine R\xfcstungsklasse zu addieren.\n" +
                   "Einsatz: Ausgew\xe4hlt.";
        case 8781: // divine wrath
            return "Talentart: Klasse\n" +
                   "Voraussetzung: Streiter von Torm der Stufe 5.\n" +
                   "Einzelheiten: Der Streiter kann einmal pro Tag einen Teil der Macht seiner Gottheit lenken. Er erh\xe4lt einen Bonus von +3 auf Angriffsw\xfcrfe, Schaden und Rettungsw\xfcrfe, der f\xfcr je 2 Punkte seines Charismabonus 5 Runden anh\xe4lt. Au\xdferdem erh\xe4lt er Schadensreduzierung 5/+1. Die Boni auf Angriffs- und Rettungsw\xfcrfe steigen auf Stufe 10 um +2.\n" +
                   "Einsatz: Ausgew\xe4hlt";
        case 9018: // champion of torm
            return "(PRESTIGEKLASSE)\n" +
                   "Streiter von Torm sind m\xe4chtige Krieger, die sich ganz Torms Sache verschrieben haben. Sie verteidigen heiligen Boden, vernichten Feinde der Kirche und erschlagen sagenhafte Bestien. Torm ist der Schutzgott der Paladine und ein unerbittlicher Feind von Verderbtheit und B\xf6sem.\n" +
                   "\n" +
                   "- Trefferw\xfcrfel: W10.\n" +
                   "- Umgang: Alle einfachen Waffen und Kriegswaffen, leichte und mittlere R\xfcstung sowie Schilde.\n" +
                   "- Fertigkeitspunkte: 2 + INT-Modifikator.\n" +
                   "\n" +
                   "VORAUSSETZUNGEN:\n" +
                   "\n" +
                   "Grundangriffsbonus: +7\n" +
                   "Talente: Waffenfokus mit einer Nahkampfwaffe.\n" +
                   "Gesinnung: Jede nicht b\xf6se\n" +
                   "\n" +
                   "F\xc4HIGKEITEN:\n" +
                   "\n" +
                   "Stufe\n" +
                   "1: Handauflegen - Kann Schaden in H\xf6he der Klassenstufe mal Charismamodifikator heilen, f\xfcgt Untoten Schaden zu\n" +
                   "2: Heilige Verteidigung - +1 auf alle Rettungsw\xfcrfe.\n" +
                   "3: B\xf6ses niederstrecken - Einmal pro Tag Charismabonus auf den Angriffswurf und +1 Schadenspunkt pro Stufe als Streiter und Paladin.\n" +
                   "4: Heilige Verteidigung - +2 auf alle Rettungsw\xfcrfe.\n" +
                   "5: G\xf6ttlicher Zorn - Einmal pro Tag +3 auf Angriff, Schaden und Rettungsw\xfcrfe sowie Schadensreduzierung +1/5, 5 Runden lang f\xfcr je 2 Punkte des Charismabonus.\n" +
                   "6: Heilige Verteidigung - +3 auf alle Rettungsw\xfcrfe.\n" +
                   "8: Heilige Verteidigung - +4 auf alle Rettungsw\xfcrfe.\n" +
                   "10: Heilige Verteidigung - +5 auf alle Rettungsw\xfcrfe.\n" +
                   "\n" +
                   "Streiter von Torm erhalten jede zweite Stufe ein Bonustalent.";
        case 111717: // heroic shield
            return "Talentart: Klasse\n" +
                   "Voraussetzung: Purpurdrachenritter der Stufe 1.\n" +
                   "Einzelheiten: Ihr k\xf6nnt einem Verb\xfcndeten beistehen und ihm einen Bonus von +4 auf seine R\xfcstungsklasse verleihen, bis Ihr jemand anderen sch\xfctzt.\n" +
                   "Einsatz: Ausgew\xe4hlt.";
        case 111713: // purple dragon knight
            return "(PRESTIGEKLASSE)\n" +
                   "Die ber\xfchmten Purpurdrachen von Cormyr gelten in ganz Faer\xfbn als Vorbild disziplinierter, f\xe4higer und treuer Soldaten. Ihren Ruf verdanken sie zum Teil den Heldentaten ihrer Anf\xfchrer, der Purpurdrachenritter. Purpurdrachenritter entwickeln ein au\xdfergew\xf6hnliches Geschick darin, Soldaten zu f\xfchren und ihr Vorgehen abzustimmen. Die meisten sind K\xe4mpfer, Waldl\xe4ufer oder Paladine, doch auch einige Barden, Kleriker und Schurken sind Purpurdrachenritter geworden. Hexenmeister und Magier schlie\xdfen sich eher den Kriegsmagiern an, Cormyrs Elitebrigade k\xe4mpfender Zauberwirker, w\xe4hrend Barbaren zu undiszipliniert und Druiden und M\xf6nche in Cormyr zu \"unzivilisiert\" f\xfcr diese Laufbahn sind.\n" +
                   "\n" +
                   "- Trefferw\xfcrfel: W10.\n" +
                   "- Umgang: Ein Purpurdrachenritter erh\xe4lt keinen zus\xe4tzlichen Umgang.\n" +
                   "- Fertigkeitspunkte: 2 + INT-Modifikator.\n" +
                   "\n" +
                   "VORAUSSETZUNGEN:\n" +
                   "\n" +
                   "Gesinnung: Nicht b\xf6se und nicht chaotisch.\n" +
                   "Grundangriffsbonus: +4.\n" +
                   "Talente: Berittener Kampf (erfordert Reiten 1).\n" +
                   "Fertigkeiten: Entdecken 2 R\xe4nge, Einsch\xfcchtern 1 Rang, Lauschen 2 R\xe4nge, \xdcberreden 1 Rang, Reiten 2 R\xe4nge.\n" +
                   "\n" +
                   "F\xc4HIGKEITEN:\n" +
                   "\n" +
                   "Stufe\n" +
                   "1: Sammelruf - +1 Angriffsbonus f\xfcr alle Verb\xfcndeten im Umkreis von 60 Fu\xdf, dreimal am Tag einsetzbar.\n" +
                   "    Heldenhafter Schild - Kann einen Verb\xfcndeten in der N\xe4he verteidigen und ihm einen Bonus von +4 auf die R\xfcstungsklasse verleihen, bis ein anderer gesch\xfctzt wird.\n" +
                   "2: Mut einfl\xf6\xdfen - +2 auf Rettungsw\xfcrfe gegen Geistesbeeinflussung und +1 auf Angriff und Schaden, einmal am Tag einsetzbar.\n" +
                   "3: Furcht - Wie der Zauber Furcht, einmal am Tag einsetzbar.\n" +
                   "4: Mut einfl\xf6\xdfen - Kann nun zweimal am Tag eingesetzt werden.\n" +
                   "   Eid des Zorns - +2 Bonus auf Angriff, Schaden, Rettungsw\xfcrfe und Fertigkeiten gegen einen einzelnen Feind.\n" +
                   "5: Letztes Gefecht - +2W10 TP f\xfcr eine Anzahl Verb\xfcndeter in H\xf6he der Stufe als Purpurdrachenritter + Charismabonus, einmal am Tag.";
        case 111773: // material item property
            return "Besonderes:";
    }
    return "";
}
