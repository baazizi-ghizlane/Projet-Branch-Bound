# 🧠 Projet Branch & Bound - Résolution de problèmes PLNE

Implémentation complète et améliorée de l'algorithme Branch & Bound pour résoudre des problèmes de programmation linéaire en nombres entiers (PLNE).

## 📋 Table des matières

- [Aperçu](#aperçu)
- [Fonctionnalités](#fonctionnalités)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [Structure du projet](#structure-du-projet)
- [Exemples](#exemples)
- [Documentation](#documentation)
- [Tests](#tests)

## 🎯 Aperçu

Ce projet implémente l'algorithme Branch & Bound (B&B) pour résoudre des problèmes PLNE avec les fonctionnalités suivantes :

- ✅ Support des problèmes de maximisation et minimisation
- ✅ Gestion de variables entières, binaires et continues
- ✅ Trois stratégies de parcours : DFS, BFS, Best-First
- ✅ Visualisation de l'arbre de recherche
- ✅ Comparaison avec relaxation linéaire (Simplexe)
- ✅ Analyse de performances détaillée
- ✅ Heuristique de solution initiale
- ✅ Tests unitaires complets

## ✨ Fonctionnalités

### 🔧 Fonctionnalités principales

1. **Stratégies de parcours**
   - **DFS (Depth-First Search)** : Exploration en profondeur
   - **BFS (Breadth-First Search)** : Exploration en largeur
   - **Best-First** : Exploration par priorité (meilleure borne)

2. **Visualisation**
   - Visualisation interactive de l'arbre B&B
   - Colorisation des nœuds selon leur statut (faisable, élagué, fractionnaire, non réalisable)
   - Graphiques de comparaison des performances

3. **Comparaison avec Simplexe**
   - Comparaison des solutions B&B vs relaxation LP
   - Calcul de l'écart (gap) d'optimalité
   - Visualisation des différences entre solutions

4. **Analyse de performances**
   - Métriques détaillées (temps, nœuds explorés, profondeur)
   - Distribution des types de nœuds
   - Comparaison des stratégies
   - Efficacité de l'algorithme

5. **Heuristique initiale**
   - Génération automatique d'une solution initiale
   - Amélioration de l'élagage précoce

## 📦 Installation

### Prérequis

- Python 3.7 ou supérieur
- pip (gestionnaire de paquets Python)

### Installation des dépendances

```bash
pip install -r requirements.txt
```

Les dépendances incluent :
- `numpy` : Calculs numériques
- `pulp` : Résolution de problèmes LP
- `matplotlib` : Visualisation
- `networkx` : Représentation des graphes
- `tkinter` : Interface graphique (inclus avec Python)

## 🚀 Utilisation

### Interface Graphique (GUI)

Pour une utilisation facile avec interface graphique :

```bash
python gui_simple.py
```

L'interface graphique permet de :
- 📋 Charger des exemples prédéfinis
- ⚙️ Choisir la stratégie de résolution (DFS, BFS, Best-First)
- ▶️ Résoudre le problème avec un clic
- 🌳 Visualiser l'arbre de recherche
- ⚡ Analyser les performances

### Exemple de base

```python
from branch_and_bound import BranchAndBound, print_solution

# Définition du problème
c = [3, 2]  # Coefficients de la fonction objectif
A = [
    [1, 1],  # x1 + x2 <= 4
    [1, 0]   # x1 <= 2
]
b = [4, 2]  # Second membre
constraint_types = ['<=', '<=']  # Types de contraintes
var_types = ['int', 'int']  # Variables entières

# Création et résolution
bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
feasible, solution, value = bb.solve(strategy='dfs', max_nodes=1000)

# Affichage des résultats
print_solution(feasible, solution, value)
```

### Exemples d'exécution

#### Exécuter les exemples de base

```bash
python examples.py
```

#### Exécuter la démonstration améliorée

```bash
python demo_improved.py
```

#### Exécuter les tests unitaires

```bash
python tests.py
```

### Utilisation avancée

#### Visualisation de l'arbre

```python
from branch_and_bound import BranchAndBound
from visualization import visualize_tree

bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
feasible, solution, value = bb.solve(strategy='dfs')

# Visualiser l'arbre
visualize_tree(bb, title="Mon arbre B&B", save_path="tree.png")
```

#### Comparaison avec relaxation LP

```python
from comparison import compare_methods, print_comparison_report

results = compare_methods(
    c, A, b, constraint_types, var_types,
    problem_type='max',
    strategy='best-first'
)
print_comparison_report(results)
```

#### Analyse de performances

```python
from performance import PerformanceAnalyzer

bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
analyzer = PerformanceAnalyzer(bb)
metrics = analyzer.analyze(strategy='best-first', max_nodes=1000)
analyzer.print_report()
```

#### Comparaison des stratégies

```python
from performance import compare_all_strategies, print_strategy_comparison

results = compare_all_strategies(
    c, A, b, constraint_types, var_types,
    problem_type='max',
    max_nodes=1000
)
print_strategy_comparison(results)
```

## 📁 Structure du projet

```
.
├── branch_and_bound.py      # Implémentation principale de l'algorithme B&B
├── examples.py              # Exemples de problèmes PLNE
├── visualization.py         # Module de visualisation de l'arbre
├── comparison.py            # Comparaison B&B vs relaxation LP
├── performance.py           # Analyse de performances
├── demo_improved.py         # Démonstration complète des améliorations
├── tests.py                 # Tests unitaires
├── requirements.txt         # Dépendances Python
└── README.md               # Ce fichier
```

## 📚 Exemples

### Exemple 1 : Problème simple de maximisation

```python
# Max Z = 3x1 + 2x2
# s.c. x1 + x2 <= 4
#      x1 <= 2
#      x1, x2 entiers >= 0

c = [3, 2]
A = [[1, 1], [1, 0]]
b = [4, 2]
constraint_types = ['<=', '<=']
var_types = ['int', 'int']

bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
feasible, solution, value = bb.solve()

# Solution attendue: x1=2, x2=2, Z=10
```

### Exemple 2 : Problème du sac à dos

```python
# Variables binaires
c = [60, 100, 120]  # Valeurs
A = [[10, 20, 30]]  # Poids
b = [50]            # Capacité
constraint_types = ['<=']
var_types = ['bin', 'bin', 'bin']

bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
feasible, solution, value = bb.solve(strategy='best-first')
```

### Exemple 3 : Problème PLNE complet (de l'image)

```python
# Max Z = 45X1 + 80X2 + 120X3 + 100X4
# s.c. 2X1 + 4X2 + 6X3 + 5X4 <= 30
#      3X1 + 2X2 + 5X3 + 4X4 <= 25
#      X3 + X4 = 1
#      -X1 - X2 <= 1
#      X1, X2 entiers >= 0
#      X3, X4 binaires

c = [45, 80, 120, 100]
A = [
    [2, 4, 6, 5],
    [3, 2, 5, 4],
    [0, 0, 1, 1],
    [-1, -1, 0, 0]
]
b = [30, 25, 1, 1]
constraint_types = ['<=', '<=', '=', '<=']
var_types = ['int', 'int', 'bin', 'bin']

bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
feasible, solution, value = bb.solve(strategy='best-first', max_nodes=1000)
```

## 📖 Documentation

### Classe BranchAndBound

#### Méthodes principales

- `solve(strategy='dfs', max_nodes=1000, use_initial_heuristic=True)` : Résout le problème
  - `strategy`: 'dfs', 'bfs', ou 'best-first'
  - `max_nodes`: Nombre maximum de nœuds à explorer
  - `use_initial_heuristic`: Utiliser une solution initiale

- `get_initial_solution()` : Génère une solution initiale heuristique

#### Attributs après résolution

- `best_solution`: Meilleure solution trouvée
- `best_value`: Valeur de la meilleure solution
- `num_nodes_explored`: Nombre de nœuds explorés
- `all_nodes`: Liste de tous les nœuds créés
- `root_node`: Nœud racine de l'arbre

### Modules supplémentaires

- **visualization.py** : Visualisation de l'arbre et graphiques
- **comparison.py** : Comparaison avec relaxation LP
- **performance.py** : Analyse de performances détaillée

## 🧪 Tests

Les tests unitaires couvrent :

- Initialisation de BranchAndBound
- Résolution de problèmes de maximisation/minimisation
- Toutes les stratégies de parcours
- Variables binaires et entières
- Heuristique initiale
- Suivi de l'arbre
- Comparaison avec LP
- Analyse de performances

Pour exécuter les tests :

```bash
python tests.py
```

## 📊 Résultats et performances

Le projet inclut des outils pour :

- Comparer les différentes stratégies (DFS, BFS, Best-First)
- Analyser le nombre de nœuds explorés
- Mesurer les temps d'exécution
- Visualiser l'arbre de recherche
- Comparer avec la relaxation linéaire

## 🔧 Configuration avancée

### Paramètres de résolution

```python
bb = BranchAndBound(
    c, A, b, constraint_types, var_types,
    problem_type='max',  # 'max' ou 'min'
    epsilon=1e-6         # Tolérance numérique
)

feasible, solution, value = bb.solve(
    strategy='best-first',           # Stratégie de parcours
    max_nodes=1000,                  # Limite de nœuds
    use_initial_heuristic=True       # Heuristique initiale
)
```

## 📝 Notes importantes

1. **Performance** : Pour de très grands problèmes, augmentez `max_nodes` ou utilisez `best-first`
2. **Visualisation** : L'arbre peut être très grand pour des problèmes complexes
3. **Variables continues** : Les variables continues sont supportées mais ne seront pas forcées à être entières
4. **Heuristique** : L'heuristique initiale peut accélérer la convergence

## 🤝 Contribution

Les améliorations apportées incluent :

- ✅ Suivi complet de l'arbre pour visualisation
- ✅ Implémentation de BFS et Best-First
- ✅ Module de visualisation avec matplotlib/networkx
- ✅ Heuristique de solution initiale
- ✅ Comparaison avec relaxation LP
- ✅ Analyse de performances complète
- ✅ Tests unitaires
- ✅ Documentation améliorée

## 📄 Licence

Ce projet est sous licence MIT.

## 👤 Auteur

Projet réalisé dans le cadre de l'étude de l'algorithme Branch & Bound pour la résolution de problèmes PLNE.

---

**Note** : Ce projet est une implémentation éducative de l'algorithme Branch & Bound. Pour des problèmes de production à grande échelle, considérez l'utilisation de solveurs optimisés comme Gurobi, CPLEX ou SCIP.
