// Italian text for the descriptions we changed. Read by inc_tlk.nss.
// Accented letters are written as cp1252 escapes, like \xe9. See docs/systems/spells-and-combat.md.

string TlkItalian(int nStrRef)
{
    switch (nStrRef)
    {
        case 40067: // stealth
            return "In modalit\xe0 furtiva il tuo personaggio \xe8 quasi impossibile da individuare. Le creature effettuano prove di Ascoltare e Osservare contro le tue abilit\xe0 Muoversi Silenziosamente e Nascondersi. Se fallisci la prova di abilit\xe0, verrai notato.";
        case 6026: // flurry of blows
            return "Tipo di talento: Classe\n" +
                   "Prerequisito: Monaco di livello 1.\n" +
                   "Specifiche: i monaci ottengono un attacco extra per round quando combattono con attacchi senz'armi, kama, bastoni ferrati o shuriken. Tuttavia, tutti gli attacchi di quel round subiscono una penalit\xe0 di -2 all'attacco.\n" +
                   "Uso: Combattimento.";
        case 6099: // barkskin
            return "Livello/i incantatore: Druido 2\n" +
                   "Livello innato: 2\n" +
                   "Scuola: Trasmutazione\n" +
                   "Descrittore/i: Nessuno\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Contatto\n" +
                   "Area di effetto / Bersaglio: Singolo\n" +
                   "Durata: 1 ora / livello\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Innocuo\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "Pelle coriacea indurisce la pelle della creatura bersaglio, conferendole un bonus di armatura naturale alla classe armatura in base al livello dell'incantatore:\n" +
                   "Livelli 1-6: +2\n" +
                   "Livelli 7-12: +3\n" +
                   "Livelli 13+: +4";
        case 3782: // darkfire
            return "Livello/i incantatore: Chierico 3\n" +
                   "Livello innato: 3\n" +
                   "Scuola: Invocazione\n" +
                   "Descrittore/i: Fuoco\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Contatto\n" +
                   "Area di effetto / Bersaglio: Creatura, arma da mischia\n" +
                   "Durata: 2 minuti / livello\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Nessuno\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "Questo incantesimo permette all'incantatore di avvolgere nelle fiamme un'arma non magica. L'arma infligge 1d6 danni da fuoco. L'incantatore pu\xf2 scegliere come bersaglio un'arma da mischia nel proprio inventario oppure una creatura, per incantare l'arma che questa impugna.";
        case 3764: // flame weapon
            return "Livello/i incantatore: Mago / Stregone 2\n" +
                   "Livello innato: 2\n" +
                   "Scuola: Invocazione\n" +
                   "Descrittore/i: Incantamento dell'arma\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Contatto\n" +
                   "Area di effetto / Bersaglio: Creatura o arma da mischia\n" +
                   "Durata: 2 minuti / livello\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Nessuno\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "Avvolge nelle fiamme un'arma da mischia, che infligge 1d4 danni da fuoco. Il bersaglio di questo incantesimo pu\xf2 essere un'arma specifica o una creatura.";
        case 54: // divine favor
            return "Livello/i incantatore: Chierico 1, Paladino 1\n" +
                   "Livello innato: 1\n" +
                   "Scuola: Invocazione\n" +
                   "Descrittore/i:\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Personale\n" +
                   "Area di effetto / Bersaglio: Incantatore\n" +
                   "Durata: 1 minuto\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Nessuno\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "L'incantatore ottiene un bonus di +1 ai tiri per colpire e ai danni delle armi ogni quattro livelli dell'incantatore (minimo +1, fino a un massimo di +5).";
        case 3770: // greater magic weapon
            return "Livello/i incantatore: Bardo 3, Chierico 4, Paladino 3, Mago / Stregone 3\n" +
                   "Livello innato: 3\n" +
                   "Scuola: Trasmutazione\n" +
                   "Descrittore/i: Incantamento dell'arma\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Corto\n" +
                   "Area di effetto / Bersaglio: Creatura o arma da mischia\n" +
                   "Durata: 1 ora / livello\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Nessuno\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "Conferisci all'arma toccata un bonus di potenziamento di +2. Puoi scegliere come bersaglio direttamente l'arma su cui vuoi lanciare questo incantesimo, oppure una creatura, influenzando l'arma che impugna nella mano principale.";
        case 3772: // magic vestment
            return "Livello/i incantatore: Chierico 3\n" +
                   "Livello innato: 3\n" +
                   "Scuola: Trasmutazione\n" +
                   "Descrittore/i: Incantamento dell'armatura\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Contatto\n" +
                   "Area di effetto / Bersaglio: Creatura, armatura o scudo\n" +
                   "Durata: 1 ora / livello\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Nessuno\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "Conferisci all'armatura o allo scudo toccato un bonus di +1 alla CA ogni 4 livelli dell'incantatore (massimo +5).";
        case 2689: // bigby's forceful hand
            return "Livello/i incantatore: Mago / Stregone 6\n" +
                   "Livello innato: 6\n" +
                   "Scuola: Invocazione\n" +
                   "Descrittore/i:\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Lungo\n" +
                   "Area di effetto / Bersaglio: Singolo\n" +
                   "Durata: 1 round / livello\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Nessuno\n" +
                   "Resistenza agli incantesimi: S\xec\n" +
                   "\n" +
                   "Una mano gigantesca appare e tenta di spingere un bersaglio. La mano ottiene un bonus di +9 alla prova di Forza. Un bersaglio spinto cade a terra ed \xe8 frastornato per la durata dell'incantesimo.";
        case 6114: // circle of death
            return "Livello/i incantatore: Mago / Stregone 6\n" +
                   "Livello innato: 6\n" +
                   "Scuola: Necromanzia\n" +
                   "Descrittore/i: Morte\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Medio\n" +
                   "Area di effetto / Bersaglio: Colossale\n" +
                   "Durata: Istantanea\n" +
                   "Controincantesimi aggiuntivi: Interdizione alla morte\n" +
                   "Tiro salvezza: Tempra nega\n" +
                   "Resistenza agli incantesimi: S\xec\n" +
                   "\n" +
                   "Un'ondata di energia negativa esplode dal punto bersaglio. Un numero di creature nemiche pari a 1d4 per livello dell'incantatore deve superare un tiro salvezza su Tempra o morire, a partire da quelle con meno Dadi Vita.";
        case 2371: // greater sanctuary
            return "Livello/i incantatore: Chierico 6, Mago / Stregone 8\n" +
                   "Livello innato: 7\n" +
                   "Scuola: Trasmutazione\n" +
                   "Descrittore/i:\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Personale\n" +
                   "Area di effetto / Bersaglio: Incantatore\n" +
                   "Durata: 1 round / livello\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Nessuno\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "L'incantatore diventa etereo. Nessun'altra creatura pu\xf2 individuarlo. Attaccare o compiere un'azione ostile fa svanire lo stato etereo.";
        case 6518: // true seeing
            return "Livello/i incantatore: Chierico 5, Druido 7, Mago / Stregone 6\n" +
                   "Livello innato: 5\n" +
                   "Scuola: Divinazione\n" +
                   "Descrittore/i:\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Contatto\n" +
                   "Area di effetto / Bersaglio: Singolo\n" +
                   "Durata: 1 minuto / livello\n" +
                   "Controincantesimi aggiuntivi: Convocazione d'ombra superiore\n" +
                   "Tiro salvezza: Innocuo\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "La creatura bersaglio pu\xf2 vedere attraverso gli effetti di Oscurit\xe0 e Invisibilit\xe0 e ottiene un bonus di +20 a tutte le prove di Osservare e Cercare.";
        case 6544: // find traps
            return "Livello/i incantatore: Bardo 3, Chierico 2, Mago / Stregone 3\n" +
                   "Livello innato: 2\n" +
                   "Scuola: Divinazione\n" +
                   "Descrittore/i:\n" +
                   "Componente/i: Verbale, Somatica\n" +
                   "Raggio: Personale\n" +
                   "Area di effetto / Bersaglio: Colossale\n" +
                   "Durata: Istantanea\n" +
                   "Controincantesimi aggiuntivi:\n" +
                   "Tiro salvezza: Innocuo\n" +
                   "Resistenza agli incantesimi: No\n" +
                   "\n" +
                   "L'incantatore viene a conoscenza di tutte le trappole nell'area di effetto e l'incantesimo tenta di disattivarle.";
        case 2812: // divine might
            return "Tipo di talento: Generale\n" +
                   "Prerequisito: Scacciare non morti, CAR 13+, FOR 13+, Attacco Poderoso.\n" +
                   "Specifiche: il personaggio pu\xf2 spendere uno dei suoi tentativi di scacciare non morti per aggiungere il suo bonus di Carisma a tutti i danni delle armi per 1 minuto, pi\xf9 un numero di round pari al suo bonus di Carisma.\n" +
                   "Uso: Selezionato.";
        case 2814: // divine shield
            return "Tipo di talento: Generale\n" +
                   "Prerequisito: Scacciare non morti, CAR 13+, FOR 13+, Attacco Poderoso.\n" +
                   "Specifiche: il personaggio pu\xf2 spendere uno dei suoi tentativi di scacciare non morti per aggiungere il suo bonus di Carisma alla sua classe armatura per 1 minuto, pi\xf9 un numero di round pari al suo bonus di Carisma.\n" +
                   "Uso: Selezionato.";
        case 8781: // divine wrath
            return "Tipo di talento: Classe\n" +
                   "Prerequisito: Campione di Torm di livello 5.\n" +
                   "Specifiche: una volta al giorno il Campione pu\xf2 incanalare una parte del potere della sua divinit\xe0, ottenendo un bonus di +3 ai tiri per colpire, ai danni e ai tiri salvezza per 5 round ogni 2 punti del suo bonus di Carisma. Ottiene inoltre una riduzione del danno di 5/+1. I bonus ai tiri per colpire e ai tiri salvezza aumentano di +2 al livello 10.\n" +
                   "Uso: Selezionato";
        case 9018: // champion of torm
            return "(CLASSE DI PRESTIGIO)\n" +
                   "I Campioni di Torm sono possenti guerrieri che si dedicano alla causa di Torm, difendendo i luoghi sacri, distruggendo i nemici della chiesa e uccidendo bestie leggendarie. Torm \xe8 il patrono dei paladini e un implacabile nemico della corruzione e del male.\n" +
                   "\n" +
                   "- Dado Vita: d10.\n" +
                   "- Competenze: tutte le armi semplici e da guerra, armature leggere e medie, e scudi.\n" +
                   "- Punti abilit\xe0: 2 + modificatore di INT.\n" +
                   "\n" +
                   "REQUISITI:\n" +
                   "\n" +
                   "Bonus di attacco base: +7\n" +
                   "Talenti: Arma Focalizzata in un'arma da mischia.\n" +
                   "Allineamento: qualsiasi non malvagio\n" +
                   "\n" +
                   "CAPACIT\xc0:\n" +
                   "\n" +
                   "Livello\n" +
                   "1: Imposizione delle mani - Pu\xf2 curare danni pari al livello di classe moltiplicato per il modificatore di Carisma, infligge danni alle creature non morte\n" +
                   "2: Difesa sacra - +1 a tutti i tiri salvezza.\n" +
                   "3: Punire il male - Una volta al giorno pu\xf2 aggiungere il bonus di Carisma al tiro per colpire e infliggere +1 danno per livello di Campione e Paladino.\n" +
                   "4: Difesa sacra - +2 a tutti i tiri salvezza.\n" +
                   "5: Ira divina - Una volta al giorno +3 ad attacco, danni e tiri salvezza e riduzione del danno +1/5, per 5 round ogni 2 punti di bonus di Carisma.\n" +
                   "6: Difesa sacra - +3 a tutti i tiri salvezza.\n" +
                   "8: Difesa sacra - +4 a tutti i tiri salvezza.\n" +
                   "10: Difesa sacra - +5 a tutti i tiri salvezza.\n" +
                   "\n" +
                   "I Campioni di Torm ricevono un talento bonus ogni due livelli.";
        case 111717: // heroic shield
            return "Tipo di talento: Classe\n" +
                   "Prerequisito: Cavaliere del Drago Purpureo di livello 1.\n" +
                   "Specifiche: puoi aiutare un alleato conferendogli un bonus di +4 alla classe armatura finch\xe9 non proteggi qualcun altro.\n" +
                   "Uso: Selezionato.";
        case 111713: // purple dragon knight
            return "(CLASSE DI PRESTIGIO)\n" +
                   "I celebri Draghi Purpurei del Cormyr sono considerati in tutto il Faer\xfbn un esempio di soldati disciplinati, abili e leali. La loro reputazione \xe8 meritata in parte grazie alle gesta eroiche dei loro capi, i Cavalieri del Drago Purpureo. Questi sviluppano doti straordinarie nel coordinare e guidare i soldati. La maggior parte \xe8 composta da guerrieri, ranger o paladini, ma anche alcuni bardi, chierici e ladri sono diventati Cavalieri del Drago Purpureo. Stregoni e maghi tendono a unirsi ai Maghi della Guerra, la brigata d'\xe9lite di incantatori combattenti del Cormyr, mentre i barbari sono troppo indisciplinati, e druidi e monaci troppo \"incivili\" nel Cormyr, per intraprendere questa carriera.\n" +
                   "\n" +
                   "- Dado Vita: d10.\n" +
                   "- Competenze: il Cavaliere del Drago Purpureo non ottiene competenze aggiuntive.\n" +
                   "- Punti abilit\xe0: 2 + modificatore di INT.\n" +
                   "\n" +
                   "REQUISITI:\n" +
                   "\n" +
                   "Allineamento: non malvagio e non caotico.\n" +
                   "Bonus di attacco base: +4.\n" +
                   "Talenti: Combattere in Sella (richiede Cavalcare 1).\n" +
                   "Abilit\xe0: Osservare 2 gradi, Intimidire 1 grado, Ascoltare 2 gradi, Persuadere 1 grado, Cavalcare 2 gradi.\n" +
                   "\n" +
                   "CAPACIT\xc0:\n" +
                   "\n" +
                   "Livello\n" +
                   "1: Grido di raccolta - Bonus di +1 all'attacco a tutti gli alleati entro 60 piedi, utilizzabile tre volte al giorno.\n" +
                   "    Scudo eroico - Pu\xf2 difendere un alleato vicino, conferendogli un bonus di +4 alla classe armatura finch\xe9 non viene protetto un altro.\n" +
                   "2: Ispirare coraggio - +2 ai tiri salvezza contro effetti mentali e +1 all'attacco e ai danni, utilizzabile una volta al giorno.\n" +
                   "3: Paura - Come l'incantesimo Paura, utilizzabile una volta al giorno.\n" +
                   "4: Ispirare coraggio - Ora pu\xf2 essere usato due volte al giorno.\n" +
                   "   Giuramento d'ira - Bonus di +2 ad attacco, danni, tiri salvezza e abilit\xe0 contro un singolo nemico.\n" +
                   "5: Ultima resistenza - +2d10 PF a un numero di alleati pari al livello di Cavaliere del Drago Purpureo + bonus di Carisma, una volta al giorno.";
        case 111773: // material item property
            return "Speciale:";
    }
    return "";
}
