// Polish text for the descriptions we changed. Read by inc_tlk.nss.
// Accented letters are written as cp1250 escapes, like \xb3. See docs/systems/spells-and-combat.md.

string TlkPolish(int nStrRef)
{
    switch (nStrRef)
    {
        case 40067: // stealth
            return "W trybie skradania si\xea twoja posta\xe6 jest prawie niewykrywalna. Istoty wykonuj\xb9 testy Nas\xb3uchiwania i Spostrzegawczo\x9cci przeciwko twoim umiej\xeatno\x9cciom Ciche poruszanie si\xea i Ukrywanie si\xea. Je\x9cli test umiej\xeatno\x9cci si\xea nie powiedzie, zostaniesz przez nie zauwa\xbfony.";
        case 6026: // flurry of blows
            return "Rodzaj atutu: Klasowy\n" +
                   "Wymagania: Mnich na 1 poziomie.\n" +
                   "Opis: Mnisi otrzymuj\xb9 dodatkowy atak w ka\xbfdej rundzie, gdy walcz\xb9 bez broni albo za pomoc\xb9 kam, dr\xb9g\xf3w lub shuriken\xf3w. Wszystkie ataki w tej rundzie s\xb9 jednak wykonywane z kar\xb9 -2.\n" +
                   "U\xbfycie: Walka.";
        case 6099: // barkskin
            return "Poziom(y) rzucaj\xb9cego: Druid 2\n" +
                   "Poziom wrodzony: 2\n" +
                   "Szko\xb3a: Przemiany\n" +
                   "Okre\x9clenie(a): Brak\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Dotyk\n" +
                   "Obszar dzia\xb3ania / Cel: Pojedynczy\n" +
                   "Czas trwania: 1 godzina / poziom\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Nieszkodliwy\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Korowa sk\xf3ra utwardza sk\xf3r\xea wybranej istoty, daj\xb9c jej premi\xea z naturalnego pancerza do Klasy Pancerza zale\xbfn\xb9 od poziomu rzucaj\xb9cego:\n" +
                   "Poziomy 1-6: +2\n" +
                   "Poziomy 7-12: +3\n" +
                   "Poziomy 13+: +4";
        case 3782: // darkfire
            return "Poziom(y) rzucaj\xb9cego: Kap\xb3an 3\n" +
                   "Poziom wrodzony: 3\n" +
                   "Szko\xb3a: Wywo\xb3ywanie\n" +
                   "Okre\x9clenie(a): Ogie\xf1\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Dotyk\n" +
                   "Obszar dzia\xb3ania / Cel: Istota, bro\xf1 do walki wr\xeacz\n" +
                   "Czas trwania: 2 minuty / poziom\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Brak\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Czar ten pozwala rzucaj\xb9cemu podpali\xe6 niemagiczn\xb9 bro\xf1. Bro\xf1 zadaje 1k6 punkt\xf3w obra\xbfe\xf1 od ognia. Celem mo\xbfe by\xe6 wybrana bro\xf1 do walki wr\xeacz w ekwipunku rzucaj\xb9cego albo istota, kt\xf3rej dzier\xbfona bro\xf1 zostanie zakl\xeata.";
        case 3764: // flame weapon
            return "Poziom(y) rzucaj\xb9cego: Czarodziej / Czarownik 2\n" +
                   "Poziom wrodzony: 2\n" +
                   "Szko\xb3a: Wywo\xb3ywanie\n" +
                   "Okre\x9clenie(a): Zakl\xeacie broni\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Dotyk\n" +
                   "Obszar dzia\xb3ania / Cel: Istota lub bro\xf1 do walki wr\xeacz\n" +
                   "Czas trwania: 2 minuty / poziom\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Brak\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Okrywa p\xb3omieniami bro\xf1 do walki wr\xeacz, kt\xf3ra zadaje 1k4 punkt\xf3w obra\xbfe\xf1 od ognia. Celem tego czaru mo\xbfe by\xe6 wybrana bro\xf1 lub istota.";
        case 54: // divine favor
            return "Poziom(y) rzucaj\xb9cego: Kap\xb3an 1, Paladyn 1\n" +
                   "Poziom wrodzony: 1\n" +
                   "Szko\xb3a: Wywo\xb3ywanie\n" +
                   "Okre\x9clenie(a):\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Osobisty\n" +
                   "Obszar dzia\xb3ania / Cel: Rzucaj\xb9cy\n" +
                   "Czas trwania: 1 minuta\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Brak\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Rzucaj\xb9cy otrzymuje premi\xea +1 do test\xf3w ataku i obra\xbfe\xf1 od broni za ka\xbfde cztery poziomy rzucaj\xb9cego (co najmniej +1, maksymalnie +5).";
        case 3770: // greater magic weapon
            return "Poziom(y) rzucaj\xb9cego: Bard 3, Kap\xb3an 4, Paladyn 3, Czarodziej / Czarownik 3\n" +
                   "Poziom wrodzony: 3\n" +
                   "Szko\xb3a: Przemiany\n" +
                   "Okre\x9clenie(a): Zakl\xeacie broni\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Bliski\n" +
                   "Obszar dzia\xb3ania / Cel: Istota lub bro\xf1 do walki wr\xeacz\n" +
                   "Czas trwania: 1 godzina / poziom\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Brak\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Obdarzasz dotkni\xeat\xb9 bro\xf1 premi\xb9 do umocnienia +2. Mo\xbfesz wybra\xe6 jako cel sam\xb9 bro\xf1, na kt\xf3r\xb9 chcesz rzuci\xe6 ten czar, albo istot\xea. Wtedy czar dzia\xb3a na bro\xf1 trzyman\xb9 przez ni\xb9 w g\xb3\xf3wnej r\xeace.";
        case 3772: // magic vestment
            return "Poziom(y) rzucaj\xb9cego: Kap\xb3an 3\n" +
                   "Poziom wrodzony: 3\n" +
                   "Szko\xb3a: Przemiany\n" +
                   "Okre\x9clenie(a): Zakl\xeacie pancerza\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Dotyk\n" +
                   "Obszar dzia\xb3ania / Cel: Istota, pancerz lub tarcza\n" +
                   "Czas trwania: 1 godzina / poziom\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Brak\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Obdarzasz dotkni\xeaty pancerz lub tarcz\xea premi\xb9 +1 do KP za ka\xbfde 4 poziomy rzucaj\xb9cego (maksymalnie +5).";
        case 2689: // bigby's forceful hand
            return "Poziom(y) rzucaj\xb9cego: Czarodziej / Czarownik 6\n" +
                   "Poziom wrodzony: 6\n" +
                   "Szko\xb3a: Wywo\xb3ywanie\n" +
                   "Okre\x9clenie(a):\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Daleki\n" +
                   "Obszar dzia\xb3ania / Cel: Pojedynczy\n" +
                   "Czas trwania: 1 runda / poziom\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Brak\n" +
                   "Odporno\x9c\xe6 na czary: Tak\n" +
                   "\n" +
                   "Pojawia si\xea olbrzymia d\xb3o\xf1, kt\xf3ra pr\xf3buje odepchn\xb9\xe6 jeden cel. D\xb3o\xf1 otrzymuje premi\xea +9 do testu Si\xb3y. Odepchni\xeaty cel zostaje przewr\xf3cony i jest oszo\xb3omiony przez czas dzia\xb3ania czaru.";
        case 6114: // circle of death
            return "Poziom(y) rzucaj\xb9cego: Czarodziej / Czarownik 6\n" +
                   "Poziom wrodzony: 6\n" +
                   "Szko\xb3a: Nekromancja\n" +
                   "Okre\x9clenie(a): \x8cmier\xe6\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: \x8credni\n" +
                   "Obszar dzia\xb3ania / Cel: Kolosalny\n" +
                   "Czas trwania: Natychmiastowy\n" +
                   "Dodatkowe przeciwczary: Ochrona przed \x9cmierci\xb9\n" +
                   "Rzut obronny: Wytrwa\xb3o\x9c\xe6 neguje\n" +
                   "Odporno\x9c\xe6 na czary: Tak\n" +
                   "\n" +
                   "Z wybranego miejsca rozchodzi si\xea fala negatywnej energii. Wrogie istoty w liczbie r\xf3wnej 1k4 na poziom rzucaj\xb9cego musz\xb9 wykona\xe6 udany rzut obronny na Wytrwa\xb3o\x9c\xe6 albo zgin\xb9, pocz\xb9wszy od istot o najmniejszej liczbie Kostek Wytrzyma\xb3o\x9cci.";
        case 2371: // greater sanctuary
            return "Poziom(y) rzucaj\xb9cego: Kap\xb3an 6, Czarodziej / Czarownik 8\n" +
                   "Poziom wrodzony: 7\n" +
                   "Szko\xb3a: Przemiany\n" +
                   "Okre\x9clenie(a):\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Osobisty\n" +
                   "Obszar dzia\xb3ania / Cel: Rzucaj\xb9cy\n" +
                   "Czas trwania: 1 runda / poziom\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Brak\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Rzucaj\xb9cy staje si\xea eteryczny. \xafadna inna istota nie mo\xbfe go wykry\xe6. Atak lub wrogie dzia\xb3anie ko\xf1czy stan eteryczno\x9cci.";
        case 6518: // true seeing
            return "Poziom(y) rzucaj\xb9cego: Kap\xb3an 5, Druid 7, Czarodziej / Czarownik 6\n" +
                   "Poziom wrodzony: 5\n" +
                   "Szko\xb3a: Poznanie\n" +
                   "Okre\x9clenie(a):\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Dotyk\n" +
                   "Obszar dzia\xb3ania / Cel: Pojedynczy\n" +
                   "Czas trwania: 1 minuta / poziom\n" +
                   "Dodatkowe przeciwczary: Wi\xeaksze przywo\xb3anie cienia\n" +
                   "Rzut obronny: Nieszkodliwy\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Wybrana istota widzi przez efekty Ciemno\x9cci i Niewidzialno\x9cci oraz otrzymuje premi\xea +20 do wszystkich test\xf3w Spostrzegawczo\x9cci i Przeszukiwania.";
        case 6544: // find traps
            return "Poziom(y) rzucaj\xb9cego: Bard 3, Kap\xb3an 2, Czarodziej / Czarownik 3\n" +
                   "Poziom wrodzony: 2\n" +
                   "Szko\xb3a: Poznanie\n" +
                   "Okre\x9clenie(a):\n" +
                   "Komponent(y): Werbalny, Somatyczny\n" +
                   "Zasi\xeag: Osobisty\n" +
                   "Obszar dzia\xb3ania / Cel: Kolosalny\n" +
                   "Czas trwania: Natychmiastowy\n" +
                   "Dodatkowe przeciwczary:\n" +
                   "Rzut obronny: Nieszkodliwy\n" +
                   "Odporno\x9c\xe6 na czary: Nie\n" +
                   "\n" +
                   "Rzucaj\xb9cy dowiaduje si\xea o wszystkich pu\xb3apkach w obszarze dzia\xb3ania, a czar pr\xf3buje je rozbroi\xe6.";
        case 2812: // divine might
            return "Rodzaj atutu: Og\xf3lny\n" +
                   "Wymagania: Odp\xeadzanie nieumar\xb3ych, CHA 13+, S 13+, Pot\xea\xbfny atak.\n" +
                   "Opis: Posta\xe6 mo\xbfe po\x9cwi\xeaci\xe6 jedn\xb9 ze swoich pr\xf3b odp\xeadzania nieumar\xb3ych, aby przez 1 minut\xea oraz dodatkowo przez liczb\xea rund r\xf3wn\xb9 premii z Charyzmy dodawa\xe6 t\xea premi\xea do wszystkich obra\xbfe\xf1 od broni.\n" +
                   "U\xbfycie: Wybierany.";
        case 2814: // divine shield
            return "Rodzaj atutu: Og\xf3lny\n" +
                   "Wymagania: Odp\xeadzanie nieumar\xb3ych, CHA 13+, S 13+, Pot\xea\xbfny atak.\n" +
                   "Opis: Posta\xe6 mo\xbfe po\x9cwi\xeaci\xe6 jedn\xb9 ze swoich pr\xf3b odp\xeadzania nieumar\xb3ych, aby przez 1 minut\xea oraz dodatkowo przez liczb\xea rund r\xf3wn\xb9 premii z Charyzmy dodawa\xe6 t\xea premi\xea do swojej Klasy Pancerza.\n" +
                   "U\xbfycie: Wybierany.";
        case 8781: // divine wrath
            return "Rodzaj atutu: Klasowy\n" +
                   "Wymagania: Czempion Torma na 5 poziomie.\n" +
                   "Opis: Raz dziennie czempion mo\xbfe skupi\xe6 cz\xea\x9c\xe6 mocy swojego b\xf3stwa, otrzymuj\xb9c premi\xea +3 do test\xf3w ataku, obra\xbfe\xf1 i rzut\xf3w obronnych na 5 rund za ka\xbfde 2 punkty premii z Charyzmy. Zyskuje te\xbf redukcj\xea obra\xbfe\xf1 5/+1. Premie do test\xf3w ataku i rzut\xf3w obronnych wzrastaj\xb9 o +2 na 10 poziomie.\n" +
                   "U\xbfycie: Wybierany";
        case 9018: // champion of torm
            return "(KLASA PRESTI\xafOWA)\n" +
                   "Czempioni Torma to pot\xea\xbfni wojownicy oddani sprawie Torma. Broni\xb9 \x9cwi\xeatej ziemi, niszcz\xb9 wrog\xf3w ko\x9ccio\xb3a i zabijaj\xb9 mityczne bestie. Torm jest patronem paladyn\xf3w i nieugi\xeatym wrogiem zepsucia oraz z\xb3a.\n" +
                   "\n" +
                   "- Kostka Wytrzyma\xb3o\x9cci: k10.\n" +
                   "- Bieg\xb3o\x9cci: wszystkie bronie proste i \xbfo\xb3nierskie, lekkie i \x9crednie pancerze oraz tarcze.\n" +
                   "- Punkty umiej\xeatno\x9cci: 2 + modyfikator z INT.\n" +
                   "\n" +
                   "WYMAGANIA:\n" +
                   "\n" +
                   "Bazowa premia do ataku: +7\n" +
                   "Atuty: Skupienie na broni do walki wr\xeacz.\n" +
                   "Charakter: dowolny poza z\xb3ym\n" +
                   "\n" +
                   "ZDOLNO\x8cCI:\n" +
                   "\n" +
                   "Poziom\n" +
                   "1: Nak\xb3adanie r\xb9k - Mo\xbfe leczy\xe6 obra\xbfenia r\xf3wne poziomowi klasy pomno\xbfonemu przez modyfikator z Charyzmy, zadaje obra\xbfenia nieumar\xb3ym\n" +
                   "2: \x8cwi\xeata obrona - +1 do wszystkich rzut\xf3w obronnych.\n" +
                   "3: Ugodzenie z\xb3a - Raz dziennie mo\xbfe doda\xe6 premi\xea z Charyzmy do testu ataku i zada\xe6 +1 punkt obra\xbfe\xf1 za ka\xbfdy poziom Czempiona i Paladyna.\n" +
                   "4: \x8cwi\xeata obrona - +2 do wszystkich rzut\xf3w obronnych.\n" +
                   "5: Boski gniew - Raz dziennie +3 do ataku, obra\xbfe\xf1 i rzut\xf3w obronnych oraz redukcja obra\xbfe\xf1 +1/5, przez 5 rund za ka\xbfde 2 punkty premii z Charyzmy.\n" +
                   "6: \x8cwi\xeata obrona - +3 do wszystkich rzut\xf3w obronnych.\n" +
                   "8: \x8cwi\xeata obrona - +4 do wszystkich rzut\xf3w obronnych.\n" +
                   "10: \x8cwi\xeata obrona - +5 do wszystkich rzut\xf3w obronnych.\n" +
                   "\n" +
                   "Czempioni Torma otrzymuj\xb9 dodatkowy atut co drugi poziom.";
        case 111717: // heroic shield
            return "Rodzaj atutu: Klasowy\n" +
                   "Wymagania: Rycerz Purpurowego Smoka na 1 poziomie.\n" +
                   "Opis: Mo\xbfesz wspom\xf3c sojusznika, daj\xb9c mu premi\xea +4 do Klasy Pancerza, dop\xf3ki nie os\xb3onisz kogo\x9c innego.\n" +
                   "U\xbfycie: Wybierany.";
        case 111713: // purple dragon knight
            return "(KLASA PRESTI\xafOWA)\n" +
                   "S\xb3ynne Purpurowe Smoki z Cormyru uchodz\xb9 w ca\xb3ym Faerunie za wz\xf3r zdyscyplinowanych, wyszkolonych i lojalnych \xbfo\xb3nierzy. Swoj\xb9 reputacj\xea zawdzi\xeaczaj\xb9 po cz\xea\x9cci bohaterskim czynom swych przyw\xf3dc\xf3w, Rycerzy Purpurowego Smoka. Rycerze ci rozwijaj\xb9 niezwyk\xb3e umiej\xeatno\x9cci koordynowania i prowadzenia \xbfo\xb3nierzy. Wi\xeakszo\x9c\xe6 z nich to wojownicy, \xb3owcy lub paladyni, ale Rycerzami Purpurowego Smoka zosta\xb3o te\xbf kilku bard\xf3w, kap\xb3an\xf3w i \xb3otrzyk\xf3w. Czarownicy i czarodzieje wst\xeapuj\xb9 raczej w szeregi Wojennych Czarodziej\xf3w, elitarnej brygady walcz\xb9cych czaruj\xb9cych Cormyru, natomiast barbarzy\xf1cy s\xb9 zbyt niezdyscyplinowani, a druidzi i mnisi w Cormyrze zbyt \"niecywilizowani\", by obra\xe6 t\xea drog\xea.\n" +
                   "\n" +
                   "- Kostka Wytrzyma\xb3o\x9cci: k10.\n" +
                   "- Bieg\xb3o\x9cci: Rycerz Purpurowego Smoka nie zyskuje dodatkowych bieg\xb3o\x9cci.\n" +
                   "- Punkty umiej\xeatno\x9cci: 2 + modyfikator z INT.\n" +
                   "\n" +
                   "WYMAGANIA:\n" +
                   "\n" +
                   "Charakter: nie z\xb3y i nie chaotyczny.\n" +
                   "Bazowa premia do ataku: +4.\n" +
                   "Atuty: Walka konna (wymaga Je\x9fdziectwa 1).\n" +
                   "Umiej\xeatno\x9cci: Spostrzegawczo\x9c\xe6 2 rangi, Zastraszanie 1 ranga, Nas\xb3uchiwanie 2 rangi, Perswazja 1 ranga, Je\x9fdziectwo 2 rangi.\n" +
                   "\n" +
                   "ZDOLNO\x8cCI:\n" +
                   "\n" +
                   "Poziom\n" +
                   "1: Okrzyk bojowy - Premia +1 do ataku dla wszystkich sojusznik\xf3w w promieniu 60 st\xf3p, do u\xbfycia trzy razy dziennie.\n" +
                   "    Bohaterska tarcza - Mo\xbfe broni\xe6 pobliskiego sojusznika, daj\xb9c mu premi\xea +4 do Klasy Pancerza, dop\xf3ki nie zostanie os\xb3oni\xeaty kto\x9c inny.\n" +
                   "2: Inspirowanie odwagi - +2 do rzut\xf3w obronnych przeciwko wp\xb3ywowi na umys\xb3 oraz +1 do ataku i obra\xbfe\xf1, do u\xbfycia raz dziennie.\n" +
                   "3: Strach - Jak czar Strach, do u\xbfycia raz dziennie.\n" +
                   "4: Inspirowanie odwagi - Mo\xbfna teraz u\xbfy\xe6 dwa razy dziennie.\n" +
                   "   Przysi\xeaga gniewu - Premia +2 do ataku, obra\xbfe\xf1, rzut\xf3w obronnych i umiej\xeatno\x9cci przeciwko jednemu wrogowi.\n" +
                   "5: Ostatni bastion - +2k10 PW dla liczby sojusznik\xf3w r\xf3wnej poziomowi Rycerza Purpurowego Smoka + premia z Charyzmy, raz dziennie.";
        case 111773: // material item property
            return "Specjalne:";
    }
    return "";
}
