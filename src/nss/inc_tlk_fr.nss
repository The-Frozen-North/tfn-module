// French text for the descriptions we changed. Read by inc_tlk.nss.
// Accented letters are written as cp1252 escapes, like \xe9. See docs/systems/spells-and-combat.md.

string TlkFrench(int nStrRef)
{
    switch (nStrRef)
    {
        case 40067: // stealth
            return "En mode furtif, votre personnage est presque ind\xe9tectable. Les cr\xe9atures effectuent des tests de Perception auditive et de D\xe9tection oppos\xe9s \xe0 vos comp\xe9tences D\xe9placement silencieux et Discr\xe9tion. Si vous ratez le test de comp\xe9tence, elles vous remarquent.";
        case 6026: // flurry of blows
            return "Type de don : classe\n" +
                   "Condition requise : moine de niveau 1.\n" +
                   "D\xe9tails : le moine b\xe9n\xe9ficie d'une attaque suppl\xe9mentaire par round lorsqu'il combat \xe0 mains nues ou avec des kamas, des b\xe2tons ou des shurikens. Toutefois, toutes les attaques de ce round subissent un malus de -2.\n" +
                   "Utilisation : combat.";
        case 6099: // barkskin
            return "Niveau(x) de lanceur de sorts : Druide 2\n" +
                   "Niveau inn\xe9 : 2\n" +
                   "\xc9cole : transmutation\n" +
                   "Cat\xe9gorie(s) : aucune\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : contact\n" +
                   "Zone d'effet / cible : cible unique\n" +
                   "Dur\xe9e : 1 heure / niveau\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : inoffensif\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "Peau d'\xe9corce durcit la peau de la cr\xe9ature cibl\xe9e et lui conf\xe8re un bonus d'armure naturelle \xe0 la classe d'armure, selon le niveau du lanceur de sorts :\n" +
                   "Niveaux 1-6 : +2\n" +
                   "Niveaux 7-12 : +3\n" +
                   "Niveaux 13+ : +4";
        case 3782: // darkfire
            return "Niveau(x) de lanceur de sorts : Pr\xeatre 3\n" +
                   "Niveau inn\xe9 : 3\n" +
                   "\xc9cole : \xe9vocation\n" +
                   "Cat\xe9gorie(s) : feu\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : contact\n" +
                   "Zone d'effet / cible : cr\xe9ature, arme de corps \xe0 corps\n" +
                   "Dur\xe9e : 2 minutes / niveau\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : aucun\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "Ce sort permet d'enflammer une arme non magique. L'arme inflige 1d6 points de d\xe9g\xe2ts de feu. Le lanceur de sorts peut cibler une arme de corps \xe0 corps de son inventaire, ou une cr\xe9ature afin d'enchanter l'arme qu'elle manie.";
        case 3764: // flame weapon
            return "Niveau(x) de lanceur de sorts : Magicien / Ensorceleur 2\n" +
                   "Niveau inn\xe9 : 2\n" +
                   "\xc9cole : \xe9vocation\n" +
                   "Cat\xe9gorie(s) : enchantement d'arme\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : contact\n" +
                   "Zone d'effet / cible : cr\xe9ature ou arme de corps \xe0 corps\n" +
                   "Dur\xe9e : 2 minutes / niveau\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : aucun\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "Enflamme une arme de corps \xe0 corps, qui inflige 1d4 points de d\xe9g\xe2ts de feu. Ce sort peut cibler une arme pr\xe9cise ou une cr\xe9ature.";
        case 54: // divine favor
            return "Niveau(x) de lanceur de sorts : Pr\xeatre 1, Paladin 1\n" +
                   "Niveau inn\xe9 : 1\n" +
                   "\xc9cole : \xe9vocation\n" +
                   "Cat\xe9gorie(s) :\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : personnelle\n" +
                   "Zone d'effet / cible : lanceur de sorts\n" +
                   "Dur\xe9e : 1 minute\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : aucun\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "Le lanceur de sorts gagne un bonus de +1 aux jets d'attaque et de d\xe9g\xe2ts des armes tous les quatre niveaux de lanceur de sorts (au moins +1, jusqu'\xe0 un maximum de +5).";
        case 3770: // greater magic weapon
            return "Niveau(x) de lanceur de sorts : Barde 3, Pr\xeatre 4, Paladin 3, Magicien / Ensorceleur 3\n" +
                   "Niveau inn\xe9 : 3\n" +
                   "\xc9cole : transmutation\n" +
                   "Cat\xe9gorie(s) : enchantement d'arme\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : courte\n" +
                   "Zone d'effet / cible : cr\xe9ature ou arme de corps \xe0 corps\n" +
                   "Dur\xe9e : 1 heure / niveau\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : aucun\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "Vous conf\xe9rez \xe0 l'arme touch\xe9e un bonus d'alt\xe9ration de +2. Vous pouvez cibler directement l'arme sur laquelle vous voulez lancer ce sort, ou cibler une cr\xe9ature, auquel cas le sort affecte l'arme qu'elle tient dans sa main principale.";
        case 3772: // magic vestment
            return "Niveau(x) de lanceur de sorts : Pr\xeatre 3\n" +
                   "Niveau inn\xe9 : 3\n" +
                   "\xc9cole : transmutation\n" +
                   "Cat\xe9gorie(s) : enchantement d'armure\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : contact\n" +
                   "Zone d'effet / cible : cr\xe9ature, armure ou bouclier\n" +
                   "Dur\xe9e : 1 heure / niveau\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : aucun\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "Vous conf\xe9rez \xe0 l'armure ou au bouclier touch\xe9 un bonus de +1 \xe0 la CA par tranche de 4 niveaux de lanceur de sorts (maximum +5).";
        case 2689: // bigby's forceful hand
            return "Niveau(x) de lanceur de sorts : Magicien / Ensorceleur 6\n" +
                   "Niveau inn\xe9 : 6\n" +
                   "\xc9cole : \xe9vocation\n" +
                   "Cat\xe9gorie(s) :\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : longue\n" +
                   "Zone d'effet / cible : cible unique\n" +
                   "Dur\xe9e : 1 round / niveau\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : aucun\n" +
                   "R\xe9sistance \xe0 la magie : oui\n" +
                   "\n" +
                   "Une main g\xe9ante appara\xeet et tente de bousculer une cible. La main b\xe9n\xe9ficie d'un bonus de +9 au test de Force. Une cible bouscul\xe9e est renvers\xe9e et reste h\xe9b\xe9t\xe9e pendant la dur\xe9e du sort.";
        case 6114: // circle of death
            return "Niveau(x) de lanceur de sorts : Magicien / Ensorceleur 6\n" +
                   "Niveau inn\xe9 : 6\n" +
                   "\xc9cole : n\xe9cromancie\n" +
                   "Cat\xe9gorie(s) : mort\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : moyenne\n" +
                   "Zone d'effet / cible : colossale\n" +
                   "Dur\xe9e : instantan\xe9e\n" +
                   "Contresorts suppl\xe9mentaires : Protection contre la mort\n" +
                   "Jet de sauvegarde : Vigueur annule\n" +
                   "R\xe9sistance \xe0 la magie : oui\n" +
                   "\n" +
                   "Une vague d'\xe9nergie n\xe9gative jaillit de l'endroit cibl\xe9. Un nombre de cr\xe9atures ennemies \xe9gal \xe0 1d4 par niveau de lanceur de sorts doivent r\xe9ussir un jet de Vigueur ou mourir, en commen\xe7ant par celles qui ont le moins de d\xe9s de vie.";
        case 2371: // greater sanctuary
            return "Niveau(x) de lanceur de sorts : Pr\xeatre 6, Magicien / Ensorceleur 8\n" +
                   "Niveau inn\xe9 : 7\n" +
                   "\xc9cole : transmutation\n" +
                   "Cat\xe9gorie(s) :\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : personnelle\n" +
                   "Zone d'effet / cible : lanceur de sorts\n" +
                   "Dur\xe9e : 1 round / niveau\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : aucun\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "Le lanceur de sorts devient \xe9th\xe9r\xe9. Aucune autre cr\xe9ature ne peut le d\xe9tecter. Attaquer ou accomplir une action hostile met fin \xe0 l'\xe9tat \xe9th\xe9r\xe9.";
        case 6518: // true seeing
            return "Niveau(x) de lanceur de sorts : Pr\xeatre 5, Druide 7, Magicien / Ensorceleur 6\n" +
                   "Niveau inn\xe9 : 5\n" +
                   "\xc9cole : divination\n" +
                   "Cat\xe9gorie(s) :\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : contact\n" +
                   "Zone d'effet / cible : cible unique\n" +
                   "Dur\xe9e : 1 minute / niveau\n" +
                   "Contresorts suppl\xe9mentaires : Convocation d'ombres sup\xe9rieure\n" +
                   "Jet de sauvegarde : inoffensif\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "La cr\xe9ature cibl\xe9e peut voir \xe0 travers les effets de T\xe9n\xe8bres et d'Invisibilit\xe9, et gagne un bonus de +20 \xe0 tous les tests de D\xe9tection et de Fouille.";
        case 6544: // find traps
            return "Niveau(x) de lanceur de sorts : Barde 3, Pr\xeatre 2, Magicien / Ensorceleur 3\n" +
                   "Niveau inn\xe9 : 2\n" +
                   "\xc9cole : divination\n" +
                   "Cat\xe9gorie(s) :\n" +
                   "Composante(s) : verbale, gestuelle\n" +
                   "Port\xe9e : personnelle\n" +
                   "Zone d'effet / cible : colossale\n" +
                   "Dur\xe9e : instantan\xe9e\n" +
                   "Contresorts suppl\xe9mentaires :\n" +
                   "Jet de sauvegarde : inoffensif\n" +
                   "R\xe9sistance \xe0 la magie : non\n" +
                   "\n" +
                   "Le lanceur de sorts prend connaissance de tous les pi\xe8ges pr\xe9sents dans la zone d'effet, et le sort tente de les d\xe9samorcer.";
        case 2812: // divine might
            return "Type de don : g\xe9n\xe9ral\n" +
                   "Condition requise : Renvoi des morts-vivants, CHA 13+, FOR 13+, Attaque en puissance.\n" +
                   "D\xe9tails : le personnage peut d\xe9penser une de ses tentatives de renvoi des morts-vivants pour ajouter son bonus de Charisme \xe0 tous les d\xe9g\xe2ts de ses armes pendant 1 minute, plus un nombre de rounds \xe9gal \xe0 son bonus de Charisme.\n" +
                   "Utilisation : s\xe9lectionn\xe9.";
        case 2814: // divine shield
            return "Type de don : g\xe9n\xe9ral\n" +
                   "Condition requise : Renvoi des morts-vivants, CHA 13+, FOR 13+, Attaque en puissance.\n" +
                   "D\xe9tails : le personnage peut d\xe9penser une de ses tentatives de renvoi des morts-vivants pour ajouter son bonus de Charisme \xe0 sa classe d'armure pendant 1 minute, plus un nombre de rounds \xe9gal \xe0 son bonus de Charisme.\n" +
                   "Utilisation : s\xe9lectionn\xe9.";
        case 8781: // divine wrath
            return "Type de don : classe\n" +
                   "Condition requise : Champion de Torm de niveau 5.\n" +
                   "D\xe9tails : une fois par jour, le champion peut canaliser une partie du pouvoir de sa divinit\xe9. Il gagne un bonus de +3 aux jets d'attaque, aux d\xe9g\xe2ts et aux jets de sauvegarde, pendant 5 rounds par tranche de 2 points de son bonus de Charisme. Il gagne \xe9galement une r\xe9duction des d\xe9g\xe2ts de 5/+1. Les bonus aux jets d'attaque et de sauvegarde augmentent de +2 au niveau 10.\n" +
                   "Utilisation : s\xe9lectionn\xe9";
        case 9018: // champion of torm
            return "(CLASSE DE PRESTIGE)\n" +
                   "Les Champions de Torm sont de puissants guerriers qui se consacrent \xe0 la cause de Torm : ils d\xe9fendent les lieux saints, d\xe9truisent les ennemis de l'\xc9glise et terrassent des b\xeates mythiques. Torm est le patron des paladins et l'ennemi inflexible de la corruption et du mal.\n" +
                   "\n" +
                   "- D\xe9 de vie : d10.\n" +
                   "- Maniements : toutes les armes courantes et de guerre, armures l\xe9g\xe8res et interm\xe9diaires, et boucliers.\n" +
                   "- Points de comp\xe9tence : 2 + modificateur d'INT.\n" +
                   "\n" +
                   "CONDITIONS REQUISES :\n" +
                   "\n" +
                   "Bonus de base \xe0 l'attaque : +7\n" +
                   "Dons : Arme de pr\xe9dilection avec une arme de corps \xe0 corps.\n" +
                   "Alignement : tout alignement non mauvais\n" +
                   "\n" +
                   "CAPACIT\xc9S :\n" +
                   "\n" +
                   "Niveau\n" +
                   "1 : Imposition des mains - Peut soigner des d\xe9g\xe2ts \xe9gaux au niveau de classe multipli\xe9 par le modificateur de Charisme, inflige des d\xe9g\xe2ts aux morts-vivants\n" +
                   "2 : D\xe9fense sacr\xe9e - +1 \xe0 tous les jets de sauvegarde.\n" +
                   "3 : Ch\xe2timent du mal - Une fois par jour, peut ajouter son bonus de Charisme au jet d'attaque et infliger +1 point de d\xe9g\xe2ts par niveau de Champion et de Paladin.\n" +
                   "4 : D\xe9fense sacr\xe9e - +2 \xe0 tous les jets de sauvegarde.\n" +
                   "5 : Courroux divin - Une fois par jour, +3 \xe0 l'attaque, aux d\xe9g\xe2ts et aux jets de sauvegarde, et r\xe9duction des d\xe9g\xe2ts +1/5, pendant 5 rounds par tranche de 2 points de bonus de Charisme.\n" +
                   "6 : D\xe9fense sacr\xe9e - +3 \xe0 tous les jets de sauvegarde.\n" +
                   "8 : D\xe9fense sacr\xe9e - +4 \xe0 tous les jets de sauvegarde.\n" +
                   "10 : D\xe9fense sacr\xe9e - +5 \xe0 tous les jets de sauvegarde.\n" +
                   "\n" +
                   "Les Champions de Torm re\xe7oivent un don suppl\xe9mentaire tous les deux niveaux.";
        case 111717: // heroic shield
            return "Type de don : classe\n" +
                   "Condition requise : Chevalier dragon pourpre de niveau 1.\n" +
                   "D\xe9tails : vous pouvez aider un alli\xe9 en lui conf\xe9rant un bonus de +4 \xe0 sa classe d'armure, jusqu'\xe0 ce que vous prot\xe9giez quelqu'un d'autre.\n" +
                   "Utilisation : s\xe9lectionn\xe9.";
        case 111713: // purple dragon knight
            return "(CLASSE DE PRESTIGE)\n" +
                   "Les c\xe9l\xe8bres Dragons pourpres du Cormyr sont consid\xe9r\xe9s dans tout Faer\xfbn comme des mod\xe8les de soldats disciplin\xe9s, comp\xe9tents et loyaux. Ils doivent en partie leur r\xe9putation aux actes h\xe9ro\xefques de leurs chefs, les Chevaliers dragons pourpres. Ceux-ci d\xe9veloppent un talent hors du commun pour coordonner et mener des soldats. La plupart sont des guerriers, des r\xf4deurs ou des paladins, mais quelques bardes, pr\xeatres et roublards sont aussi devenus Chevaliers dragons pourpres. Les ensorceleurs et les magiciens rejoignent plut\xf4t les Magiciens de guerre, la brigade d'\xe9lite de lanceurs de sorts combattants du Cormyr, tandis que les barbares sont trop indisciplin\xe9s, et les druides et les moines trop \"sauvages\" au Cormyr, pour embrasser cette carri\xe8re.\n" +
                   "\n" +
                   "- D\xe9 de vie : d10.\n" +
                   "- Maniements : le Chevalier dragon pourpre ne gagne aucun maniement suppl\xe9mentaire.\n" +
                   "- Points de comp\xe9tence : 2 + modificateur d'INT.\n" +
                   "\n" +
                   "CONDITIONS REQUISES :\n" +
                   "\n" +
                   "Alignement : non mauvais et non chaotique.\n" +
                   "Bonus de base \xe0 l'attaque : +4.\n" +
                   "Dons : Combat mont\xe9 (n\xe9cessite \xc9quitation 1).\n" +
                   "Comp\xe9tences : D\xe9tection 2 rangs, Intimidation 1 rang, Perception auditive 2 rangs, Persuasion 1 rang, \xc9quitation 2 rangs.\n" +
                   "\n" +
                   "CAPACIT\xc9S :\n" +
                   "\n" +
                   "Niveau\n" +
                   "1 : Cri de ralliement - Bonus de +1 \xe0 l'attaque pour tous les alli\xe9s dans un rayon de 60 pieds, utilisable trois fois par jour.\n" +
                   "    Bouclier h\xe9ro\xefque - Peut d\xe9fendre un alli\xe9 proche en lui conf\xe9rant un bonus de +4 \xe0 la classe d'armure, jusqu'\xe0 ce qu'un autre soit prot\xe9g\xe9.\n" +
                   "2 : Inspiration vaillante - +2 aux jets de sauvegarde contre les effets mentaux, et +1 \xe0 l'attaque et aux d\xe9g\xe2ts, utilisable une fois par jour.\n" +
                   "3 : Terreur - Comme le sort Terreur, utilisable une fois par jour.\n" +
                   "4 : Inspiration vaillante - Peut d\xe9sormais \xeatre utilis\xe9e deux fois par jour.\n" +
                   "   Serment de courroux - Bonus de +2 \xe0 l'attaque, aux d\xe9g\xe2ts, aux jets de sauvegarde et aux comp\xe9tences contre un seul ennemi.\n" +
                   "5 : Dernier carr\xe9 - +2d10 PV pour un nombre d'alli\xe9s \xe9gal au niveau de Chevalier dragon pourpre + bonus de Charisme, une fois par jour.";
        case 111773: // material item property
            return "Sp\xe9cial :";
    }
    return "";
}
