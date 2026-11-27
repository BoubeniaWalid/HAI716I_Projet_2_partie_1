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
