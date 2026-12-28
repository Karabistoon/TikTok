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

## Usure des surfaces
Les grandes surfaces de 114 objets (bâtiments, décors, véhicules, mobilier, nature) portent un bruit à trois échelles : grandes plages, variation moyenne, grain fin. Les tailles sont en mètres et dépendent de l'objet. Les vêtements, pelages et plumages de 63 personnages et animaux en portent une version plus discrète, calée sur la pose de repos : les nuances suivent les bras et les jambes. Accessoires, symboles, nuages, flammes, peau et yeux restent lisses.

- Interrupteur : Propriétés > Scène > Propriétés personnalisées, case « Usure des surfaces ». `prendre()` ajoute la case à la scène. Par script : `usure(False)` ou `usure(True)`.
- Objet glissé à la main dans une scène sans cette case : l'usure est visible. Lancer `usure()` une fois pour avoir la case.
- Deux exemplaires d'un même objet n'ont pas les mêmes taches.
- Sols, murs plats et surface d'eau : le motif est calé sur le monde pour se suivre d'une dalle à l'autre. Si la dalle bouge, il glisse dessus.
- Les vignettes et les planches montrent encore les objets d'avant l'usure, le relief et la brillance.
- Fichiers d'origine : `Blender/Bibliothèque avant usure/`, hors de ce dossier pour ne pas apparaître en double dans l'explorateur de ressources.
- Réglages par matière et par objet : `Blender/scripts/bibliotheque/usure_bibliotheque.py`.

## Relief des matières
205 objets portent des normal maps, sans polygone ajouté : fibres du bois, joints de pierre et de brique, tuiles, chaume, grain de l'enduit et de la pierre, trame des toiles et des vêtements, rivets, feuilles, herbe, rides du sable et de l'eau. Animaux, symboles, peau, cheveux, nuages et flammes restent lisses.

