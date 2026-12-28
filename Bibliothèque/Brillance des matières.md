# Brillance des matières

Avant, environ 85 % des matières avaient une roughness de 0,7. Chaque matière a maintenant la sienne, de 0 (miroir) à 1 (mat). Une même couleur peut donc briller différemment : le rouge d'une pomme, d'un drapeau et d'un seau.

Table lue par `Blender/scripts/bibliotheque/brillance_bibliotheque.py` : pour changer une valeur, la changer là-bas, puis relancer la conversion ou `construire.py`. Le nombre après la carte est sa force.

| Matière | Roughness | Justification | Carte de près | Objets |
|---|---|---|---|---|
| Oeil | 0,06 | cornée couverte de larmes : reflet net |  | 65 |
| Verre | 0,06 | surface fondue, sans grain ; la glace du Miroir y ajoute un tain quand la case « Reflets de la scène » est cochée | traces de doigts 0,30 | 14 |
| Eau | 0,07 | miroir liquide, cassé seulement par les rides |  | 7 |
| Vitre | 0,13 | verre plat ancien, un peu ondulé et poussiéreux | traces de doigts 0,28 | 27 |
| Écran | 0,14 | dalle en verre traité, vite marquée par les doigts | traces de doigts 0,34 | 3 |
| Céramique | 0,15 | émail vitrifié au four | traces de doigts 0,26 | 5 |
| Glace | 0,20 | glace mouillée en surface, givrée dessous |  | 1 |
| Poisson | 0,22 | écailles couvertes de mucus |  | 1 |
| Laiton | 0,23 | or et laiton astiqués | traces de doigts 0,26 | 98 |
| Cuir ciré | 0,26 | chaussures cirées et brossées | zones polies 0,18 | 42 |
| Laque | 0,27 | laque et vernis en couches poncées | traces de doigts 0,24 | 13 |
| Marbre | 0,28 | pierre polie, ternie par les pas | usure des pas 0,24 | 1 |
| Muqueuse | 0,30 | bouche et langue humides |  | 46 |
| Acier | 0,31 | acier fourbi, micro-rayures d'affûtage | traces de doigts 0,24 | 20 |
| Corne | 0,34 | bec, sabots, griffes : kératine lisse |  | 16 |
| Fruit | 0,34 | peau cireuse, lustrée |  | 5 |
| Tuile vernissée | 0,34 | émail au plomb, lavé par la pluie |  | 1 |
| Plastique | 0,36 | plastique moulé, brillant doux | traces de doigts 0,22 | 9 |
| Cire | 0,38 | surface grasse, lumière diffusée |  | 4 |
| Tôle peinte | 0,38 | peinture émaillée sur métal | traces de doigts 0,20 | 16 |
| Parquet | 0,40 | bois ciré, lustré dans les passages | usure des pas 0,24 | 2 |
| Bois ciré | 0,42 | meuble encaustiqué, poli aux bords | zones polies 0,20 | 24 |
| Pictogramme | 0,44 | satiné régulier, lisible sous toutes les lumières |  | 26 |
| Cheveux | 0,45 | fibre lisse, légèrement grasse |  | 46 |
| Os | 0,45 | os et ivoire polis | zones polies 0,14 | 4 |
| Bronze | 0,46 | patine oxydée, claire là où on touche | zones polies 0,26 | 5 |
| Cuir | 0,48 | cuir souple tanné, lustré aux plis | zones polies 0,22 | 26 |
| Soie | 0,48 | fils longs et parallèles : reflet satiné |  | 10 |
| Feuillage | 0,50 | cuticule cireuse des feuilles |  | 23 |
| Toile enduite | 0,52 | toile vernie ou caoutchoutée, tendue |  | 5 |
| Peinture | 0,52 | peinture à l'huile sur bois, satinée | zones polies 0,16 | 26 |
| Peau | 0,54 | épiderme mat, léger film gras |  | 52 |
| Bois manié | 0,55 | manche brut poli par la main | zones polies 0,26 | 26 |
| Ardoise | 0,56 | schiste clivé, plans lisses |  | 8 |
| Fromage | 0,56 | pâte grasse, croûte sèche |  | 1 |
| Fer | 0,60 | fer forgé et fonte : calamine, grain noir | zones polies 0,18 | 27 |
| Bois goudronné | 0,62 | bordé imprégné de goudron, embruns | humidité 0,38 | 6 |
| Plumage | 0,64 | barbes serrées, reflet doux |  | 11 |
| Neige | 0,66 | cristaux : brillant diffus |  | 5 |
| Pavé | 0,68 | pierre usée par les pas et les roues | humidité 0,50 | 2 |
| Pétale | 0,68 | épiderme velouté |  | 9 |
| Herbe | 0,70 | brins lisses mais orientés en tous sens |  | 3 |
| Bois brut | 0,76 | bois scié non traité, fibres ouvertes | zones polies 0,20 | 35 |
| Pelage | 0,78 | poils mats, jarre un peu lustrée |  | 14 |
| Pain | 0,80 | croûte sèche et farinée |  | 2 |
| Pont lavé | 0,82 | planches poncées au sable et à l'eau salée |  | 2 |
| Caoutchouc | 0,82 | gomme mate et poussiéreuse |  | 4 |
| Terre cuite | 0,82 | argile cuite poreuse |  | 3 |
| Coton | 0,86 | toile fine, fibres courtes |  | 34 |
| Pierre | 0,86 | pierre taillée poreuse | humidité 0,46 | 26 |
| Velours | 0,88 | poil dressé qui piège la lumière |  | 6 |
| Écorce | 0,90 | liège crevassé |  | 10 |
| Papier | 0,90 | fibres non couchées |  | 10 |
| Roche | 0,90 | cassure brute | humidité 0,48 | 6 |
| Toile | 0,90 | chanvre et lin épais, tissage ouvert |  | 11 |
| Brique | 0,92 | terre cuite granuleuse | humidité 0,42 | 5 |
| Laine | 0,94 | drap foulé, fibres en tous sens |  | 51 |
| Enduit | 0,94 | chaux et sable, très mat |  | 9 |
| Chaume | 0,95 | paille sèche, ombres entre les brins |  | 7 |
| Terre | 0,96 | poudreuse, humide par plaques | humidité 0,55 | 3 |
| Corde | 0,96 | chanvre effiloché |  | 2 |
| Sable | 0,97 | grains secs |  | 2 |
| Suie | 0,98 | creux noirs et carbone : aucun reflet |  | 15 |
| Nuage | 1,00 | vapeur et fumée, pas de surface |  | 6 |

