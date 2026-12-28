---
type: suivi
mis_à_jour: 2026-12-28
---
# Rendu

Suivi de l'amélioration visuelle, étape par étape, sur la branche Git `amelioration-rendu`. Une étape = un commit. En cas d'interruption, reprendre à la première étape non terminée du tableau.

## Cadre
La demande laissait des champs vides. Valeurs retenues d'après les notes du projet :

| Champ | Retenu |
|---|---|
| Projet | série TikTok en 3D : événements historiques vrais mais absurdes, avec Coucou |
| Outil | Blender 5.3, moteur EEVEE, 32 échantillons |
| Cible | la [[Bibliothèque 3D]] (305 objets) et Coucou. Pas les six scènes du Vasa. |
| Style | stylisé, jouet en matières réelles. Ambiance : port de Stockholm, 15 h 30, ciel dégagé |
| Performance | Blender calcule des images fixes : pas de FPS en direct. Budget : **1 s par image** en 1080 × 1920 sur la RX 9070 XT, soit 1 image par seconde et 36 min pour un épisode de 90 s |

## Cadrages de référence
`Blender/scripts/bibliotheque/cadrages.py` monte trois scènes toujours identiques et rend l'image 30. `etape=N` allume les effets jusqu'à l'étape N, `sans=` en coupe.

| Vue | Ce qu'elle montre | Objets | Triangles | Matières | Temps au départ |
|---|---|---|---|---|---|
| quai | dehors, eau, lointain, marin qui marche, mouette | 102 | 564 000 | 103 | 0,63 s |
| salle | dedans, sol poli, bougies, cheminée, tissus | 27 | 148 000 | 70 | 0,71 s |
| portrait | de près : peau, feuilles, cire, plumes, parquet | 19 | 138 000 | 50 | 0,47 s |

Caméra : 30 mm, champ vertical de 44°, à 4 à 8 m du sujet, fixe. Captures dans `Rendus/Cadrages/` (hors Git) : `NN_vue.png` = l'image à la fin de l'étape NN.

## Audit (étape 0)
- **Objets** : 305 dans la bibliothèque, plus Coucou. 1,2 million de triangles en tout ; le plus lourd est le Vasa (73 000). Un personnage pèse 6 000 à 10 000 triangles, Coucou 41 000.
- **Matières** : toutes en Principled, une roughness par matière réelle, aucune métallique. Rose `#FF3C9E` réservé à Coucou.
- **Lumières** : aucune dans la bibliothèque. Chaque scène a un soleil (3,6) calé sur l'image HDRI du port.
- **Échelle** : 1 unité = 1 m, toutes les échelles d'objet à 1. Adultes de 1,44 à 1,98 m. Accessoires volontairement grossis (clé de 64 cm, tulipe de 75 cm) pour rester lisibles sur un téléphone.
- **Géométrie** : 16 pièces aux normales retournées (Armoire, Chaise, Tribune du juge, Trône, Dirigeable), 14 faces nulles, arêtes vives surtout sur les véhicules, les cerclages et les bâtiments.
- **Défauts vus sur les captures** : un trait clair entre les dalles du parquet ; dix accessoires flottent de 1 à 3 cm.

