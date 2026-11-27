# Projet HAI716I - Projet 2, partie 2

Cette partie est un projet distinct de la partie 1, conservé dans le même dépôt
Git. La partie 1 reste à la racine du dépôt.

## Sujet choisi : B - Le jeu du tee-shirt

Le projet simulera une population d'agents qui choisissent entre deux couleurs,
se rencontrent par paires et adaptent leur choix selon une règle de mise à jour.
Les expériences compareront la convergence des différentes règles.

## Organisation

- `src/models.py` : couleurs, observations, agents et résultats.
- `src/rules.py` : interface à suivre pour chaque règle de mise à jour.
- `src/engine.py` : création de la population, rencontres et simulation.
- `src/experiments.py` : répétitions reproductibles et comparaison des règles.
- `src/main.py` : futur point d'entrée en ligne de commande.
- `tests/` : tests de la partie 2.
- `journal_de_bord.md` : protocole, prédictions, résultats et démarche.

Les fonctions de simulation sont volontairement laissées à compléter. Les
commandes pour lancer les simulations et les tests seront ajoutées ici une fois
le point d'entrée implémenté.
