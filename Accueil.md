---
type: projet
statut: en cours
mis_à_jour: 2026-12-28
---
# Accueil

> Raconter des événements historiques vrais mais absurdes, qui parlent encore de nous.

- [[Ligne éditoriale]] · [[Production]] · [[Mascotte]] · [[Bibliothèque 3D]] · [[Introduction]] · [[Idées d'épisodes]]
- Épisodes en cours : [[01 - Le Vasa]] (à relire) · [[02 - La guerre des émeus]] (monté avec la voix de Rudy, à relire)

## Où on en est
- [x] Direction choisie : événements historiques
- [x] Faits du Vasa vérifiés
- [x] Mascotte choisie : Coucou, articulée, avec son animation de voyage
- [x] Script du Vasa validé
- [ ] Valider la nouvelle voix (ElevenLabs « Rudy ») et la musique (« The Builder »)
- [x] Décors, animation, rendu et montage de l'épisode 1 (1 min 34)
- [x] Usure à trois échelles sur les grandes surfaces des six scènes (case à cocher)
- [ ] Valider l'usure des surfaces, puis relancer le rendu de l'épisode 1
- [ ] Regarder l'épisode 1 en entier et noter les retouches
- [ ] Vérifier les conditions de la voix ElevenLabs, ajouter les sous-titres
- [x] Bibliothèque 3D : 309 objets et 23 animations réutilisables
- [x] Usure à trois échelles sur 114 objets de la bibliothèque (même case à cocher)
- [x] Relief des matières (normal maps) sur 205 objets de la bibliothèque, avec sa propre case à cocher
- [x] Même usure et même relief sur Coucou (`coucou.blend`) ; les six scènes du Vasa ont encore l'ancien
- [x] Brillance propre à chaque matière sur 303 objets et sur Coucou, cartes de près sur 165 objets : [[Brillance des matières]]
- [x] Occlusion ambiante (recoins et points de contact), allumée par la bibliothèque et dans `coucou.blend` ; les six scènes du Vasa ne l'ont pas
- [x] Éclairage HDRI du port de Stockholm à 15 h 30 (ambiance, reflets, soleil calé) : `eclairage()` dans la bibliothèque, allumé dans `coucou.blend` ; les six scènes du Vasa ne l'ont pas
- [x] Ombres portées nettes au contact et floues au loin, au bord stable : `ombres()` dans la bibliothèque, allumées dans `coucou.blend` ; les six scènes du Vasa ne les ont pas
- [x] Vrais reflets de la scène sur l'eau, les vitres, les sols lisses et le miroir : `reflets()` dans la bibliothèque, allumés dans `coucou.blend` ; les six scènes du Vasa ne les ont pas
- [x] Amélioration du rendu en 15 étapes, sur la bibliothèque et Coucou (branche `amelioration-rendu`) : arêtes, bruit des vêtements, particules, lumière traversante, brume, flou, étalonnage. Suivi, réglages et temps : [[RENDU]] ; les six scènes du Vasa ne les ont pas
- [x] Introduction commune à toutes les vidéos : `Intro/intro.blend`, 3 s, années et couleur réglables, une commande par épisode. Voir [[Introduction]]
- [ ] Valider l'introduction commune (`Rendus/intro_apercu.mp4`), puis décider si l'épisode 1 l'adopte à la place de `1_voyage.blend`
- [ ] Refaire les vignettes et les planches de la bibliothèque avec l'usure, le relief et la brillance
- [ ] Publier l'épisode 1
- [x] Épisode 2, la guerre des émeus : faits vérifiés, script validé, quinze plans rendus et montés (1 min 08), avec la phrase d'accroche avant l'introduction
- [x] Épisode 2 : voix de Rudy enregistrée, plans et sous-titres calés sur ses mots (`caler_voix.py`)
- [ ] Regarder l'épisode 2 en entier (`Rendus/ep02_emeus.mp4`) et noter les retouches

## Engagement
Cinq épisodes dans ce format avant de changer de direction.
