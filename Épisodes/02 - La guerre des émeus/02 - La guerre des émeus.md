---
type: épisode
statut: monté avec la voix de Rudy, à relire
---
# 02 - La guerre des émeus

> L'idée en une phrase : on envoie l'armée contre des oiseaux, ça rate, on la renvoie.

**Image forte** : un émeu immobile qui nous fixe, au milieu du blé.

## Structure
1. **Phrase d'accroche** sur l'événement (0 à 5 s)
2. **Introduction** : le voyage de Coucou (5 à 8 s)
3. **Détail de l'événement** (8 à 68 s)

L'accroche passe avant l'introduction commune, à la demande : la scène d'introduction ne vient qu'en deuxième.

## Introduction commune
Allez Coucou, direction l'Australie en 1932.
- Année : 1932
- Couleur du premier décor : ocre du blé mûr, `B9772B`

```
blender -b -P Blender/scripts/intro.py -- episode "Épisodes/02 - La guerre des émeus" annee=1932 couleur=B9772B
```

Commande et réglages : [[Introduction]]

## Script (1 min 08, réactions comprises)

Le narrateur parle, Coucou répond seulement par des gestes. « Début » et « Silence » en secondes, tirés de `minutage.json`.

| Début | Narrateur | Silence | Coucou et image |
|---|---|---|---|
| | **ACCROCHE** | | |
| 0,2 | Un jour, l'Australie a envoyé son armée contre des oiseaux. Les oiseaux ont gagné. | 0,3 | Sans Coucou. Un émeu mâche du blé et nous fixe. Derrière lui, un soldat passe en courant, dans le mauvais sens. |
| | **INTRODUCTION** | | |
| 5,0 | Allez Coucou, direction l'Australie en 1932. | 0,2 | Scène commune, 3 s. |
| | **DÉTAIL** | | |
| 9,4 | Environ vingt mille émeus ravagent les champs de blé. | 1,0 | Il sort de ses volets, seul dans le blé. Une tête d'émeu se lève. Puis dix. Puis tout l'horizon. |
| 14,5 | Les fermiers demandent des mitrailleuses. Le ministre accepte. | 1,0 | La demande s'affiche en bulle, le ministre hoche la tête. Coucou reste bec ouvert, puis se tourne vers nous. |
| 19,3 | Trois soldats. Deux mitrailleuses. Dix mille balles. | 0,8 | Soldats, armes et caisses tombent du ciel sur chaque mot. Il sursaute à chaque choc. |
| 23,3 | Ne t'inquiète pas, Coucou. Ils visent les autres oiseaux. | 1,5 | Il lève une aile, la regarde : c'est une aile. Le canon revient sur lui. Il s'enfonce dans le blé. |
| 27,8 | Premier jour. On tire. Les émeus se dispersent. | 0,9 | Vue large : la troupe s'ouvre en deux et file. Un seul n'a pas bougé : il finit de picorer, puis relève la tête. |
| 31,5 | Deux jours plus tard, embuscade. Mille émeus approchent. La mitrailleuse s'enraye. | 1,3 | Les ailes sur les oreilles, il attend le bruit. Rien. Il ouvre un œil. Un émeu est penché sur la mitrailleuse. |
| 38,0 | On en monte une sur un camion. Les émeus courent plus vite. | 0,6 | Il est secoué dans la cabine. Un émeu double le camion et tourne la tête vers lui. |
| 42,2 | Accélère, Coucou. | 1,7 | Il découvre qu'il est au volant. Il lâche tout. |
| 44,7 | En une semaine : deux mille cinq cents balles, peut-être deux cents émeus. Le ministre rappelle l'armée. | 1,0 | « 2500 », puis « 200 ? » s'affichent. Il s'en va derrière les soldats, valise à l'aile, presque content. |
| 51,0 | Puis il la renvoie. | 1,4 | Il s'arrête net. Il fait demi-tour sans lever la tête. |
| 53,5 | Un mois de plus. Le major annonce presque mille émeus tués. Sur vingt mille. | 1,3 | Le champ au soir, Coucou et deux soldats de dos. Aucun gag, pas de musique. |
| 59,9 | Plus tard, on essaie autre chose. Des clôtures. | 1,4 | Trois pans de grillage se plantent. Il approuve de la tête. |
| 64,0 | Coucou. Tu es du mauvais côté. | 1,8 | Il regarde le grillage. Il regarde les émeus derrière lui. Un volet se ferme, puis l'autre. |

