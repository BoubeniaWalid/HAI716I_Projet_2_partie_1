# Journal de bord - Projet 2, partie 2

Sujet B : le jeu du tee-shirt.

## Protocole

- Taille de la population : 100 agents.
- Nombre maximal de tours : 1 000 par simulation.
- Nombre de graines : 1 000, de 42 à 1 041 inclus.
- Longueur de mémoire : toute l'expérience depuis le début de la simulation.
- Nombre de types : 2, distribués en alternance selon l'identifiant de l'agent.
- Récompense : +1 si les couleurs des deux agents sont identiques, -1 sinon.
- En cas d'égalité, chaque règle conserve la couleur actuelle.
- Les observations et les succès sont partagés uniquement entre agents du même
  type pour les deux règles concernées.
- Exploration décroissante : probabilité initiale 0,2, décroissance linéaire
  jusqu'à zéro après 50 tours.
- Si la population est impaire, l'agent non apparié ne reçoit pas d'observation
  ce tour, mais applique sa règle à partir de sa mémoire.

## Règles de mise à jour

- **Majorité simple** : choisir la couleur des partenaires rencontrés le plus
  souvent. En cas d'égalité, conserver la couleur actuelle.
- **Récompense cumulée** : choisir la couleur portée qui a obtenu le meilleur
  total de récompenses. En cas d'égalité, conserver la couleur actuelle.
- **Majorité par type** : choisir la couleur la plus souvent observée par les
  membres du même type.
- **Communication sur succès** : au sein du même type, partager les couleurs
  des rencontres réussies et choisir celle signalée le plus souvent.
- **Gagnant reste, perdant change** : conserver sa couleur après un succès et
  changer de couleur après un échec.
- **Majorité avec exploration décroissante** : suivre la majorité simple, sauf
  avec une probabilité d'exploration qui baisse de 0,2 à zéro en 50 tours.

## Prédictions

Les règles sont symétriques entre rouge et bleu ; aucune couleur ne devrait donc
être avantagée systématiquement. Les résultats devraient se répartir autour de
la moitié rouge et de la moitié bleue sur un grand nombre de graines. Les règles
locales par type pourraient produire plusieurs conventions qui ne convergent
pas vers une couleur globale unique.

Pour gagnant reste/perdant change, chaque paire assortie garde ses couleurs et
chaque paire non assortie échange une couleur rouge contre une bleue ; le nombre
de chaque couleur devrait donc rester constant. Pour la majorité avec
exploration, l'exploration devrait parfois accélérer un changement de convention,
mais pourrait retarder la convergence avant de s'éteindre.

## Étape 3 : prédictions écrites avant les simulations

Les quatre modifications seront testées séparément, sans les cumuler, sur une
population de 100 agents pendant au plus 500 tours et 100 graines (42 à 141).
Chaque variante sera comparée à sa règle de base avec les mêmes graines :
majorité simple pour les trois premières modifications, récompense cumulée pour
les gains asymétriques.

1. **Têtus** : 10 % des agents choisis au hasard ne changeront jamais de couleur.
   Je prévois une convergence moins fréquente si les agents têtus maintiennent
   des couleurs opposées ; ils pourraient aussi ancrer une convention si leur
   couleur est déjà majoritaire.
2. **Mémoire** : toutes les mémoires seront remises à zéro avant chaque
   vingtième tour. Je prévois une convergence moins stable ou plus lente, car
   les agents perdront leur historique avant d'avoir accumulé une majorité
   durable.
3. **Voisinage** : les 100 agents occuperont une grille 10 x 10 sans
   raccordement des bords ; les rencontres ne pourront avoir lieu qu'entre
   voisins orthogonaux encore libres. Je prévois des conventions locales et
   moins d'accords globaux que dans les rencontres aléatoires.
4. **Gains asymétriques** : la moitié des agents préférera le rouge, l'autre
   moitié le bleu. Une rencontre assortie rapportera +2 à un agent portant sa
   couleur préférée et +1 sinon ; un désaccord rapportera -1. Je prévois deux
   équilibres stables, mais une convergence globale moins fréquente si les
   préférences maintiennent les deux conventions.

## Étape 3 : résultats et comparaison

Commande exécutée depuis la racine du dépôt :

```bash
python -m partie2.src.step3 --population 100 --max-rounds 500 --runs 100 --seed 42
```

Les graines sont 42 à 141 incluses. Le temps moyen est calculé uniquement sur
les simulations qui convergent ; les résultats de base sont identiques dans
chaque comparaison, car les mêmes graines sont utilisées.

| Modification | Convergences : base → modifiée | Rouge / bleu parmi les convergences | Tours moyens : base → modifiée |
|---|---:|---:|---:|
| Têtus (10 %) | 100/100 → 0/100 | 57/43 → 0/0 | 27,12 → n/a |
| Mémoire remise à zéro tous les 20 tours | 100/100 → 100/100 | 57/43 → 55/45 | 27,12 → 24,42 |
| Voisinage orthogonal sur grille 10 x 10 | 100/100 → 1/100 | 57/43 → 1/0 | 27,12 → 113,00 |
| Gains asymétriques | 100/100 → 97/100 | 57/43 → 51/46 | 27,12 → 68,35 |

