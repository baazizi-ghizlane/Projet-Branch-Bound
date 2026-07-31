from branch_and_bound import BranchAndBound, print_solution, NodeType
import numpy as np
import time

def run_example(example_func):
    """Exécute un exemple et affiche le temps d'exécution."""
    print("\n" + "="*50)
    print(f"Exécution de {example_func.__name__}")
    print("="*50)
    
    start_time = time.time()
    example_func()
    end_time = time.time()
    
    print(f"\nTemps d'exécution : {end_time - start_time:.4f} secondes")

def example1():
    """
    Exemple 1 du sujet :
    Max Z = 3x1 + 2x2
    s.c. x1 + x2 <= 4
         x1 <= 2
         x1, x2 entiers positifs
    
    Solution optimale attendue : x1=2, x2=2, Z=10
    """
    print("=== Exemple 1 : Problème de maximisation simple ===")
    
    # Définition du problème
    c = [3, 2]  # Coefficients de la fonction objectif
    A = [
        [1, 1],  # x1 + x2 <= 4
        [1, 0]   # x1 <= 2
    ]
    b = [4, 2]  # Second membre
    constraint_types = ['<=', '<=']  # Types de contraintes
    
    # Affichage du problème
    print("\nProblème :")
    print("Max Z = 3x1 + 2x2")
    print("Sous contraintes :")
    print("  x1 + x2 ≤ 4")
    print("  x1 ≤ 2")
    print("  x1, x2 entiers ≥ 0")
    
    # Création et résolution du problème
    bb = BranchAndBound(c, A, b, constraint_types, 
                       var_types=['int', 'int'],  # Variables entières
                       problem_type='max',
                       epsilon=1e-6)
    
    # Résolution avec affichage détaillé
    print("\nRésolution en cours...")
    feasible, solution, value = bb.solve(max_nodes=1000)
    
    # Affichage des résultats
    print_solution(feasible, solution, value)
    
    if feasible:
        print(f"\nNombre de noeuds explorés : {bb.num_nodes_explored}")

def example2():
    """
    Exemple 2 du sujet :
    Min Z = x1 + x2
    s.c. 2x1 + x2 >= 4
         x1 + 2x2 >= 4
         x1, x2 entiers positifs
    
    Solution optimale attendue : x1=1, x2=2 ou x1=2, x2=1, Z=3
    """
    print("=== Exemple 2 : Problème de minimisation ===")
    
    # Définition du problème
    c = [1, 1]  # Coefficients de la fonction objectif
    A = [
        [2, 1],  # 2x1 + x2 >= 4
        [1, 2]   # x1 + 2x2 >= 4
    ]
    b = [4, 4]  # Second membre
    constraint_types = ['>=', '>=']  # Types de contraintes
    
    # Affichage du problème
    print("\nProblème :")
    print("Min Z = x1 + x2")
    print("Sous contraintes :")
    print("  2x1 + x2 ≥ 4")
    print("  x1 + 2x2 ≥ 4")
    print("  x1, x2 entiers ≥ 0")
    
    # Création et résolution du problème
    bb = BranchAndBound(c, A, b, constraint_types, 
                       var_types=['int', 'int'],  # Variables entières
                       problem_type='min',
                       epsilon=1e-6)
    
    # Résolution avec affichage détaillé
    print("\nRésolution en cours...")
    feasible, solution, value = bb.solve(max_nodes=1000)
    
    # Affichage des résultats
    print_solution(feasible, solution, value)
    
    if feasible:
        print(f"\nNombre de noeuds explorés : {bb.num_nodes_explored}")

