# Bibliothèque 3D

Tout est réutilisable dans n'importe quel épisode. La liste illustrée est dans [[Catalogue]].

![[exemple.jpg]]

## Dans Blender, à la main
Préférences > Chemins de fichiers > Bibliothèques de ressources : ajouter ce dossier `Bibliothèque`. Les objets apparaissent ensuite, rangés par catégorie, dans l'explorateur de ressources, et se glissent dans la scène.

## Par script
```python
import sys; sys.path.insert(0, "Bibliothèque")
from bibliotheque import *
m = prendre("Marchand", (0, 0, 0), rz=20)
jouer(m, "Perso_Parle", debut=1, fin=120)
tenir(m, prendre("Tulipe rouge"))
aller(prendre("Paysan"), (-4, 0, 0), (2, 0, 0), 1, 96)
```
`chercher("tulipe")` donne les noms proches. Exemple complet : `Blender/scripts/bibliotheque/exemple_marche_aux_tulipes.py`.

## Règles
- Un adulte mesure environ 1,5 unité. Les objets sont posés au sol et regardent vers -Y.
- Les accessoires sont agrandis pour rester lisibles sur un téléphone.
- Les personnages partagent un squelette : toute animation `Perso_…` va à tous. Même principe pour `Quadrupède_…` et `Oiseau_…`.
- Pas de rose vif : il est réservé à Coucou.
- Les costumes sont simplifiés. Vérifier l'époque et le pays pour chaque épisode.

## Ajouter un objet
L'écrire dans `Blender/scripts/bibliotheque/`, lancer `construire.py` sur ce dossier avec le nom de la catégorie, puis `planches.py`.
