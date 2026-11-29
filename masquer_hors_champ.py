"""
Masquer hors champ (Cinema 4D)

Masque les objets qui ne sont pas dans le champ de la caméra de rendu,
sur l'image actuelle. Les objets masqués ont leurs deux points
de visibilité (viewport + rendu) en rouge.

Relancer le script sur une autre image : il réaffiche d'abord ce qu'il
avait masqué, puis recalcule.
"""
import math
import c4d

# --- Réglages -------------------------------------------------------------
# Marge autour du champ de vision (0.02 = 2 %). Utile pour garder les objets
# juste hors champ dont on voit l'ombre ou le reflet.
MARGE = 0.02

# True : masque aussi dans le viewport. False : seulement au rendu.
MASQUER_VIEWPORT = True

# Identifiant pour retrouver les objets masqués par ce script.
# (Même valeur dans les deux scripts.)
MARQUEUR = 1065999

# Objets qu'on ne touche jamais.
IGNORES = (c4d.Ocamera, c4d.Olight, c4d.Osky, c4d.Ofloor,
           c4d.Oenvironment, c4d.Obackground, c4d.Oforeground)
# ---------------------------------------------------------------------------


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
        return True  # taille inconnue : par prudence on ne masque pas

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


def reafficher(obj, doc):
    """Réaffiche tous les objets masqués par ce script."""
    while obj:
        bc = obj.GetDataInstance()
        if bc.GetBool(MARQUEUR):
            doc.AddUndo(c4d.UNDOTYPE_CHANGE_SMALL, obj)
            obj[c4d.ID_BASEOBJECT_VISIBILITY_EDITOR] = c4d.OBJECT_UNDEF
            obj[c4d.ID_BASEOBJECT_VISIBILITY_RENDER] = c4d.OBJECT_UNDEF
            bc.RemoveData(MARQUEUR)
        reafficher(obj.GetDown(), doc)
        obj = obj.GetNext()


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
                doc.AddUndo(c4d.UNDOTYPE_CHANGE_SMALL, obj)
                if MASQUER_VIEWPORT:
                    obj[c4d.ID_BASEOBJECT_VISIBILITY_EDITOR] = c4d.OBJECT_OFF
                obj[c4d.ID_BASEOBJECT_VISIBILITY_RENDER] = c4d.OBJECT_OFF
                obj.GetDataInstance().SetBool(MARQUEUR, True)
                compteur[0] += 1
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
    reafficher(doc.GetFirstObject(), doc)
    doc.ExecutePasses(None, True, True, True, c4d.BUILDFLAGS_NONE)  # remet la scène à jour

    compteur = [0]
    parcourir(doc.GetFirstObject(), cam_inv, tx, ty, doc, compteur)
    doc.EndUndo()
    c4d.EventAdd()

    c4d.gui.MessageDialog("{} objet(s) hors champ masqué(s).".format(compteur[0]))


if __name__ == "__main__":
    main()