def knapsack_example():
    """
    Problème du sac à dos :
    Max Z = 60x1 + 100x2 + 120x3
    s.c. 10x1 + 20x2 + 30x3 <= 50
         x1, x2, x3 binaires (0 ou 1)
    
    Solution optimale attendue : x1=0, x2=1, x3=1, Z=220
    """
    print("=== Exemple 3 : Problème du sac à dos ===")
    
    # Définition du problème
    valeurs = [60, 100, 120]  # Valeurs des objets
    poids = [10, 20, 30]      # Poids des objets
    capacite = 50             # Capacité du sac
    
    c = valeurs
    A = [poids]
    b = [capacite]
    constraint_types = ['<=']
    var_types = ['bin'] * len(valeurs)  # Variables binaires
    
    # Affichage du problème
    print("\nProblème du sac à dos :")
    print(f"Max Z = {' + '.join(f'{c[i]}x{i+1}' for i in range(len(c)))}")
    print("Sous contraintes :")
    print(f"  {' + '.join(f'{poids[i]}x{i+1}' for i in range(len(poids)))} ≤ {capacite}")
    print("  xi ∈ {0, 1} pour tout i")
    
    # Création et résolution du problème
    bb = BranchAndBound(c, A, b, constraint_types, 
                       var_types=var_types,
                       problem_type='max',
                       epsilon=1e-6)
    
    # Résolution avec affichage détaillé
    print("\nRésolution en cours...")
    feasible, solution, value = bb.solve(max_nodes=1000)
    
    # Affichage des résultats
    print_solution(feasible, solution, value)
    
    if feasible:
        print(f"\nNombre de noeuds explorés : {bb.num_nodes_explored}")
        print("\nDétail des objets sélectionnés :")
        for i, x in enumerate(solution):
            if x > 0.5:  # Pour les variables binaires
                print(f"  - Objet {i+1}: valeur={valeurs[i]}, poids={poids[i]}")
        print(f"Poids total utilisé: {sum(poids[i] for i, x in enumerate(solution) if x > 0.5)}/{capacite}")

def production_planning_example():
    """
    Exemple de problème de planification de production :
    Une entreprise fabrique 3 produits avec des profits et des contraintes de ressources.
    
    Max Z = 5x1 + 7x2 + 3x3
    s.c. 3x1 + 4x2 + 2x3 <= 1000  # Heures de main-d'œuvre
         2x1 + 1x2 + 2x3 <= 800    # Matières premières (kg)
         x1 >= 100                  # Demande minimale pour le produit 1
         x2 <= 200                  # Demande maximale pour le produit 2
         x1, x2, x3 entiers >= 0    # Quantités à produire
    
    Solution optimale attendue : x1=100, x2=173, x3=0, Z=1711
    """
    print("=== Exemple 4 : Problème de planification de production ===")
    
    # Définition du problème
    c = [5, 7, 3]  # Profits par unité
    A = [
        [3, 4, 2],  # Heures de main-d'œuvre
        [2, 1, 2],  # Matières premières
        [-1, 0, 0], # x1 >= 100 (transformé en -x1 <= -100)
        [0, 1, 0]   # x2 <= 200
    ]
    b = [1000, 800, -100, 200]  # Ressources disponibles et contraintes
    constraint_types = ['<=', '<=', '<=', '<=']
    
    # Affichage du problème
    print("\nProblème de planification de production :")
    print("Max Z = 5x1 + 7x2 + 3x3")
    print("Sous contraintes :")
    print("  3x1 + 4x2 + 2x3 ≤ 1000 (heures de main-d'œuvre)")
    print("  2x1 + 1x2 + 2x3 ≤ 800 (matières premières en kg)")
    print("  x1 ≥ 100 (demande minimale produit 1)")
    print("  x2 ≤ 200 (demande maximale produit 2)")
    print("  x1, x2, x3 entiers ≥ 0")
    
    # Création et résolution du problème
    bb = BranchAndBound(c, A, b, constraint_types,
                       var_types=['int', 'int', 'int'],
                       problem_type='max',
                       epsilon=1e-6)
    
    # Résolution avec affichage détaillé
    print("\nRésolution en cours...")
    feasible, solution, value = bb.solve(max_nodes=1000)
    
    # Affichage des résultats
    print_solution(feasible, solution, value)
    
    if feasible:
        print(f"\nNombre de noeuds explorés : {bb.num_nodes_explored}")
        print("\nPlan de production optimal :")
        print(f"  - Produit 1: {int(solution[0])} unités")
        print(f"  - Produit 2: {int(solution[1])} unités")
        print(f"  - Produit 3: {int(solution[2])} unités")
        print(f"\nUtilisation des ressources :")
        print(f"  - Heures de main-d'œuvre: {3*int(solution[0]) + 4*int(solution[1]) + 2*int(solution[2])}/1000")
        print(f"  - Matières premières: {2*int(solution[0]) + 1*int(solution[1]) + 2*int(solution[2])}/800 kg")

