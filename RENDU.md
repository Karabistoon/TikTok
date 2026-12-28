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
