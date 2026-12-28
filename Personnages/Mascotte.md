# Mascotte : Coucou

> L'oiseau d'une horloge à coucou. Sa maison est sa machine à voyager dans le temps.

![[coucou_poses.png]]

## Identité
- **Caractère** : blasé, pince-sans-rire. Il annonce l'heure depuis des siècles et il en a assez. Il obéit à contrecœur.
- **Muet** : il ne parle jamais. Il répond au narrateur par des gestes.
- **Rôle** : le cobaye que le narrateur envoie dans chaque époque
- **Couleur réservée** : rose vif `#FF3C9E`, jamais dans les décors
- **Tic** : il consulte son cadran quand ça va mal tourner, puis il ferme la porte

## Le voyage
Il regarde l'heure, les aiguilles s'affolent, il rentre, les volets claquent, la maison tourne, il ressort à une autre époque.

## Poses et animations (`coucou.blend`)
`pose_blase`, `pose_surpris`, `pose_parle`, `pose_content`, `pose_inquiet`, `anim_repos`, `anim_voyage`

## Os à animer
`tete`, `bec`, `paupG/D`, `pupG/D`, `aileG/D`, `aigH`, `aigM`, `voletG/D`, `balancier`, `cle`, `patteG/D`, `racine`

## Usure, relief et brillance
Coucou suit les mêmes règles que la [[Bibliothèque 3D]] : usure à trois échelles, normal maps et roughness par matière, sans polygone ajouté.

- **Usure** : bois patiné, peinture du toit écaillée, laiton terni, cadran à peine jauni, plumes nuancées sans changer la teinte du rose. Elle est calée sur la pose de repos : les taches suivent la maison qui tourne, les ailes et la tête.
- **Relief** : fibres du bois, laiton martelé, plumes sur la tête, les ailes et les paupières, écailles sur les pattes
- **Sans relief** : yeux, bec, joues, huppe, cadran, chiffres et aiguilles
- **Brillance** : yeux mouillés, cadran émaillé, laiton astiqué, bec lisse, bois ciré, plumes presque mates. Traces de doigts sur le cadran et le laiton, bois et toit polis aux arêtes. Valeurs : [[Brillance des matières]].
- **Interrupteurs** : cases « Usure des surfaces », « Relief des matières » et « Brillance des matières » dans les propriétés de la scène, communes à Coucou et à la bibliothèque. Si une scène ne les a pas, `usure(False)`, `relief(False)` et `brillance(False)` de `bibliotheque.py` les créent.
- **Occlusion ambiante** : allumée dans `coucou.blend`, visible sous EEVEE. Elle ne suit pas Coucou dans une autre scène : y lancer `occlusion()`. Voir [[Bibliothèque 3D]].
- **Éclairage HDRI** : allumé dans `coucou.blend`, à la place des trois lampes et du monde uni. Le quai se reflète dans ses yeux. Case « Éclairage HDRI » pour comparer. Il ne suit pas Coucou dans une autre scène : y lancer `eclairage()`.
- **Ombres progressives** : allumées dans `coucou.blend`, visibles sous EEVEE. Case « Ombres progressives » pour comparer. Dans une autre scène : `ombres()`, une fois les lampes posées.
- **Reflets de la scène** : allumés dans `coucou.blend`, visibles sous EEVEE. Ses yeux, son bec et son laiton reflètent ce qui les entoure. Pour comparer : Raytracing → Method « Light Probe » et Max Roughness 0, ou `reflets(False)`. Dans une autre scène : `reflets()`, une fois la caméra posée.
- **Lumière traversante** : le bec et la langue laissent entrer un peu de lumière. Case « Lumière traversante ». Le reste est opaque.
- **Étalonnage et flou de mouvement** : allumés dans `coucou.blend`. Dans une autre scène : `flou(.4, sujet=squelette)` garde Coucou net quand il se déplace, puis `etalonnage()`.
- **Particules** : `particules()` lève un peu de poussière sous ses pattes quand il marche sur un sol qui poudre.
- **Textures** : lues dans `Bibliothèque/Textures/` par chemin relatif
- **Réglages** : `Blender/scripts/coucou_matieres.py`, appelé par `coucou.py`
- **Fichiers d'avant** : `Blender/Coucou avant usure et relief/`, `Blender/Coucou avant brillance/`, `Blender/Coucou avant occlusion/`, `Blender/Coucou avant HDRI/`, `Blender/Coucou avant ombres/` et `Blender/Coucou avant reflets/` (à remettre dans `Personnages/` pour qu'il trouve ses textures)
- `coucou.glb` garde les couleurs unies. Les six scènes du Vasa contiennent encore l'ancien Coucou.

## Leçons des versions précédentes (`Archives`)
- Petit villageois (v1, v2) : trop générique.
- Capuche en « ! » (v3) : lisible, mais pas retenue.
- Coucou rouge : trop proche d'Angry Birds, d'où le rose.