Feu et lumières gardent leur réglage d'origine : ils éclairent, leur roughness ne se voit pas.

## Coucou
| Partie | Matière | Roughness | Carte de près |
|---|---|---|---|
| Yeux | œil | 0,06 | |
| Cadran | céramique (émail) | 0,15 | traces de doigts |
| Laiton : cerclage, balancier, clé | laiton | 0,23 | traces de doigts |
| Chiffres et aiguilles | laque | 0,27 | |
| Langue | muqueuse | 0,30 | |
| Bec | corne | 0,34 | |
| Maison | bois ciré | 0,42 | zones polies |
| Pattes | cuir | 0,48 | |
| Toit et feuilles | peinture | 0,52 | zones polies |
| Plumes | plumage | 0,64 | |

## Les quatre cartes
- `brillance_doigts` : empreintes et traînées, plus mates que la surface. Dessinées 1,6 fois plus grandes que nature, à l'échelle des mains des personnages.
- `brillance_poli` : plages lustrées et rayures fines. Les arêtes et les pièces minces sont plus brillantes.
- `brillance_passage` : sols usés par les pas.
- `brillance_humide` : flaques et plaques mouillées, surtout en bas des objets et sur les faces tournées vers le ciel.

Gris moyen : aucun changement. Clair : plus mat. Foncé : plus brillant.
