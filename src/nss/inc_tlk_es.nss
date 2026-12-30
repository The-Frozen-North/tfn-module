// Spanish text for the descriptions we changed. Read by inc_tlk.nss.
// Accented letters are written as cp1252 escapes, like \xe9. See docs/systems/spells-and-combat.md.

string TlkSpanish(int nStrRef)
{
    switch (nStrRef)
    {
        case 40067: // stealth
            return "En modo sigilo, tu personaje es casi indetectable. Las criaturas har\xe1n pruebas de Escuchar y Avistar contra tus habilidades Moverse sigilosamente y Esconderse. Si fallas la prueba de habilidad, te descubrir\xe1n.";
        case 6026: // flurry of blows
            return "Tipo de dote: Clase\n" +
                   "Requisito: Monje de nivel 1.\n" +
                   "Detalles: los monjes reciben un ataque adicional por asalto cuando luchan con ataques sin armas, kamas, bastones o shurikens. Sin embargo, todos los ataques de ese asalto sufren un penalizador de -2 al ataque.\n" +
                   "Uso: Combate.";
        case 6099: // barkskin
            return "Nivel(es) de lanzador: Druida 2\n" +
                   "Nivel innato: 2\n" +
                   "Escuela: Transmutaci\xf3n\n" +
                   "Descriptor(es): Ninguno\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Toque\n" +
                   "\xc1rea de efecto / Objetivo: Individual\n" +
                   "Duraci\xf3n: 1 hora / nivel\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Inofensivo\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "Piel robliza endurece la piel de la criatura objetivo y le otorga una bonificaci\xf3n de armadura natural a la clase de armadura seg\xfan el nivel del lanzador:\n" +
                   "Niveles 1-6: +2\n" +
                   "Niveles 7-12: +3\n" +
                   "Niveles 13+: +4";
        case 3782: // darkfire
            return "Nivel(es) de lanzador: Cl\xe9rigo 3\n" +
                   "Nivel innato: 3\n" +
                   "Escuela: Evocaci\xf3n\n" +
                   "Descriptor(es): Fuego\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Toque\n" +
                   "\xc1rea de efecto / Objetivo: Criatura, arma cuerpo a cuerpo\n" +
                   "Duraci\xf3n: 2 minutos / nivel\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Ninguno\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "Este conjuro permite al lanzador prender fuego a un arma no m\xe1gica. El arma causar\xe1 1d6 puntos de da\xf1o por fuego. El lanzador puede elegir como objetivo un arma cuerpo a cuerpo concreta de su inventario o una criatura, para encantar el arma que esta empu\xf1a.";
        case 3764: // flame weapon
            return "Nivel(es) de lanzador: Mago / Hechicero 2\n" +
                   "Nivel innato: 2\n" +
                   "Escuela: Evocaci\xf3n\n" +
                   "Descriptor(es): Encantamiento de arma\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Toque\n" +
                   "\xc1rea de efecto / Objetivo: Criatura o arma cuerpo a cuerpo\n" +
                   "Duraci\xf3n: 2 minutos / nivel\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Ninguno\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "Envuelve en llamas un arma cuerpo a cuerpo, que causa 1d4 puntos de da\xf1o por fuego. El objetivo de este conjuro puede ser un arma concreta o una criatura.";
        case 54: // divine favor
            return "Nivel(es) de lanzador: Cl\xe9rigo 1, Palad\xedn 1\n" +
                   "Nivel innato: 1\n" +
                   "Escuela: Evocaci\xf3n\n" +
                   "Descriptor(es):\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Personal\n" +
                   "\xc1rea de efecto / Objetivo: Lanzador\n" +
                   "Duraci\xf3n: 1 minuto\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Ninguno\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "El lanzador obtiene una bonificaci\xf3n de +1 a las tiradas de ataque y de da\xf1o con armas por cada cuatro niveles de lanzador (como m\xednimo +1, hasta un m\xe1ximo de +5).";
        case 3770: // greater magic weapon
            return "Nivel(es) de lanzador: Bardo 3, Cl\xe9rigo 4, Palad\xedn 3, Mago / Hechicero 3\n" +
                   "Nivel innato: 3\n" +
                   "Escuela: Transmutaci\xf3n\n" +
                   "Descriptor(es): Encantamiento de arma\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Corto\n" +
                   "\xc1rea de efecto / Objetivo: Criatura o arma cuerpo a cuerpo\n" +
                   "Duraci\xf3n: 1 hora / nivel\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Ninguno\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "Otorgas al arma tocada una bonificaci\xf3n de mejora de +2. Puedes elegir como objetivo directamente el arma sobre la que quieres lanzar este conjuro, o bien una criatura, en cuyo caso afecta al arma de su mano principal.";
        case 3772: // magic vestment
            return "Nivel(es) de lanzador: Cl\xe9rigo 3\n" +
                   "Nivel innato: 3\n" +
                   "Escuela: Transmutaci\xf3n\n" +
                   "Descriptor(es): Encantamiento de armadura\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Toque\n" +
                   "\xc1rea de efecto / Objetivo: Criatura, armadura o escudo\n" +
                   "Duraci\xf3n: 1 hora / nivel\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Ninguno\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "Otorgas a la armadura o al escudo tocado una bonificaci\xf3n de +1 a la CA por cada 4 niveles de lanzador (m\xe1ximo +5).";
        case 2689: // bigby's forceful hand
            return "Nivel(es) de lanzador: Mago / Hechicero 6\n" +
                   "Nivel innato: 6\n" +
                   "Escuela: Evocaci\xf3n\n" +
                   "Descriptor(es):\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Largo\n" +
                   "\xc1rea de efecto / Objetivo: Individual\n" +
                   "Duraci\xf3n: 1 asalto / nivel\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Ninguno\n" +
                   "Resistencia a conjuros: S\xed\n" +
                   "\n" +
                   "Aparece una mano gigante que intenta embestir a un objetivo. La mano obtiene una bonificaci\xf3n de +9 a la prueba de Fuerza. Un objetivo embestido queda derribado y atontado mientras dure el conjuro.";
        case 6114: // circle of death
            return "Nivel(es) de lanzador: Mago / Hechicero 6\n" +
                   "Nivel innato: 6\n" +
                   "Escuela: Nigromancia\n" +
                   "Descriptor(es): Muerte\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Medio\n" +
                   "\xc1rea de efecto / Objetivo: Colosal\n" +
                   "Duraci\xf3n: Instant\xe1nea\n" +
                   "Contraconjuros adicionales: Custodia contra la muerte\n" +
                   "Tiro de salvaci\xf3n: Fortaleza niega\n" +
                   "Resistencia a conjuros: S\xed\n" +
                   "\n" +
                   "Una oleada de energ\xeda negativa estalla desde el lugar elegido. Un n\xfamero de criaturas enemigas igual a 1d4 por nivel de lanzador debe superar una salvaci\xf3n de Fortaleza o morir, empezando por las criaturas con menos Dados de Golpe.";
        case 2371: // greater sanctuary
            return "Nivel(es) de lanzador: Cl\xe9rigo 6, Mago / Hechicero 8\n" +
                   "Nivel innato: 7\n" +
                   "Escuela: Transmutaci\xf3n\n" +
                   "Descriptor(es):\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Personal\n" +
                   "\xc1rea de efecto / Objetivo: Lanzador\n" +
                   "Duraci\xf3n: 1 asalto / nivel\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Ninguno\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "El lanzador se vuelve et\xe9reo. Ninguna otra criatura puede detectarlo. Atacar o realizar una acci\xf3n hostil pone fin al estado et\xe9reo.";
        case 6518: // true seeing
            return "Nivel(es) de lanzador: Cl\xe9rigo 5, Druida 7, Mago / Hechicero 6\n" +
                   "Nivel innato: 5\n" +
                   "Escuela: Adivinaci\xf3n\n" +
                   "Descriptor(es):\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Toque\n" +
                   "\xc1rea de efecto / Objetivo: Individual\n" +
                   "Duraci\xf3n: 1 minuto / nivel\n" +
                   "Contraconjuros adicionales: Conjuraci\xf3n sombr\xeda mayor\n" +
                   "Tiro de salvaci\xf3n: Inofensivo\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "La criatura objetivo puede ver a trav\xe9s de los efectos de Oscuridad e Invisibilidad, y obtiene una bonificaci\xf3n de +20 a todas las pruebas de Avistar y Buscar.";
        case 6544: // find traps
            return "Nivel(es) de lanzador: Bardo 3, Cl\xe9rigo 2, Mago / Hechicero 3\n" +
                   "Nivel innato: 2\n" +
                   "Escuela: Adivinaci\xf3n\n" +
                   "Descriptor(es):\n" +
                   "Componente(s): Verbal, Som\xe1tico\n" +
                   "Alcance: Personal\n" +
                   "\xc1rea de efecto / Objetivo: Colosal\n" +
                   "Duraci\xf3n: Instant\xe1nea\n" +
                   "Contraconjuros adicionales:\n" +
                   "Tiro de salvaci\xf3n: Inofensivo\n" +
                   "Resistencia a conjuros: No\n" +
                   "\n" +
                   "El lanzador descubre todas las trampas que haya en el \xe1rea de efecto, y el conjuro intenta desactivarlas.";
        case 2812: // divine might
            return "Tipo de dote: General\n" +
                   "Requisito: Expulsar muertos vivientes, CAR 13+, FUE 13+, Ataque poderoso.\n" +
                   "Detalles: el personaje puede gastar uno de sus intentos de expulsar muertos vivientes para sumar su bonificaci\xf3n de Carisma a todo el da\xf1o con armas durante 1 minuto, m\xe1s un n\xfamero de asaltos igual a su bonificaci\xf3n de Carisma.\n" +
                   "Uso: Seleccionado.";
        case 2814: // divine shield
            return "Tipo de dote: General\n" +
                   "Requisito: Expulsar muertos vivientes, CAR 13+, FUE 13+, Ataque poderoso.\n" +
                   "Detalles: el personaje puede gastar uno de sus intentos de expulsar muertos vivientes para sumar su bonificaci\xf3n de Carisma a su clase de armadura durante 1 minuto, m\xe1s un n\xfamero de asaltos igual a su bonificaci\xf3n de Carisma.\n" +
                   "Uso: Seleccionado.";
        case 8781: // divine wrath
            return "Tipo de dote: Clase\n" +
                   "Requisito: Campe\xf3n de Torm de nivel 5.\n" +
                   "Detalles: una vez al d\xeda, el campe\xf3n puede canalizar una parte del poder de su deidad y obtener una bonificaci\xf3n de +3 a las tiradas de ataque, al da\xf1o y a las tiradas de salvaci\xf3n durante 5 asaltos por cada 2 puntos de su bonificaci\xf3n de Carisma. Tambi\xe9n obtiene una reducci\xf3n de da\xf1o de 5/+1. Las bonificaciones a las tiradas de ataque y de salvaci\xf3n aumentan en +2 en el nivel 10.\n" +
                   "Uso: Seleccionado";
        case 9018: // champion of torm
            return "(CLASE DE PRESTIGIO)\n" +
                   "Los Campeones de Torm son poderosos guerreros que se consagran a la causa de Torm: defienden el suelo sagrado, destruyen a los enemigos de la iglesia y dan muerte a bestias m\xedticas. Torm es el patr\xf3n de los paladines y un enemigo inflexible de la corrupci\xf3n y el mal.\n" +
                   "\n" +
                   "- Dado de Golpe: d10.\n" +
                   "- Competencias: todas las armas simples y marciales, armaduras ligeras e intermedias, y escudos.\n" +
                   "- Puntos de habilidad: 2 + modificador de INT.\n" +
                   "\n" +
                   "REQUISITOS:\n" +
                   "\n" +
                   "Bonificaci\xf3n de ataque base: +7\n" +
                   "Dotes: Soltura con un arma cuerpo a cuerpo.\n" +
                   "Alineamiento: cualquiera no maligno\n" +
                   "\n" +
                   "APTITUDES:\n" +
                   "\n" +
                   "Nivel\n" +
                   "1: Imposici\xf3n de manos - Puede curar un da\xf1o igual al nivel de clase multiplicado por el modificador de Carisma, causa da\xf1o a las criaturas muertas vivientes\n" +
                   "2: Defensa sagrada - +1 a todas las tiradas de salvaci\xf3n.\n" +
                   "3: Castigar el mal - Una vez al d\xeda puede sumar su bonificaci\xf3n de Carisma a la tirada de ataque y causar +1 punto de da\xf1o por nivel de Campe\xf3n y Palad\xedn.\n" +
                   "4: Defensa sagrada - +2 a todas las tiradas de salvaci\xf3n.\n" +
                   "5: Ira divina - Una vez al d\xeda, +3 al ataque, al da\xf1o y a las tiradas de salvaci\xf3n y reducci\xf3n de da\xf1o +1/5, durante 5 asaltos por cada 2 puntos de bonificaci\xf3n de Carisma.\n" +
                   "6: Defensa sagrada - +3 a todas las tiradas de salvaci\xf3n.\n" +
                   "8: Defensa sagrada - +4 a todas las tiradas de salvaci\xf3n.\n" +
                   "10: Defensa sagrada - +5 a todas las tiradas de salvaci\xf3n.\n" +
                   "\n" +
                   "Los Campeones de Torm reciben una dote adicional cada dos niveles.";
        case 111717: // heroic shield
            return "Tipo de dote: Clase\n" +
                   "Requisito: Caballero del Drag\xf3n P\xfarpura de nivel 1.\n" +
                   "Detalles: puedes ayudar a un aliado otorg\xe1ndole una bonificaci\xf3n de +4 a su clase de armadura hasta que protejas a otra persona.\n" +
                   "Uso: Seleccionado.";
        case 111713: // purple dragon knight
            return "(CLASE DE PRESTIGIO)\n" +
                   "Los famosos Dragones P\xfarpura de Cormyr son considerados en todo Faer\xfbn un ejemplo de soldados disciplinados, h\xe1biles y leales. Merecen su reputaci\xf3n en parte por las haza\xf1as heroicas de sus l\xedderes, los Caballeros del Drag\xf3n P\xfarpura. Estos desarrollan una habilidad extraordinaria para coordinar y dirigir soldados. La mayor\xeda son guerreros, exploradores o paladines, pero tambi\xe9n algunos bardos, cl\xe9rigos y p\xedcaros han llegado a ser Caballeros del Drag\xf3n P\xfarpura. Los hechiceros y magos suelen unirse a los Magos de Guerra, la brigada de \xe9lite de lanzadores de conjuros combatientes de Cormyr, mientras que los b\xe1rbaros son demasiado indisciplinados, y los druidas y monjes demasiado \"incivilizados\" en Cormyr, para seguir esta carrera.\n" +
                   "\n" +
                   "- Dado de Golpe: d10.\n" +
                   "- Competencias: el Caballero del Drag\xf3n P\xfarpura no obtiene competencias adicionales.\n" +
                   "- Puntos de habilidad: 2 + modificador de INT.\n" +
                   "\n" +
                   "REQUISITOS:\n" +
                   "\n" +
                   "Alineamiento: no maligno y no ca\xf3tico.\n" +
                   "Bonificaci\xf3n de ataque base: +4.\n" +
                   "Dotes: Combate montado (requiere Montar 1).\n" +
                   "Habilidades: Avistar 2 rangos, Intimidar 1 rango, Escuchar 2 rangos, Persuadir 1 rango, Montar 2 rangos.\n" +
                   "\n" +
                   "APTITUDES:\n" +
                   "\n" +
                   "Nivel\n" +
                   "1: Grito de reuni\xf3n - Bonificaci\xf3n de +1 al ataque para todos los aliados en un radio de 60 pies, puede usarse tres veces al d\xeda.\n" +
                   "    Escudo heroico - Puede defender a un aliado cercano y otorgarle una bonificaci\xf3n de +4 a la clase de armadura hasta que se proteja a otro.\n" +
                   "2: Inspirar valor - +2 a las salvaciones contra efectos mentales y +1 al ataque y al da\xf1o, puede usarse una vez al d\xeda.\n" +
                   "3: Miedo - Como el conjuro Miedo, puede usarse una vez al d\xeda.\n" +
                   "4: Inspirar valor - Ahora puede usarse dos veces al d\xeda.\n" +
                   "   Juramento de ira - Bonificaci\xf3n de +2 al ataque, da\xf1o, salvaciones y habilidades contra un solo enemigo.\n" +
                   "5: \xdaltima resistencia - +2d10 PG a un n\xfamero de aliados igual al nivel de Caballero del Drag\xf3n P\xfarpura + bonificaci\xf3n de Carisma, una vez al d\xeda.";
        case 111773: // material item property
            return "Especial:";
    }
    return "";
}
