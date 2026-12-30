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
                   "Durata: 1 ora / livello\n" +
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
                   "Durata: 1 minuto / livello\n" +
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
                   "L'incantatore diventa etereo. Nessun'altra creatura pu\xf2 individuarlo. Attaccare o compiere un'azione ostile fa svanire lo stato etereo.\n" +
                   "\n" +
                   "L'efficacia di questo incantesimo diminuisce a ogni uso, fino al 25% della durata. Si ripristina quando la creatura influenzata riposa.";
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
        case 111773: // material item property
            return "Speciale:";
    }
    return "";
}
