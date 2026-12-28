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
| Étape | Statut | Réglages | Temps quai / salle / portrait | Problèmes |
|---|---|---|---|---|
| 0. Audit | fait | cadrages, budget | 0,63 / 0,71 / 0,47 s | aucun |
| 1. Modèles | fait | case « Arêtes adoucies », `aretes()` : chanfrein de 1,2 % de l'objet, 2 cm au plus, arêtes de plus de 70° (`modeles_bibliotheque.py`) | 0,67 / 0,72 / 0,53 s | effet discret ; voir la liste ci-dessous |
| 2. Bruit | fait | case « Usure des surfaces », `usure()`. Trois échelles déjà posées sur 114 grands objets et Coucou ; ajoutées ici aux vêtements, pelages et plumages de 63 personnages et animaux (table `TENUES` de `usure_bibliotheque.py`) | 0,66 / 0,75 / 0,53 s | premier essai : tablier découpé en escalier, corrigé par une nuance commune par couleur |
| 3. Relief | déjà en place, revérifié | case « Relief des matières », `relief()` : normal maps par matière sur 205 objets et Coucou, effacées au loin | compris ci-dessus | discret à 7 m, net sur la cheminée, les briques et les plumes ; c'est voulu, contre le scintillement |
| 4. Rugosité | déjà en place, revérifié | case « Brillance des matières », `brillance()` : 60 matières de 0,06 à 0,95, cartes d'usure et d'humidité de près. Table : [[Brillance des matières]] | étapes 2 à 8 ensemble : +0,09 / +0,25 / +0,10 s | aucun |
| 5. Occlusion ambiante | déjà en place, revérifié | `occlusion()` : rayon 30 cm, demi-résolution, débruitée. Case « Raytracing » de Blender | +0,02 à 0,03 s | aucun contour noir ; les pieds et le tonneau tiennent au sol |
| 6. Éclairage | fait | case « Éclairage HDRI », `eclairage()` : port de Stockholm, 15 h 30, soleil calé dessus. Nouveau dans les cadrages : `fond=True` montre le port derrière la scène, à la place du gris uni | 0 s | le port est un peu flou en fond (image de 2048 px) : il passe pour un flou de profondeur |
| 7. Ombres | déjà en place, revérifié | case « Ombres progressives », `ombres()` : flou de 1 cm au contact à 20 cm à 3 m | +0,04 s | aucun |
| 8. Reflets | déjà en place, revérifié | `reflets()` : trace à l'écran en demi-résolution, deux sondes planes au plus (marbre, miroir, vitres) | +0,02 s, et +0,2 s par sonde (salle) | rien à signaler sur les trois cadrages |
| 9. Particules | fait | case « Particules », `particules(air=30)` : braises et fumée des feux, poussière à la couleur du sol sous chaque pied qui se pose (personnages, animaux, Coucou), grains dans l'air en intérieur. Tables `FEUX` et `POUDREUX` | 0,71 / 0,84 / 0,53 s | premiers essais : grains trop durs, fumée en boules, braises jaunes ; corrigés. Portrait : aucune source, donc aucune particule |
| 10. Lumière traversante | fait | case « Lumière traversante », `translucide()` : peau, lèvres, bec et cornes, cire, feuilles, pétales, voiles, tentes, drapeaux, plus le bec et la langue de Coucou. Table `MATIERES` de `translucide_bibliotheque.py` | 0,75 / 0,88 / 0,52 s | premiers réglages invisibles, doublés. À contre-jour, plus discret que Cycles, avec un grain très fin sur les pétales |
| 11. Lumière volumétrique | fait | case « Lumière volumétrique », `brume()` : dehors, brume qui ne commence qu'à 8 m, donc derrière le sujet ; dedans, `brume(rayons=True)` : rais obliques dans l'axe du soleil | 0,80 / 0,88 / 0,56 s | trois essais pour que les rais se lisent. Première version à 1,006 s dans la salle, allégée sans différence visible |
| 12. Flou de mouvement | fait | `flou(.4, sujet=r)` : de 0 (aucun) à 1. Case « Motion Blur » de Blender. Avec `sujet`, l'obturateur se referme image par image pour que le sujet ne file jamais de plus de 3 pixels | 0,82 / 0,89 / 0,53 s | EEVEE ne sait pas épargner un seul objet : quand le sujet traverse vite, tout le reste est net aussi |
| 13. Étalonnage | fait | case « Étalonnage », `etalonnage()` ; tout se règle sur un seul nœud du compositing : contraste .1, hautes lumières .80, chaleur .5, vignettage .18, grain .05 | 0,87 / 0,97 / 0,60 s | vue « Standard » gardée. Plus aucun canal saturé (14 % de l'image avant dans la salle) ; le rose de Coucou bouge de 5 niveaux au plus. Corrigés : flammes qui rosissaient, grain d'abord invisible puis figé |

## Ce qui manque aux modèles (étape 1)
- **Aucun modèle téléchargé.** Les 305 objets forment déjà une famille cohérente, sans forme provisoire. Des modèles réalistes tout faits jureraient avec Coucou.
- **Corrigé** : normales retournées sur 5 objets, faces nulles sur 3, vide visible entre les lames du parquet et les dalles du damier, 10 accessoires qui flottaient de 1 à 3 cm. Ces corrections ne dépendent pas de la case.
- **Arêtes adoucies** sur 137 objets. Pas sur les personnages, les animaux ni Coucou : leurs arêtes vives sont cachées ou déjà arrondies.
- **À refaire un jour, si un gros plan le demande** : contours à facettes visibles du Tambour, du Panier de pommes, de la Grande porte et de l'Arche ; coudes du Cactus ; anneaux du Dirigeable.