- Interrupteur : case « Relief des matières », au même endroit que celle de l'usure et indépendante d'elle. Par script : `relief(False)` ou `relief(True)`.
- Au loin, le relief baisse quand son détail passe sous 3 pixels et disparaît à 1 pixel. Le réglage suppose l'objectif de la série (30 mm en 1080 x 1920). Après un changement d'objectif ou de format, relancer `relief()` : il se cale sur la caméra active.
- Garder le dossier `Textures/` à côté des fichiers `.blend` : les 18 normal maps et les 4 cartes de brillance y sont lues par chemin relatif. Deux normal maps ne servent qu'à [[Mascotte|Coucou]] : plumes et écailles.
- Même densité partout : 1024 pixels par mètre (256 pour l'eau). Les coordonnées sont dans la couche UV « Relief », en mètres.
- Garder l'interpolation « Linéaire » des textures : « Le plus proche » coupe les mipmaps. Cycles n'en a pas, seule l'atténuation au loin y joue.
- Coût mesuré sur la scène du marché aux tulipes : environ 0,1 à 0,15 s de plus par image. Décocher la case ne rend pas ce temps.
- Fichiers d'avant : `Blender/Bibliothèque avant relief/`.
- Réglages par matière et par objet : `Blender/scripts/bibliotheque/relief_bibliotheque.py`. Dessin des cartes : `relief_textures.py`, même dossier.

## Brillance des matières
303 objets ont une roughness propre à chaque matière. Table complète et raisons : [[Brillance des matières]]. 165 objets vus de près (accessoires, mobilier, décors, personnages, quelques véhicules et rochers) portent en plus une roughness map : traces de doigts, zones polies, usure des pas ou humidité.

- Interrupteur : case « Brillance des matières », indépendante des deux autres. Par script : `brillance(False)` ou `brillance(True)`.
- Les cartes s'effacent au loin comme le relief. Après un changement d'objectif ou de format, relancer `brillance()` ou `relief()`.
- Les reflets dépendent de la lumière : flaques, parquet et empreintes se voient surtout à contre-jour ou face à une fenêtre.
- Les métaux gardent Metallic à 0, et l'humidité ne fonce pas la couleur : seule la roughness a changé.
- Coût mesuré sur la scène du marché aux tulipes : environ 0,08 s de plus par image.
- Fichiers d'avant : `Blender/Bibliothèque avant brillance/`. Les remettre dans `Bibliothèque/` pour les ouvrir, sinon ils ne trouvent pas `Textures/`.
- Réglages : `Blender/scripts/bibliotheque/brillance_bibliotheque.py`. Dessin des cartes : `brillance_textures.py`, même dossier.

## Occlusion ambiante
Ombre douce dans les recoins et sous les objets posés, calculée en espace écran par EEVEE (balayage d'horizon, comme GTAO). Elle n'assombrit que la lumière du monde : le soleil et les lampes ne changent pas.

- C'est un réglage de scène, pas d'objet. `prendre()` l'allume au premier objet posé, sauf si le raytracing de la scène est déjà réglé.
- Interrupteur : case « Raytracing » (lancer de rayons) des propriétés de rendu. Par script : `occlusion(False)` ou `occlusion()`. Une fois coupée, elle le reste.
- Objet glissé à la main dans une scène : lancer `occlusion()` une fois.
- Rayon : 0,30 m, un cinquième d'un personnage. Pour une scène à une autre échelle : `occlusion(rayon=…)`. L'épaisseur suit (2 cm) : à 10 cm, les joints du parquet tournaient au trait noir.
- Méthode « Light Probe » et seuil de rugosité à 0 : sans eux, EEVEE ajoute des reflets d'écran, visibles sur l'eau.
- Lissage intégré au balayage, puis moyenne des 32 échantillons du rendu.
- Coût : 0,02 à 0,03 s par image. Sans effet sous Cycles, qui calcule déjà ces ombres.
- Posés à hauteur 0, ces accessoires flottent vraiment de 1 à 3 cm : Crâne, Poisson, Poulet rôti, Pièce d'or, Médaille, Mégaphone, Parchemin, Journal, Boussole, Clé.
- Fichier d'avant : `Blender/Bibliothèque avant occlusion/`.

## Éclairage HDRI
Une image panoramique du lieu, à l'heure voulue, remplace le monde uni. Elle donne la lumière ambiante et les reflets. Une lampe soleil prend la place et la teinte du soleil de l'image.

```python
eclairage()                                  # le port de Stockholm à 15 h 30, une fois la scène éclairée et enregistrée
eclairage(False)                             # l'ancienne lumière ; eclairage(True) revient à l'image
eclairage("chemin/vers/une_autre.hdr")       # une autre image
```

- Interrupteur : case « Éclairage HDRI » dans les propriétés de la scène. Décochée, le rendu d'avant revient au pixel près.
- `prendre()` ne l'allume pas : le lieu et l'heure dépendent de la scène.
- `tourner=` : degrés, tourne l'image et le soleil ensemble. Sans lui, le soleil garde le côté qu'il avait dans la scène.
- `exposition=` : en diaphragmes. À 0, une surface claire face au soleil arrive juste sous le blanc.
- `soleil=` : 0,5 par défaut. À 1, le contraste réel de l'image, avec des ombres très foncées.
- `fond=True` : montre l'image derrière la scène, floue comme un arrière-plan. Sinon le fond d'avant reste.
- `lampes=("SUN",)` : seuls les soleils sont remplacés. Bougies et lampes d'intérieur restent.
- Le disque du soleil est retiré de l'image, sinon il compterait deux fois.
- Temps de rendu inchangé. Les ombres plus marquées font scintiller les pavés un peu plus quand la caméra bouge (12 à 30 % de plus, sur une valeur faible).
- Appeler `eclairage()` après avoir enregistré la scène : le chemin de l'image reste alors relatif.

**L'image** : `Ciels/port_de_stockholm_15h30.exr`, 2048 × 1024, 2 Mo. Elle est faite avec le ciel physique de Blender et les objets de la bibliothèque, donc sans droits à créditer. C'est une évocation du port, pas une reconstitution.
- Date : 10 août 1628 dans le calendrier suédois d'alors, soit le 20 août du nôtre. Soleil à 28,6° de hauteur, au sud-ouest.
- Heure : une lettre d'un conseiller du roi place le départ entre 15 h et 16 h, par temps calme et vent de sud-ouest ([musée du Vasa, questions fréquentes](https://faq.vasamuseet.se/category/45/article/1312?lang=en)). Une autre page du musée dit « milieu d'après-midi » ([la catastrophe](https://www.vasamuseet.se/en/vasa-history/disaster)). Les deux sources viennent de la même maison.
- Autre heure de jour : `blender -b -P Blender/scripts/bibliotheque/ciels.py -- "Port de Stockholm" 1628-08-20 9`. Dix secondes de calcul.
- Autre lieu : ajouter son décor dans `ciels.py`, ou donner une image toute faite.
- Fichiers d'avant : `Blender/Bibliothèque avant HDRI/`.

## Ombres progressives
Ombres portées nettes au contact et de plus en plus floues avec la distance à l'objet, comme avec PCSS. EEVEE recalcule l'ombre depuis un point différent de la lampe à chacun des 32 échantillons du rendu.

```python
ombres()          # une fois les lampes posées ; à rappeler si on en ajoute
ombres(False)     # les anciennes ombres
```

- Interrupteur : case « Ombres progressives » dans les propriétés de la scène. Décochée, le rendu d'avant revient au pixel près.
- Largeur du flou : c'est la taille de la lampe. Pour un soleil, le réglage « Angle » (4° dans la série) ; pour les autres, le rayon ou la taille.
- Tous les objets de la bibliothèque et Coucou projettent et reçoivent une ombre. `ombres()` l'allume aussi sur les lampes qui n'en avaient pas, et signale les objets réglés pour ne pas en projeter.
- Résolution : EEVEE la répartit déjà selon la taille à l'écran, donc près de la caméra. La limite passe de 1 mm à 0,25 mm, ce qui ne joue qu'en gros plan. La réserve de 512 Mo suffit.
- Sans effet sous Cycles, qui calcule déjà ces ombres. Dans la vue 3D, le réglage est allumé aussi.

| Mesure | Avant | Après | Cycles |
|---|---|---|---|
| Flou à 5 cm du pied | 2,2 cm | 0,9 cm | 0,9 cm |
| Flou à 1 m | 7,5 cm | 6,6 cm | 6,6 cm |
| Flou à 3 m | 17 à 18 cm | 19,6 cm | 19,5 cm |
| Tremblement du bord, caméra en mouvement | 2,4 % | 0,6 % | |
| Lumière qui passe sous les objets (six vues, en cent-millièmes) | 1 365 | 295 | 0 |

- Surflou de 3 : à 0, les ombres larges montrent des bandes ; à 10 (valeur de Blender), le bord tremble deux fois plus.
- Reste : quelques facettes sombres au bord de l'ombre propre d'objets peu détaillés (canon, tonneau, casque), déjà là avant. Le décalage de Blender les réduit mais rouvre des fuites de lumière au contact : il n'est pas utilisé.
- Coût : 0,04 à 0,05 s par image en 1080 px.
- Fichiers d'avant : `Blender/Bibliothèque avant ombres/`.

## Reflets de la scène
L'eau, les vitres, les sols lisses et le miroir reflètent les objets de la scène, plus seulement l'image HDRI.

```python
reflets()          # en dernier, une fois la caméra et le décor posés ; à rappeler s'ils changent
reflets(sondes=1)  # une seule sonde plane au plus (2 par défaut, 0 pour aucune)
reflets(False)     # le rendu d'avant, au pixel près
```

- Partout : reflet tracé à l'écran par EEVEE, en demi-résolution, sur les matières de roughness inférieure à 0,5. Il ne montre que ce qui est déjà dans l'image.
- En plus, une sonde plane sur les surfaces plates les plus lisses (marbre, miroir, verre, vitre, écran, céramique, glace) d'au moins 0,25 m². Elle voit aussi hors cadre. `reflets()` garde les deux qui comptent le plus dans l'image. L'eau et le parquet se contentent de la trace à l'écran : la sonde y éloignait le rendu de Cycles.
- Fresnel : reflet faible de face, fort en vue rasante, celui du verre (IOR 1,5). Mesuré à 4 % de face et 49 % à 82°, pour 4 et 46 % en théorie.
- La normal map déforme le reflet et la roughness le floute, comme sous Cycles.
- Le Miroir a maintenant un tain : sa glace devient un vrai miroir quand la case est cochée. Avant, c'était du verre bleuté.
- Une vitre vue de face ne reflète que 4 % : le changement s'y voit à peine, sous Cycles aussi.
- Interrupteur à la main : case « Reflets de la scène » pour les sondes et le miroir. Blender ne permet pas d'y relier la trace à l'écran : pour la couper aussi, Raytracing → Method « Light Probe » et Max Roughness 0. `reflets(False)` fait tout.
- Quand les reflets sont allumés, la case « Raytracing » coupe à la fois l'occlusion et les reflets. `occlusion(False)` coupe l'occlusion seule.
- Coût en 1080 × 1920 : 0,01 à 0,03 s par image pour la trace, 0,17 à 0,22 s de plus par sonde allumée. Une sonde s'éteint quand sa surface sort du champ ou se présente de dos.
- Écart moyen à Cycles, sur 255 : damier 6,0 → 3,2, parquet 4,6 → 2,9, eau 5,7 → 4,1, miroir 9,6 → 5,2.
- Sans effet sous Cycles, sauf le tain du Miroir.
- Fichiers d'avant : `Blender/Bibliothèque avant reflets/`.

## Arêtes adoucies
Un petit chanfrein sur les arêtes vives de 137 objets, pour qu'elles accrochent la lumière. Largeur : 1,2 % de l'objet, 2 cm au plus.
- Interrupteur : case « Arêtes adoucies », ou `aretes(False)` / `aretes()`.
- Pas sur les personnages, les animaux ni Coucou : leurs arêtes vives sont cachées ou déjà arrondies.
- Réglages en tête de `Blender/scripts/bibliotheque/modeles_bibliotheque.py`.

## Particules
```python
particules()          # quand les objets et les animations sont posés
particules(air=30)    # plus 30 grains de poussière dans la lumière, pour un intérieur
particules(False)
```
- Feu de camp, torche, cheminée, flamme, bombe, volcan : braises et fumée. Elles restent en l'air si la flamme bouge.
- Personnages, animaux et Coucou : un peu de poussière à chaque pied qui se pose. Seulement sur les sols qui poudrent (pavé, terre, sable, herbe, neige…), à la couleur du sol. Rien sur le marbre, le parquet ou un tapis.
- Rien à cuire : tout se déduit du numéro d'image. Une image rendue seule est identique à celle de la suite.
- À rappeler si une animation ou un feu change. Interrupteur : case « Particules ».

## Lumière traversante
La lumière entre dans la peau, les lèvres, le bec, les cornes, la cire, les feuilles, les pétales, les voiles, les tentes et les drapeaux, et en ressort plus loin (subsurface scattering).
- Interrupteur : case « Lumière traversante », ou `translucide(False)` / `translucide()`.
- Les vêtements portés, les sacs et les sols en herbe restent opaques.
- À contre-jour, l'effet est plus discret que sous Cycles.
- Réglages : table `MATIERES` de `Blender/scripts/bibliotheque/translucide_bibliotheque.py`.

## Lumière volumétrique
```python
brume()                # dehors : brume légère qui commence à 6 m de la caméra
brume(depuis=8)        # la repousse derrière un sujet plus loin
brume(rayons=True)     # dedans : rais obliques dans l'axe du soleil
brume(False)
```
À appeler quand la caméra et la lumière sont posées. Interrupteur : case « Lumière volumétrique » ; décochée, elle ne coûte rien.

## Flou de mouvement
```python
flou(.4)               # de 0 (aucun) à 1 ; .5 = cinéma
flou(.4, sujet=r)      # garde r net même s'il traverse le cadre
flou(0)
```
- Un plan fixe sans mouvement rend la même image qu'avant.
- EEVEE ne sait pas épargner un seul objet : avec `sujet`, l'obturateur se referme quand le sujet va vite, et tout le reste devient net aussi.
- Interrupteur : case « Motion Blur » des propriétés de rendu.

## Étalonnage
`etalonnage()` pose un seul nœud, « Étalonnage », juste avant la sortie du compositing : contraste, hautes lumières, chaleur, vignettage, grain. Mettre une valeur à 0 coupe cet effet (hautes lumières : 1).
- Vue « Standard » à garder. AgX ternirait le rose de Coucou.
- Les blancs ne brûlent plus : avant, 14 % de l'image de la salle avait un canal saturé. Le rose de Coucou bouge de 4 niveaux sur 255 au plus.
- Interrupteur : case « Étalonnage », ou `etalonnage(False)`.

## Tout allumer, dans l'ordre
```python
eclairage(fond=True); ombres(); reflets(); particules(); brume(); flou(.4, sujet=r); etalonnage()
```
Les autres effets sont déjà dans les objets. Avec tout, une image de 1080 × 1920 prend 0,6 à 0,95 s. Détail par étape, cadrages et captures : [[RENDU]].

## Ajouter un objet
L'écrire dans `Blender/scripts/bibliotheque/`, lancer `construire.py` sur ce dossier avec le nom de la catégorie, puis `planches.py`.

Pour ajouter ou remplacer quelques objets sans tout reconstruire :

```
blender -b -P Blender/scripts/bibliotheque/ajouter.py -- Bibliothèque "Camion plateau"
```
