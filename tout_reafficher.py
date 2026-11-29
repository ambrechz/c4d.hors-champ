"""
Tout réafficher (Cinema 4D)

Remet visibles tous les objets masqués par « Masquer hors champ ».
Ne touche pas aux objets que tu as masqués toi-même.
"""
import c4d

MARQUEUR = 1065999  # même valeur que dans masquer_hors_champ.py


def reafficher(obj, doc, compteur):
    while obj:
        bc = obj.GetDataInstance()
        if bc.GetBool(MARQUEUR):
            doc.AddUndo(c4d.UNDOTYPE_CHANGE_SMALL, obj)
            obj[c4d.ID_BASEOBJECT_VISIBILITY_EDITOR] = c4d.OBJECT_UNDEF
            obj[c4d.ID_BASEOBJECT_VISIBILITY_RENDER] = c4d.OBJECT_UNDEF
            bc.RemoveData(MARQUEUR)
            compteur[0] += 1
        reafficher(obj.GetDown(), doc, compteur)
        obj = obj.GetNext()


def main():
    doc = c4d.documents.GetActiveDocument()
    compteur = [0]
    doc.StartUndo()
    reafficher(doc.GetFirstObject(), doc, compteur)
    doc.EndUndo()
    c4d.EventAdd()
    c4d.gui.MessageDialog("{} objet(s) réaffiché(s).".format(compteur[0]))


if __name__ == "__main__":
    main()