**Fin : 67,8 s, soit 1 min 08.**

### Durée
Consigne : entre 1 min 01 et 1 min 10. Résultat : 67,8 s.
- La prise de Rudy dure 63,9 s, plus lente que l'estimation. Les blancs à l'intérieur des répliques sont raccourcis (0,25 s à une virgule, 0,38 s entre deux phrases) ; la voix n'est pas accélérée.
- Blancs gardés plus longs exprès : avant « Sur vingt mille », « Des clôtures » et « Tu es du mauvais côté ».
- « 1932 » est dit au moment où l'année éclate dans l'introduction.

## Faits vérifiés
| Fait | Sources |
|---|---|
| Émeus poussés par la sécheresse, récoltes de blé écrasées, Australie-Occidentale, 1932 | Hansard (9 et 18 nov.), Harbour Trust |
| Environ 20 000 émeus | Harbour Trust, Australian Geographic, Scientific American |
| Les fermiers demandent des mitrailleuses, le ministre de la Défense accepte | Hansard (9 et 18 nov.), Harbour Trust |
| Trois militaires (un officier, deux hommes) et deux mitrailleuses | Hansard (18 et 22 nov.), Wikipédia |
| 10 000 balles | Harbour Trust, Australian Geographic |
| 2 novembre : premiers tirs, les émeus se dispersent | Australian Geographic, Scientific American |
| Deux jours plus tard, embuscade, environ 1 000 émeus, l'arme s'enraye | Scientific American, Wikipédia ; sans le nombre : Australian Geographic |
| Mitrailleuse sur un camion, trop lent pour les émeus | Australian Geographic, Wikipédia |
| Environ 2 500 balles la première semaine | Scientific American, Australian Geographic |
| Le ministre retire les soldats, puis les renvoie | Hansard (18 nov.), Australian Geographic |
| Second essai jusqu'au 10 décembre, près de 1 000 émeus selon le major | Harbour Trust, Wikipédia (986) |
| Des clôtures se répandent ensuite | Harbour Trust, Wikipédia |

Le Hansard est le compte rendu officiel du Parlement australien : c'est la source la plus proche des faits.

## À surveiller
- **« Peut-être deux cents émeus »** : 50 à 200 selon Australian Geographic, 200 selon l'historien Murray Johnson (cité par Scientific American), jusqu'à 500 selon les fermiers. Garder « peut-être ».
- **« Le major annonce »** : le chiffre vient de lui et il est contesté. Ne pas l'affirmer.
- **« Les oiseaux ont gagné »** : c'est une façon de parler, reprise par le Harbour Trust. Ce n'était pas une guerre officielle. L'expression « emu war » était pourtant déjà employée au Parlement en novembre 1932.
- **« Des clôtures »** : le Harbour Trust y voit la seule défense efficace, Australian Geographic cite plutôt les primes de chasse. Le script dit seulement qu'on a essayé.
- **« L'arme s'enraye »** : une douzaine d'émeus avaient déjà été touchés.
- **Les émeus morts** : aucun à l'image, aucun gag sur le plan du bilan.
- **Le major Meredith** : ne pas le nommer ni lui prêter de paroles.

### Écarté
- La médaille « pour les émeus » : les sources ne s'accordent pas sur qui l'a dit, la phrase est absente des séances de la Chambre consultées, et l'épisode 1 finit déjà sur une médaille.
- Le camion qui arrache une clôture : une seule source.
- Le caméraman venu filmer : amusant, mais trop long.