def plne_example():
    """
    Exemple de problème PLNE avec contraintes mixtes :
    Max Z = 45X1 + 80X2 + 120X3 + 100X4
    s.c. 2X1 + 4X2 + 6X3 + 5X4 <= 30
         3X1 + 2X2 + 5X3 + 4X4 <= 25
         X3 + X4 = 1
         -X1 - X2 <= 1
         X1, X2, X3, X4 >= 0 et entiers
    
    Contraintes spéciales :
    - X3 et X4 sont des variables binaires (0 ou 1) et mutuellement exclusives
    - X1 et X2 sont des variables entières non négatives
    """
    print("=== Exemple 5 : Problème PLNE avec contraintes mixtes ===")
    
    # Définition du problème
    c = [45, 80, 120, 100]  # Coefficients de la fonction objectif
    A = [
        [2, 4, 6, 5],    # 2X1 + 4X2 + 6X3 + 5X4 <= 30
        [3, 2, 5, 4],    # 3X1 + 2X2 + 5X3 + 4X4 <= 25
        [0, 0, 1, 1],    # X3 + X4 = 1
        [-1, -1, 0, 0]   # -X1 - X2 <= 1
    ]
    b = [30, 25, 1, 1]   # Second membre
    constraint_types = ['<=', '<=', '=', '<=']  # Types de contraintes
    
    # Types des variables (int pour entières, bin pour binaires)
    var_types = ['int', 'int', 'bin', 'bin']
    
    # Affichage du problème
    print("\nProblème :")
    print("Max Z = 45X1 + 80X2 + 120X3 + 100X4")
    print("Sous contraintes :")
    print("  2X1 + 4X2 + 6X3 + 5X4 ≤ 30")
    print("  3X1 + 2X2 + 5X3 + 4X4 ≤ 25")
    print("  X3 + X4 = 1")
    print("  -X1 - X2 ≤ 1")
    print("  X1, X2 entiers ≥ 0")
    print("  X3, X4 binaires (0 ou 1)")
    
    # Création et résolution du problème
    bb = BranchAndBound(c, A, b, constraint_types,
                       var_types=var_types,
                       problem_type='max',
                       epsilon=1e-6)
    
    # Résolution avec affichage détaillé
    print("\nRésolution en cours...")
    feasible, solution, value = bb.solve(max_nodes=1000)
    
    # Affichage des résultats
    print_solution(feasible, solution, value)
    
    if feasible:
        print(f"\nNombre de noeuds explorés : {bb.num_nodes_explored}")
        print("\nInterprétation de la solution :")
        print(f"  - X1 (quantité du produit 1) = {int(solution[0])}")
        print(f"  - X2 (quantité du produit 2) = {int(solution[1])}")
        print(f"  - X3 (choix de l'option 1) = {int(solution[2])}")
        print(f"  - X4 (choix de l'option 2) = {int(solution[3])}")
        
        # Vérification des contraintes
        print("\nVérification des contraintes :")
        contraintes = [
            (2*solution[0] + 4*solution[1] + 6*solution[2] + 5*solution[3], "<=", 30, "≤ 30"),
            (3*solution[0] + 2*solution[1] + 5*solution[2] + 4*solution[3], "<=", 25, "≤ 25"),
            (solution[2] + solution[3], "==", 1, "= 1"),
            (-solution[0] - solution[1], "<=", 1, "≤ 1")
        ]
        
        for i, (lhs, op, rhs, symbol) in enumerate(contraintes):
            if op == "<=" and lhs <= rhs + 1e-6:
                status = "✓"
            elif op == "==" and abs(lhs - rhs) < 1e-6:
                status = "✓"
            else:
                status = "✗"
            print(f"  Contrainte {i+1}: {lhs:.2f} {symbol} {status}")
        
        print(f"\nValeur de la fonction objectif : {value:.2f}")

if __name__ == "__main__":
    # Exécution des exemples avec gestion du temps
    examples = [example1, example2, knapsack_example, production_planning_example, plne_example]
    
    for example in examples:
        run_example(example)
        input("\nAppuyez sur Entrée pour continuer...")
