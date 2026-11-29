# Hors Champ : masquage automatique des objets hors du champ de la caméra (Cinema 4D)

Script Python pour Cinema 4D qui identifie les objets situés hors du champ de la caméra de rendu et les masque, dans le viewport comme au rendu, en un seul clic.

## Contexte

Dans une scène complexe, de nombreux objets ne sont jamais visibles depuis la caméra. Ils alourdissent pourtant l'affichage et le temps de rendu.

La solution manuelle consiste à désactiver ces objets un par un. Cette méthode est longue et source d'oublis. Ce projet vise à automatiser entièrement cette étape.

## Fonctionnalités

- Lecture de la caméra de rendu active.
- Test de chaque objet de la scène.
- Masquage des objets entièrement hors champ (visibilité viewport et rendu désactivée).
- Second script permettant de rétablir l'affichage de tous les objets masqués.

Les caméras, lumières, ciels et sols ne sont pas modifiés. Les objets masqués manuellement par l'utilisateur sont également conservés en l'état.

## Méthode

Le champ de vision d'une caméra en perspective forme une pyramide dont le sommet se situe au niveau de l'objectif.

Pour chaque objet, le script procède en quatre étapes :

1. Calcul de la boîte englobante de l'objet (8 sommets).
2. Conversion de ces sommets dans le repère de la caméra (l'axe `z` pointant vers l'avant).
3. Comparaison de chaque sommet aux quatre plans latéraux de la pyramide (gauche, droite, haut, bas) ainsi qu'au plan de la caméra.
4. Si les 8 sommets se situent du même côté extérieur d'un même plan, l'objet est nécessairement invisible : il est masqué.

Les plans sont définis à partir de l'angle de vue de la caméra. Par exemple, un point `(x, y, z)` se situe au-delà du bord droit si :

```
x > z × tan(angle horizontal / 2)
```

Les objets regroupés dans des Neutres sont testés individuellement.

## Installation

1. Télécharger `masquer_hors_champ.py` et `tout_reafficher.py`.
2. Dans Cinema 4D, ouvrir **Extensions > Gestionnaire de scripts**.
3. Coller le code de chaque fichier, puis l'enregistrer via **Fichier > Enregistrer le script sous…**
4. (Facultatif) Ouvrir le Gestionnaire de commandes (**Maj + F12**) et faire glisser les scripts sur une palette afin de les utiliser comme boutons.

## Utilisation

1. Placer la vue sur la caméra de rendu.
2. Se positionner sur l'image souhaitée.
3. Exécuter **Masquer hors champ**.
4. Pour annuler : exécuter **Tout réafficher**, ou utiliser Annuler (Cmd + Z).

En cas de déplacement de la caméra, il suffit de relancer le script sur la nouvelle image. Les objets précédemment masqués sont d'abord rétablis, puis le calcul est effectué à nouveau.

## Paramètres

Les paramètres se trouvent en tête du fichier `masquer_hors_champ.py` :

| Paramètre | Valeur par défaut | Description |
|---|---|---|
| `MARGE` | `0.02` | Élargit le champ de vision de 2 % afin de conserver les objets situés en bordure du cadre |
| `MASQUER_VIEWPORT` | `True` | Si `False`, les objets sont masqués uniquement au rendu |

## Limites connues

- Le calcul s'applique à **une image donnée**. La mise à jour automatique au cours d'une animation n'est pas encore prise en charge.
- Un objet hors champ peut néanmoins projeter une **ombre** ou apparaître dans un **reflet**. Il est alors recommandé d'augmenter la marge.
- Le test repose sur la boîte englobante et non sur la géométrie exacte. Certains objets proches des angles du cadre peuvent rester affichés bien qu'invisibles. En revanche, un objet visible n'est jamais masqué.
- Le script est conçu pour les caméras en perspective.

## Évolutions envisagées

- Mise à jour automatique du masquage à chaque image d'une animation.
- Statistiques sur le nombre d'objets masqués sur l'ensemble d'une séquence.

## Environnement

macOS, Cinema 4D (interface en français), moteur de rendu Standard.

## Auteure

Ambre Cherif-Zahar, étudiante en Master 1 Économie Appliquée, Université Paris-Est Créteil (UPEC).
