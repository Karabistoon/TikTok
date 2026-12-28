---
type: référence
mis_à_jour: 2026-12-28
---
# Introduction commune

> Trois secondes : il jaillit, il panique, il tombe dans une autre époque.

![[apercu_intro.jpg]]

Le voyage de [[01 - Le Vasa]] (9,2 s) resserré en 3 s, soit 72 images, pour accrocher dès la première image. 24 images par seconde, 1080 × 1920. Scène : `Intro/intro.blend`.

## Texte du narrateur
> Allez, Coucou. **[Lieu]**, **[année]**.

L'année en cours est écrite, jamais dite. Garder un ton vif : le lieu et l'année doivent tenir en 1,8 s environ.

## Déroulé
| Image | Seconde | À l'écran | Voix et sons |
|---|---|---|---|
| 1 | 0 | L'année en cours. Coucou jaillit de ses volets, la caméra recule. | volets, « pop », « Allez, Coucou » |
| 11 | 0,4 | Déjà blasé. | |
| 17 | 0,65 | Panique : les aiguilles s'emballent, la caméra fonce sur lui. | aiguilles |
| 20 | 0,8 | | « Lieu, année » commence |
| 28 | 1,1 | Volets fermés, il décolle : deux tours face à nous (axe Y), les années défilent, flash. | claquement, souffle |
| 56 | 2,3 | Il s'écrase, l'image tressaute, l'année d'arrivée éclate. | choc et timbre, sur la fin de l'année dite |
| 72 | 3 | Volets fermés, nouveau fond. | |

## Préparer l'intro d'un épisode
Depuis la racine du projet :

```
blender -b -P Blender/scripts/intro.py -- episode "Épisodes/02 - La tulipomanie" annee=1637 couleur=C98A3E
```

Résultat : `Scènes/1_intro.blend` dans le dossier de l'épisode, prêt à rendre. Ajouter `rendu` à la fin pour lancer le rendu (`Scènes/1_intro.mp4`, environ 30 s sur le PC de jeu). Relancer la commande remplace le fichier.

| Réglage | Rôle | Sans lui |
|---|---|---|
| `annee` | année de l'événement, de 1 à 9999 | obligatoire |
| `depart` | année affichée au début | l'année en cours |
| `couleur` | fond après le flash : la teinte dominante du premier décor, assez soutenue pour que l'année blanche se lise. Jamais de rose. | bleu `1F86AE` |

À la main : ouvrir `Intro/intro.blend`, puis Propriétés > Scène > Propriétés personnalisées. Les deux années et la couleur s'y changent directement. Enregistrer sous un autre nom.

## Raccord avec la scène suivante
L'intro finit volets fermés, ailes baissées. La première scène de l'épisode commence dans le même état, puis Coucou sort en un quart de seconde, comme dans `2_quai.blend` (`vasa_episode.py`).

## Son
La vidéo rendue contient les bruitages (`Médias/intro.flac`), pas la voix ni la musique. Au montage, poser « Allez, Coucou » à 0,05 s et le lieu à 0,8 s. L'année dite doit finir vers 2,4 s, sur le choc. Une voix un peu plus longue peut déborder sur la première scène.

## Modifier l'intro pour toutes les vidéos
Retoucher `Intro/intro.blend` : les épisodes suivants partent de cette copie.

`intro.py -- construire` refabrique la scène depuis le début et efface ces retouches. Il reprend le studio, la plateforme, le tourbillon et les chiffres de `1_voyage.blend` (épisode 1), et Coucou de `Personnages/coucou.blend`. À relancer si Coucou change.

## À savoir
- Nombre de tours et images clés (panique, volets, décollage, choc) : en tête de `intro.py`. Les bruitages y sont calés : supprimer `Médias/intro.flac` avant de relancer `construire` pour les refaire.
- Le tour est animé sur « Pivot du tour », au milieu de la maison. Le reste du jeu est sur le squelette.
- Pas d'années avant notre ère : le compteur n'écrit que des chiffres.
- Tous les effets de la [[Bibliothèque 3D]] sont allumés, sauf brume et particules, inutiles en studio. Flou de mouvement à 6 sous-pas : avec un seul, le tourbillon se déchire.
- L'épisode 1 garde sa scène `1_voyage.blend`.
