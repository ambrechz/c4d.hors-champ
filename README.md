Hors Champ : masquage et désactivation automatique des objets hors du champ de la caméra (Cinema 4D)

Script Python pour Cinema 4D qui identifie les objets situés hors du champ de la caméra de rendu et les masque, dans le viewport comme au rendu, en un seul clic.

Contexte

Dans une scène complexe, de nombreux objets ne sont jamais visibles depuis la caméra. Ils alourdissent pourtant l'affichage et le temps de rendu.

La solution manuelle consiste à désactiver ces objets un par un. Cette méthode est longue et source d'oublis. Ce projet vise à automatiser entièrement cette étape.

Fonctionnalités
Lecture de la caméra de rendu active.
Test de chaque objet de la scène.
Masquage des objets entièrement hors champ (visibilité viewport et rendu désactivée).
Désactivation des générateurs hors champ (primitives, Cloneurs, Subdivision Surface, Extrusion, etc.) : leur géométrie n'est plus calculée, ce qui réduit la consommation de mémoire.
Second script permettant de rétablir l'affichage et l'activation de tous les objets modifiés.

Les caméras, lumières, ciels et sols ne sont pas modifiés. Les objets masqués ou désactivés manuellement par l'utilisateur sont également conservés en l'état.

Méthode

Le champ de vision d'une caméra en perspective forme une pyramide dont le sommet se situe au niveau de l'objectif.

Pour chaque objet, le script procède en quatre étapes :

Calcul de la boîte englobante de l'objet (8 sommets).
Conversion de ces sommets dans le repère de la caméra (l'axe z pointant vers l'avant).
Comparaison de chaque sommet aux quatre plans latéraux de la pyramide (gauche, droite, haut, bas) ainsi qu'au plan de la caméra.
Si les 8 sommets se situent du même côté extérieur d'un même plan, l'objet est nécessairement invisible : il est masqué.

Les plans sont définis à partir de l'angle de vue de la caméra. Par exemple, un point (x, y, z) se situe au-delà du bord droit si :

x > z × tan(angle horizontal / 2)

Les objets regroupés dans des Neutres sont testés individuellement.

Installation
Télécharger masquer_hors_champ.py et tout_reafficher.py.
Dans Cinema 4D, ouvrir Extensions > Gestionnaire de scripts.
Coller le code de chaque fichier, puis l'enregistrer via Fichier > Enregistrer le script sous…
(Facultatif) Ouvrir le Gestionnaire de commandes (Maj + F12) et faire glisser les scripts sur une palette afin de les utiliser comme boutons.
Utilisation
Placer la vue sur la caméra de rendu.
Se positionner sur l'image souhaitée.
Exécuter Masquer hors champ.
Pour annuler : exécuter Tout réafficher, ou utiliser Annuler (Cmd + Z).

En cas de déplacement de la caméra, il suffit de relancer le script sur la nouvelle image. Les objets précédemment masqués sont d'abord rétablis, puis le calcul est effectué à nouveau.

Paramètres

Les paramètres se trouvent en tête du fichier masquer_hors_champ.py :

Paramètre	Valeur par défaut	Description
MARGE	0.02	Élargit le champ de vision de 2 % afin de conserver les objets situés en bordure du cadre
MASQUER_VIEWPORT	True	Si False, les objets sont masqués uniquement au rendu
DESACTIVER	True	Si False, les générateurs sont masqués sans être désactivés
Limites connues
Le calcul s'applique à une image donnée. La mise à jour automatique au cours d'une animation n'est pas encore prise en charge.
Un objet hors champ peut néanmoins projeter une ombre ou apparaître dans un reflet. Il est alors recommandé d'augmenter la marge.
Le test repose sur la boîte englobante et non sur la géométrie exacte. Certains objets proches des angles du cadre peuvent rester affichés bien qu'invisibles. En revanche, un objet visible n'est jamais masqué.
Les objets polygonaux ne possèdent pas d'option d'activation : ils sont masqués, mais leur géométrie reste chargée en mémoire.
Un générateur hors champ utilisé comme source par un autre objet (par exemple l'objet de référence d'un Cloneur en mode Objet) sera désactivé, ce qui peut modifier le résultat. Dans ce cas, passer DESACTIVER à False.
Le script est conçu pour les caméras en perspective.
Évolutions envisagées
Mise à jour automatique du masquage à chaque image d'une animation.
Statistiques sur le nombre d'objets masqués sur l'ensemble d'une séquence.
Environnement

macOS, Cinema 4D (interface en français), moteur de rendu Standard.

Auteure

Ambre Cherif-Zahar, étudiante en Master 1 Économie Appliquée, Université Paris-Est Créteil (UPEC).
