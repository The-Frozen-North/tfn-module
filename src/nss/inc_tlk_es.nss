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
                   "Duraci\xf3n: 1 hora / nivel\n" +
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
                   "Duraci\xf3n: 1 minuto / nivel\n" +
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
                   "El lanzador se vuelve et\xe9reo. Ninguna otra criatura puede detectarlo. Atacar o realizar una acci\xf3n hostil pone fin al estado et\xe9reo.\n" +
                   "\n" +
                   "La eficacia de este conjuro disminuye con cada uso, hasta el 25% de su duraci\xf3n. Se restablece cuando la criatura afectada descansa.";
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
        case 111773: // material item property
            return "Especial:";
    }
    return "";
}