## Sources
- [Hansard, Chambre des représentants, 8 novembre 1932](https://historichansard.net/hofreps/1932/19321108_reps_13_136/)
- [Hansard, Chambre des représentants, 9 novembre 1932](https://historichansard.net/hofreps/1932/19321109_reps_13_136/)
- [Hansard, Sénat, 18 novembre 1932](https://historichansard.net/senate/1932/19321118_senate_13_137/)
- [Hansard, Chambre des représentants, 22 novembre 1932](https://historichansard.net/hofreps/1932/19321122_reps_13_137/)
- [Harbour Trust, organisme public australien, biographie de Meredith](https://www.harbourtrust.gov.au/discover-and-learn/harbour-history/historical-people-and-landmarks/brigadier-gwynydd-meredith/)
- [Australian Geographic, 2016](https://www.australiangeographic.com.au/nature-wildlife/2016/10/australias-emu-wars/)
- [Scientific American, 2014](https://www.scientificamerican.com/blog/running-ponies/the-great-emu-war-in-which-some-large-flightless-birds-unwittingly-foiled-the-australian-army/), qui cite l'historien Murray Johnson
- [Wikipédia, Emu War](https://en.wikipedia.org/wiki/Emu_War), en complément

Non consultés : l'article de Murray Johnson (*Journal of Australian Studies*, 2006) et les journaux de 1932 (Trove, accès automatique bloqué).

## Plans
Un fichier Blender par plan, dans `Scènes/`.

| Plan | Durée | À l'image |
|---|---|---|
| `0_accroche` | 5,5 s | L'émeu qui nous fixe |
| `1_intro` | 3,0 s | [[Introduction]] commune, inchangée |
| `2_champ` | 5,9 s | Les émeus se lèvent, la caméra recule |
| `3_ministre` | 4,8 s | Bureau du ministre |
| `4_soldats` | 4,0 s | Trois soldats, deux armes, des caisses |
| `5_autres_oiseaux` | 4,5 s | Gros plan sur Coucou |
| `6_premier_jour` | 3,8 s | De dos, derrière les armes |
| `7_embuscade` | 3,9 s | Le point d'eau |
| `8_enrayee` | 2,5 s | De face, derrière les sacs |
| `9_camion` | 4,2 s | La caméra recule devant le camion |
| `10_accelere` | 2,5 s | Coucou au volant |
| `11_semaine` | 4,1 s | Les deux nombres |
| `12_rappel` | 4,8 s | Le départ et le demi-tour |
| `13_soir` | 6,4 s | Le bilan |
| `14_cloture` | 8,0 s | Le grillage |

Ajoutés à la [[Bibliothèque 3D]] : Mitrailleuse 1930, Tas de douilles, Clôture grillagée, Camion plateau (volant à droite, comme en Australie).

## Fabrication
1. `caler_voix.py` cale `minutage.json` sur la prise : début de chaque mot, blancs raccourcis, morceaux à poser. Il resservira aux prochains épisodes.
2. `emeus_minutage.py` en déduit le début de chaque plan.
3. `emeus_episode.py` construit, anime et rend les plans. `coucou_jeu.py` fait jouer Coucou et resservira aux prochains épisodes.
4. `emeus_montage.py` fabrique les bruitages, cale la musique, pose les sous-titres et assemble la vidéo.

```
blender -b --factory-startup -P Blender/scripts/caler_voix.py -- prise=<prise.mp3> mots=<mots.json> minutage=<minutage.json>
blender -b -P Blender/scripts/emeus_episode.py -- 9_camion rendu
blender -b --factory-startup -P Blender/scripts/emeus_montage.py -- musique=<The Builder.mp3> voix=<prise.mp3> sortie=Rendus/ep02_emeus.mp4
```

## Voix
Narrateur : ElevenLabs « Rudy - Storyteller », modèle `eleven_multilingual_v2`, comme l'épisode 1. Prise du 28 décembre 2026, texte vérifié mot à mot par transcription. L'offre gratuite interdit l'usage commercial et demande de créditer « elevenlabs.io » dans le titre.

Fichiers locaux, absents de GitHub : `Voix/02 - La guerre des émeus - Rudy.mp3` et les mots datés, même nom en `.json`.

Pour une nouvelle prise : la transcrire dans ElevenLabs, enregistrer les mots datés, relancer `caler_voix.py`, puis les plans et le montage.

## Musique
« The Builder », Kevin MacLeod, comme l'épisode 1. Elle démarre avec le champ, se coupe quand l'arme s'enraye et sur « Puis il la renvoie », se tait pendant le bilan, et finit sur le dernier volet. Crédit obligatoire, à coller dans la description :

```
"The Builder" Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0 License
http://creativecommons.org/licenses/by/4.0/
```

## Vidéo
![[ep02_emeus.mp4]]

Fichier local (`Rendus/`), absent de GitHub.

## Après publication
- Vues :
- Moment où les gens décrochent :
- À changer :
