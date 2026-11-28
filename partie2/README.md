# Projet HAI716I - Projet 2, partie 2

Cette partie est un projet distinct de la partie 1, conservé dans le même dépôt
Git. La partie 1 reste à la racine du dépôt.

## Sujet choisi : B - Le jeu du tee-shirt

Le projet simulera une population d'agents qui choisissent entre deux couleurs,
se rencontrent par paires et adaptent leur choix selon une règle de mise à jour.
Le jeu de base compare les quatre règles du cours et deux règles
supplémentaires : gagnant reste/perdant change et majorité avec exploration
décroissante. L'étape 3 permet aussi de tester séparément les quatre
modifications de l'environnement décrites dans le sujet.

Les agents sont appariés aléatoirement à chaque tour. Si la population est
impaire, un agent ne joue pas ce tour mais peut toujours appliquer sa règle à
partir de sa mémoire. Une rencontre rapporte +1 si les couleurs sont identiques,
-1 sinon. Ce choix rend explicite le coût d'une coordination manquée pour la
règle de récompense cumulée. En cas d'égalité, chaque règle conserve la couleur actuelle. La
convergence est vérifiée après la mise à jour de chaque tour.

Chaque agent appartient à un type fixe. Par défaut, les deux types sont
distribués en alternance dans la population. La majorité par type utilise les
observations partagées au sein du type. La règle de communication partage avec
le même groupe les couleurs qui ont produit un succès ; elle choisit celle qui
a été signalée le plus souvent. En cas d'égalité, l'agent garde sa couleur.

La règle gagnant reste/perdant change ne réagit qu'à la rencontre du tour :
l'agent garde sa couleur après un succès et la change après un échec. La
majorité avec exploration suit la majorité simple, mais choisit parfois une
couleur au hasard. Sa probabilité d'exploration part de 0,2 et diminue
linéairement jusqu'à zéro après 50 tours. Le hasard utilise la graine de la
simulation.

Avec ces gains symétriques, la différence entre les récompenses cumulées des
deux couleurs correspond à la différence entre leurs nombres d'observations.
Les deux règles peuvent donc prendre les mêmes décisions ; c'est un point à
signaler dans l'analyse plutôt qu'une différence artificielle dans le code.

## Organisation

- `src/models.py` : couleurs, observations, agents et résultats.
- `src/rules.py` : les quatre règles du cours et les deux nouvelles règles.
- `src/engine.py` : création de la population, rencontres et simulation.
- `src/experiments.py` : répétitions reproductibles et comparaison des règles.
- `src/main.py` : point d'entrée en ligne de commande et résumé des mesures.
- `tests/` : tests de la partie 2.
- `journal_de_bord.md` : protocole, prédictions, résultats et démarche.
- `projet2Part2` : rapport LaTeX avec emplacements pour les captures d'écran.


Depuis la racine du dépôt, lancer 100 simulations par règle (graines 42 à 141),
avec une population de 100 agents et deux types :

```bash
python -m partie2.src.main --population 100 --max-rounds 1000 --runs 100 --seed 42 --types 2
```

Le programme affiche la proportion de convergences, le nombre moyen de tours
avant convergence, la couleur finale et les parties qui n'ont pas convergé.

## Étape 3 : modifications de l'environnement

Le script dédié compare chaque modification à son jeu de base avec les mêmes
graines :

```bash
python -m partie2.src.step3 --population 100 --max-rounds 500 --runs 100 --seed 42
```

Il teste séparément 10 % d'agents têtus, une remise à zéro de la mémoire tous
les 20 tours, des rencontres entre voisins orthogonaux sur une grille carrée, et
des préférences rouge/bleu équilibrées avec récompenses de +2 pour sa couleur
préférée, +1 pour l'autre couleur assortie et -1 en cas de désaccord. La dernière
modification utilise la règle de récompense cumulée ; les trois premières
utilisent la majorité simple.

Lancer les tests depuis la racine du dépôt :

```bash
python -m unittest discover -s partie2/tests -v
```