## Étapes
| Étape | Statut | Réglages | Coût quai / salle / portrait (s par image) | Problèmes |
|---|---|---|---|---|
| 0. Audit | fait | cadrages, budget | 0,63 / 0,71 / 0,47 avec les effets déjà en place | aucun |
| 1. Modèles | fait | case « Arêtes adoucies », `aretes()` : chanfrein de 1,2 % de l'objet, 2 cm au plus, arêtes de plus de 70° (`modeles_bibliotheque.py`) | 0 / +0,01 / 0 | effet discret ; voir la liste ci-dessous |
| 2. Bruit | fait | case « Usure des surfaces », `usure()`. Trois échelles déjà posées sur 114 grands objets et Coucou ; ajoutées ici aux vêtements, pelages et plumages de 63 personnages et animaux (table `TENUES` de `usure_bibliotheque.py`) | 0 / +0,01 / 0 | premier essai : tablier découpé en escalier, corrigé par une nuance commune par couleur |
| 3. Relief | déjà en place, revérifié | case « Relief des matières », `relief()` : normal maps par matière sur 205 objets et Coucou, effacées au loin | 0 / 0 / 0 | discret à 7 m, net sur la cheminée, les briques et les plumes ; c'est voulu, contre le scintillement |
| 4. Rugosité | déjà en place, revérifié | case « Brillance des matières », `brillance()` : 60 matières de 0,06 à 0,95, cartes d'usure et d'humidité de près. Table : [[Brillance des matières]] | 0 / 0 / 0 | aucun |
| 5. Occlusion ambiante | déjà en place, revérifié | `occlusion()` : rayon 30 cm, demi-résolution, débruitée. Case « Raytracing » de Blender | 0 / +0,02 / +0,02 | aucun contour noir ; les pieds et le tonneau tiennent au sol |
| 6. Éclairage | fait | case « Éclairage HDRI », `eclairage()` : port de Stockholm, 15 h 30, soleil calé dessus. Nouveau dans les cadrages : `fond=True` montre le port derrière la scène, à la place du gris uni | +0,03 / 0 / +0,01 | le port est un peu flou en fond (image de 2048 px) : il passe pour un flou de profondeur |
| 7. Ombres | déjà en place, revérifié | case « Ombres progressives », `ombres()` : flou de 1 cm au contact à 20 cm à 3 m | +0,04 / +0,02 / +0,04 | aucun |
| 8. Reflets | déjà en place, revérifié | `reflets()` : trace à l'écran en demi-résolution, deux sondes planes au plus (marbre, miroir, vitres) | +0,03 / +0,25 / +0,02 | rien à signaler sur les trois cadrages |
| 9. Particules | fait | case « Particules », `particules(air=30)` : braises et fumée des feux, poussière à la couleur du sol sous chaque pied qui se pose (personnages, animaux, Coucou), grains dans l'air en intérieur. Tables `FEUX` et `POUDREUX` | +0,07 / +0,08 / 0 | premiers essais : grains trop durs, fumée en boules, braises jaunes ; corrigés. Portrait : aucune source, donc aucune particule |
| 10. Lumière traversante | fait | case « Lumière traversante », `translucide()` : peau, lèvres, bec et cornes, cire, feuilles, pétales, voiles, tentes, drapeaux, plus le bec et la langue de Coucou. Table `MATIERES` de `translucide_bibliotheque.py` | +0,01 / +0,02 / 0 | premiers réglages invisibles, doublés. À contre-jour, plus discret que Cycles, avec un grain très fin sur les pétales |
| 11. Lumière volumétrique | fait | case « Lumière volumétrique », `brume()` : dehors, brume qui ne commence qu'à 8 m, donc derrière le sujet ; dedans, `brume(rayons=True)` : rais obliques dans l'axe du soleil | +0,03 / +0,01 / +0,03 | trois essais pour que les rais se lisent. Première version à 1,006 s dans la salle, allégée sans différence visible |
| 12. Flou de mouvement | fait | `flou(.4, sujet=r)` : de 0 (aucun) à 1. Case « Motion Blur » de Blender. Avec `sujet`, l'obturateur se referme image par image pour que le sujet ne file jamais de plus de 3 pixels | 0 / 0 / 0 | EEVEE ne sait pas épargner un seul objet : quand le sujet traverse vite, tout le reste est net aussi |
| 13. Étalonnage | fait | case « Étalonnage », `etalonnage()` ; tout se règle sur un seul nœud du compositing : contraste, hautes lumières, chaleur, vignettage, grain | +0,02 / +0,03 / +0,02 | vue « Standard » gardée. Plus aucun canal saturé (14 % de l'image avant dans la salle) ; le rose de Coucou bouge de 4 niveaux sur 255 au plus. Corrigés : flammes qui rosissaient, grain d'abord invisible puis figé. Formule revue à l'étape 14 ; les captures `13_*` montrent la première version |
| 14. Bilan | fait | rééquilibrage : contraste .10 → .15, vignettage .18 → .15, chaleur .5 → .4, brume moins dense d'un quart, plus de grains de poussière collés à la caméra. Étalonnage revu : il écrasait les tons clairs et effaçait l'usure des murs blancs | total : 0,84 / 0,95 / 0,57 s | la salle est à 5 % de la cible. Une sonde plane coûte 0,1 à 0,2 s : `reflets(sondes=1)` si une scène dépasse |

Coûts mesurés à la suite, dans une même série : médiane de 5 rendus en 1080 × 1920. En dessous de 0,012 s, l'écart se confond avec le bruit de mesure et compte pour 0. Sans aucun effet : 0,58 / 0,51 / 0,43 s par image. Avec tout, après le bilan : 0,84 / 0,95 / 0,57 s, soit 1,2 / 1,0 / 1,7 image par seconde.

Extraits animés : `Rendus/Cadrages/14_quai.mp4` et `14_salle.mp4`.

## Ce qui manque aux modèles (étape 1)
- **Aucun modèle téléchargé.** Les 305 objets forment déjà une famille cohérente, sans forme provisoire. Des modèles réalistes tout faits jureraient avec Coucou.
- **Corrigé** : normales retournées sur 5 objets, faces nulles sur 3, vide visible entre les lames du parquet et les dalles du damier, 10 accessoires qui flottaient de 1 à 3 cm. Ces corrections ne dépendent pas de la case.
- **Arêtes adoucies** sur 137 objets. Pas sur les personnages, les animaux ni Coucou : leurs arêtes vives sont cachées ou déjà arrondies.
- **À refaire un jour, si un gros plan le demande** : contours à facettes visibles du Tambour, du Panier de pommes, de la Grande porte et de l'Arche ; coudes du Cactus ; anneaux du Dirigeable.