**Têtus.** La prédiction est confirmée, et l'effet est plus fort qu'une simple
baisse de fréquence : aucune simulation ne converge. Dans les 100 graines, les
10 agents têtus comprennent toujours au moins un rouge et un bleu au départ
(494 rouges et 506 bleus au total parmi les têtus). Comme ils ne changent jamais
de couleur, ces deux couleurs restent présentes et l'accord global est
impossible.

**Mémoire.** La prédiction d'une convergence moins fréquente ou plus lente
n'est pas confirmée : les 100 simulations convergent, en 24,42 tours en moyenne
contre 27,12 pour la base. Dans cet échantillon, effacer l'historique ancien a
pu réduire l'influence d'observations devenues moins représentatives et laisser
plus de poids aux rencontres récentes. L'effet observé est modeste et ne prouve
pas que les remises à zéro accélèrent toujours la convergence.

**Voisinage.** La prédiction est confirmée : une seule simulation sur 100
converge, après 113 tours, tandis que les 99 autres restent non convergées à la
limite de 500 tours. Les interactions locales entretiennent des groupes de
couleurs différentes ; sans rencontres à distance, la majorité simple propage
difficilement une convention à toute la grille.

**Gains asymétriques.** La prédiction d'une convergence moins fréquente et plus
lente est confirmée : 97 simulations convergent, contre 100 en base, et prennent
68,35 tours en moyenne, contre 27,12. Les préférences sont équilibrées (50
agents par couleur préférée) ; les résultats finaux des simulations convergées
restent relativement proches (51 rouges, 46 bleues). La récompense cumulée doit
composer avec les intérêts différents des agents, ce qui ralentit la
coordination sans empêcher systématiquement l'accord.

## Résultats

Commande reproductible, depuis la racine du dépôt :

```bash
python -m partie2.src.main --population 100 --max-rounds 1000 --runs 1000 --seed 42 --types 2
```

| Règle | Convergences globales | Rouge / bleu final (parties convergées) | Tours moyens avant convergence | Min.-max. |
|---|---:|---:|---:|---:|---:|
| Majorité simple | 1 000 / 1 000 | 517 / 483 | 25,47 | 9-111 |
| Majorité par type | 932 / 1 000 | 482 / 450 | 15,34 | 1-669 |
| Communication sur succès | 654 / 1 000 | 339 / 315 | 1,20 | 1-2 |
| Récompense cumulée | 1 000 / 1 000 | 517 / 483 | 25,47 | 9-111 |

**Quelle couleur l'emporte ?** Le rouge termine devant dans cet échantillon
(517 contre 483 pour la majorité simple et la récompense cumulée), mais l'écart
est faible et ne montre pas que le rouge est intrinsèquement favorisé. Les
règles, les couleurs de départ et les rencontres sont symétriques ; le résultat
varie selon la graine.

La majorité simple et la récompense cumulée donnent ici les mêmes résultats :
avec +1 pour une rencontre assortie et -1 sinon, la différence des récompenses
cumulées par couleur correspond à la différence du nombre de couleurs de
partenaires observées.

La majorité par type converge plus vite parmi les parties qui réussissent, mais
68 simulations n'atteignent pas l'accord global avant la limite. Des types
différents peuvent conserver des couleurs différentes, car leurs observations
ne sont pas partagées entre types. La communication sur succès converge en
1,20 tour en moyenne lorsqu'elle réussit, mais n'atteint un accord global que
dans 654 simulations : chaque type peut garder sa propre convention et ne plus
recevoir de nouveaux succès permettant de la changer.

### Étape 2 : comparaison avec les deux règles nouvelles

Même population, limite de tours et plage de 1 000 graines (42 à 1 041) que
l'étape 1 :

```bash
python -m partie2.src.main --population 100 --max-rounds 1000 --runs 1000 --seed 42 --types 2
```

| Règle | Convergences globales | Rouge / bleu final (parties convergées) | Tours moyens avant convergence | Min.-max. |
|---|---:|---:|---:|---:|---:|
| Gagnant reste, perdant change | 0 / 1 000 | 0 / 0 | n/a | n/a |
| Majorité avec exploration décroissante | 1 000 / 1 000 | 512 / 488 | 42,87 | 21-101 |

La règle gagnant reste/perdant change ne converge dans aucun des 1 000 essais.
Le nombre de rouges et de bleus reste invariant : une paire assortie garde ses
couleurs et, dans une paire non assortie, le rouge et le bleu échangent leurs
couleurs. Elle ne peut donc pas atteindre un accord global depuis une
population initialement mixte.

La majorité avec exploration décroissante converge dans les 1 000 essais. Elle
prend en moyenne 42,87 tours, contre 25,47 pour la majorité simple et la
récompense cumulée : l'exploration initiale retarde ici l'accord. Elle converge
toutefois plus sûrement que la majorité par type (932/1 000) et la communication
sur succès (654/1 000), dont les groupes peuvent rester sur des couleurs
différentes. Les couleurs finales restent proches de l'équilibre (512 rouges,
488 bleues) ; aucune couleur ne semble avantagée.

## Impasses et changements

Consigner les problèmes rencontrés et les changements apportés.
