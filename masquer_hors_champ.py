"""
Masquer hors champ (Cinema 4D)

Masque les objets qui ne sont pas dans le champ de la caméra de rendu,
sur l'image actuelle (points de visibilité viewport + rendu en rouge).
Les générateurs hors champ (primitives, Cloneurs, Subdivision Surface,
Extrusion...) sont en plus désactivés (croix rouge) : leur géométrie
n'est plus calculée, ce qui libère de la mémoire.

Relancer le script sur une autre image : il rétablit d'abord ce qu'il
avait modifié, puis recalcule.
"""
import math
import c4d

# --- Réglages -------------------------------------------------------------
# Marge autour du champ de vision (0.02 = 2 %). Utile pour garder les objets
# juste hors champ dont on voit l'ombre ou le reflet.
MARGE = 0.02

# True : masque aussi dans le viewport. False : seulement au rendu.
MASQUER_VIEWPORT = True

# True : désactive aussi les générateurs hors champ (gain de mémoire).
DESACTIVER = True

# Identifiants pour retrouver les objets modifiés par ce script.
# (Mêmes valeurs dans les deux scripts.)
MARQUEUR = 1065999            # objet masqué par le script
MARQUEUR_DESACTIVE = 1066000  # générateur désactivé par le script

# Objets qu'on ne touche jamais.
IGNORES = (c4d.Ocamera, c4d.Olight, c4d.Osky, c4d.Ofloor,
           c4d.Oenvironment, c4d.Obackground, c4d.Oforeground)
# ---------------------------------------------------------------------------


def est_generateur(obj):
    """True si l'objet a une case Activer (croix verte / rouge)."""
    return bool(obj.GetInfo() & c4d.OBJECT_GENERATOR)


def coins_boite(obj):
    """Les 8 coins de la boîte englobante de l'objet, en coordonnées monde."""
    centre = obj.GetMp()   # centre de la boîte (repère de l'objet)
    r = obj.GetRad()       # demi-taille de la boîte
    mg = obj.GetMg()       # matrice globale (position, rotation, échelle)
    coins = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                local = centre + c4d.Vector(sx * r.x, sy * r.y, sz * r.z)
                coins.append(mg * local)
    return coins


def est_dans_le_champ(obj, cam_inv, tx, ty):
    """True si la boîte de l'objet peut toucher le champ de vision.

    On passe les 8 coins dans le repère de la caméra (z = vers l'avant).
    Le champ de vision est une pyramide limitée par 4 plans + l'avant.
    Si les 8 coins sont tous du mauvais côté d'un même plan,
    l'objet est forcément hors champ.
    """
    r = obj.GetRad()
    if r.x == 0 and r.y == 0 and r.z == 0:
        return True  # taille inconnue : par prudence on ne touche pas

    pts = [cam_inv * p for p in coins_boite(obj)]

    if all(p.z <= 0 for p in pts):
        return False                          # derrière la caméra
    if all(p.x > p.z * tx for p in pts):
        return False                          # trop à droite
    if all(p.x < -p.z * tx for p in pts):
        return False                          # trop à gauche
    if all(p.y > p.z * ty for p in pts):
        return False                          # trop haut
    if all(p.y < -p.z * ty for p in pts):
        return False                          # trop bas
    return True


def retablir(obj, doc):
    """Réaffiche et réactive tout ce que ce script avait modifié."""
    while obj:
        bc = obj.GetDataInstance()
        if bc.GetBool(MARQUEUR) or bc.GetBool(MARQUEUR_DESACTIVE):
            doc.AddUndo(c4d.UNDOTYPE_CHANGE_SMALL, obj)
            if bc.GetBool(MARQUEUR):
                obj[c4d.ID_BASEOBJECT_VISIBILITY_EDITOR] = c4d.OBJECT_UNDEF
                obj[c4d.ID_BASEOBJECT_VISIBILITY_RENDER] = c4d.OBJECT_UNDEF
                bc.RemoveData(MARQUEUR)
            if bc.GetBool(MARQUEUR_DESACTIVE):
                obj[c4d.ID_BASEOBJECT_GENERATOR_FLAG] = True
                bc.RemoveData(MARQUEUR_DESACTIVE)
        retablir(obj.GetDown(), doc)
        obj = obj.GetNext()


def traiter(obj, doc, compteur):
    """Masque un objet hors champ, et le désactive si c'est un générateur."""
    doc.AddUndo(c4d.UNDOTYPE_CHANGE_SMALL, obj)
    bc = obj.GetDataInstance()

    if MASQUER_VIEWPORT:
        obj[c4d.ID_BASEOBJECT_VISIBILITY_EDITOR] = c4d.OBJECT_OFF
    obj[c4d.ID_BASEOBJECT_VISIBILITY_RENDER] = c4d.OBJECT_OFF
    bc.SetBool(MARQUEUR, True)
    compteur["masques"] += 1

    # On ne désactive que les générateurs encore actifs
    # (ceux que tu as désactivés toi-même ne sont pas touchés).
    if DESACTIVER and est_generateur(obj) and obj[c4d.ID_BASEOBJECT_GENERATOR_FLAG]:
        obj[c4d.ID_BASEOBJECT_GENERATOR_FLAG] = False
        bc.SetBool(MARQUEUR_DESACTIVE, True)
        compteur["desactives"] += 1


def parcourir(obj, cam_inv, tx, ty, doc, compteur):
    """Passe sur tous les objets. Les Neutres (groupes) sont ouverts,
    les autres objets sont testés en bloc (avec leurs enfants)."""
    while obj:
        t = obj.GetType()
        if t == c4d.Onull:
            parcourir(obj.GetDown(), cam_inv, tx, ty, doc, compteur)
        elif t not in IGNORES:
            deja_masque = obj[c4d.ID_BASEOBJECT_VISIBILITY_RENDER] == c4d.OBJECT_OFF
            if not deja_masque and not est_dans_le_champ(obj, cam_inv, tx, ty):
                traiter(obj, doc, compteur)
        obj = obj.GetNext()


def main():
    doc = c4d.documents.GetActiveDocument()
    bd = doc.GetRenderBaseDraw()  # la vue utilisée pour le rendu
    if bd is None:
        c4d.gui.MessageDialog("Aucune vue de rendu trouvée.")
        return

    cam = bd.GetSceneCamera(doc)
    if cam is None or cam.GetType() != c4d.Ocamera:
        c4d.gui.MessageDialog("Active ta caméra de rendu dans la vue, puis relance.")
        return

    # Demi-angles du champ de vision (en radians), avec la marge
    fov_h = cam[c4d.CAMERAOBJECT_FOV]
    fov_v = cam[c4d.CAMERAOBJECT_FOV_VERTICAL]
    tx = math.tan(fov_h / 2.0) * (1.0 + MARGE)
    ty = math.tan(fov_v / 2.0) * (1.0 + MARGE)

    cam_inv = ~cam.GetMg()  # passe du repère monde au repère caméra

    doc.StartUndo()
    retablir(doc.GetFirstObject(), doc)
    # Recalcule la scène : les générateurs réactivés retrouvent leur taille
    doc.ExecutePasses(None, True, True, True, c4d.BUILDFLAGS_NONE)

    compteur = {"masques": 0, "desactives": 0}
    parcourir(doc.GetFirstObject(), cam_inv, tx, ty, doc, compteur)
    doc.EndUndo()
    c4d.EventAdd()

    c4d.gui.MessageDialog(
        "{} objet(s) hors champ masqué(s), dont {} générateur(s) désactivé(s)."
        .format(compteur["masques"], compteur["desactives"]))


if __name__ == "__main__":
    main()
