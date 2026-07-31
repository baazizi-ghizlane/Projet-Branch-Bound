"""
Script de démonstration des améliorations du projet Branch & Bound.
Utilise toutes les nouvelles fonctionnalités : visualisation, comparaison, analyse.
"""

from branch_and_bound import BranchAndBound, print_solution
from visualization import visualize_tree, plot_performance_comparison, plot_solution_comparison
from comparison import compare_methods, compare_strategies, print_comparison_report
from performance import PerformanceAnalyzer, compare_all_strategies, print_strategy_comparison
import numpy as np
import time


def demo_example1():
    """
    Démonstration avec l'exemple 1 du projet.
    """
    print("\n" + "="*70)
    print("DÉMONSTRATION - EXEMPLE 1")
    print("="*70)
    
    # Définition du problème
    c = [3, 2]
    A = [[1, 1], [1, 0]]
    b = [4, 2]
    constraint_types = ['<=', '<=']
    var_types = ['int', 'int']
    
    print("\nProblème:")
    print("Max Z = 3x1 + 2x2")
    print("s.c. x1 + x2 ≤ 4")
    print("     x1 ≤ 2")
    print("     x1, x2 entiers ≥ 0")
    
    # Résolution avec différentes stratégies
    strategies = ['dfs', 'bfs', 'best-first']
    strategy_results = {}
    
    for strategy in strategies:
        print(f"\n--- Résolution avec stratégie: {strategy.upper()} ---")
        bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
        feasible, solution, value = bb.solve(max_nodes=1000, strategy=strategy)
        print_solution(feasible, solution, value)
        
        if feasible:
            strategy_results[strategy] = {
                'nodes': bb.num_nodes_explored,
                'time': 0.0  # Pourrait être mesuré
            }
            
            # Visualisation (seulement pour DFS pour éviter trop de graphiques)
            if strategy == 'dfs':
                print("\nVisualisation de l'arbre...")
                visualize_tree(bb, title=f"Arbre B&B - Exemple 1 ({strategy.upper()})")
    
    # Comparaison avec relaxation LP
    print("\n" + "="*70)
    print("COMPARAISON AVEC RELAXATION LINÉAIRE")
    print("="*70)
    comparison_results = compare_methods(c, A, b, constraint_types, var_types, 
                                        problem_type='max', strategy='dfs')
    print_comparison_report(comparison_results)
    
    # Visualisation de la comparaison des solutions
    if comparison_results['lp']['feasible'] and comparison_results['bb']['feasible']:
        plot_solution_comparison(comparison_results['bb']['solution'],
                                comparison_results['lp']['solution'],
                                title="Comparaison B&B vs Relaxation LP - Exemple 1")


def demo_plne_example():
    """
    Démonstration avec l'exemple PLNE de l'image.
    """
    print("\n" + "="*70)
    print("DÉMONSTRATION - EXEMPLE PLNE (Image)")
    print("="*70)
    
    # Définition du problème de l'image
    c = [45, 80, 120, 100]
    A = [
        [2, 4, 6, 5],    # 2X1 + 4X2 + 6X3 + 5X4 <= 30
        [3, 2, 5, 4],    # 3X1 + 2X2 + 5X3 + 4X4 <= 25
        [0, 0, 1, 1],    # X3 + X4 = 1
        [-1, -1, 0, 0]   # -X1 - X2 <= 1
    ]
    b = [30, 25, 1, 1]
    constraint_types = ['<=', '<=', '=', '<=']
    var_types = ['int', 'int', 'bin', 'bin']
    
    print("\nProblème:")
    print("Max Z = 45X1 + 80X2 + 120X3 + 100X4")
    print("s.c. 2X1 + 4X2 + 6X3 + 5X4 ≤ 30")
    print("     3X1 + 2X2 + 5X3 + 4X4 ≤ 25")
    print("     X3 + X4 = 1")
    print("     -X1 - X2 ≤ 1")
    print("     X1, X2 entiers ≥ 0")
    print("     X3, X4 binaires")
    
    # Analyse de performance avec toutes les stratégies
    print("\n" + "="*70)
    print("ANALYSE DE PERFORMANCE - TOUTES LES STRATÉGIES")
    print("="*70)
    strategy_results = compare_all_strategies(c, A, b, constraint_types, var_types,
                                             problem_type='max', max_nodes=1000)
    print_strategy_comparison(strategy_results)
    
    # Visualisation avec la meilleure stratégie
    print("\nVisualisation de l'arbre (stratégie Best-First)...")
    bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
    feasible, solution, value = bb.solve(max_nodes=1000, strategy='best-first')
    print_solution(feasible, solution, value)
    visualize_tree(bb, title="Arbre B&B - Exemple PLNE (Best-First)")
    
    # Comparaison avec relaxation LP
    print("\n" + "="*70)
    print("COMPARAISON AVEC RELAXATION LINÉAIRE")
    print("="*70)
    comparison_results = compare_methods(c, A, b, constraint_types, var_types,
                                        problem_type='max', strategy='best-first')
    print_comparison_report(comparison_results)
    
    # Visualisation de la comparaison
    if comparison_results['lp']['feasible'] and comparison_results['bb']['feasible']:
        plot_solution_comparison(comparison_results['bb']['solution'],
                                comparison_results['lp']['solution'],
                                labels=['X1', 'X2', 'X3', 'X4'],
                                title="Comparaison B&B vs Relaxation LP - Exemple PLNE")


def demo_performance_analysis():
    """
    Démonstration de l'analyse de performances détaillée.
    """
    print("\n" + "="*70)
    print("ANALYSE DÉTAILLÉE DE PERFORMANCE")
    print("="*70)
    
    # Exemple simple pour analyse détaillée
    c = [3, 2]
    A = [[1, 1], [1, 0]]
    b = [4, 2]
    constraint_types = ['<=', '<=']
    var_types = ['int', 'int']
    
    print("\nProblème: Max Z = 3x1 + 2x2, s.c. x1 + x2 ≤ 4, x1 ≤ 2")
    
    # Analyse avec heuristique initiale
    print("\n--- Avec heuristique initiale ---")
    bb1 = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
    analyzer1 = PerformanceAnalyzer(bb1)
    analyzer1.analyze(max_nodes=1000, strategy='dfs', use_initial_heuristic=True)
    analyzer1.print_report()
    
    # Analyse sans heuristique initiale
    print("\n--- Sans heuristique initiale ---")
    bb2 = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
    analyzer2 = PerformanceAnalyzer(bb2)
    analyzer2.analyze(max_nodes=1000, strategy='dfs', use_initial_heuristic=False)
    analyzer2.print_report()


if __name__ == "__main__":
    print("="*70)
    print("DÉMONSTRATION DES AMÉLIORATIONS DU PROJET BRANCH & BOUND")
    print("="*70)
    
    # Menu interactif
    demos = {
        '1': ('Exemple 1 (simple)', demo_example1),
        '2': ('Exemple PLNE (image)', demo_plne_example),
        '3': ('Analyse de performance', demo_performance_analysis),
        '4': ('Tout exécuter', None)
    }
    
    print("\nChoisissez une démonstration:")
    for key, (desc, _) in demos.items():
        print(f"  {key}. {desc}")
    
    choice = input("\nVotre choix (1-4): ").strip()
    
    if choice == '4':
        demo_example1()
        input("\nAppuyez sur Entrée pour continuer...")
        demo_plne_example()
        input("\nAppuyez sur Entrée pour continuer...")
        demo_performance_analysis()
    elif choice in demos:
        demos[choice][1]()
    else:
        print("Choix invalide. Exécution de toutes les démos...")
        demo_example1()
        input("\nAppuyez sur Entrée pour continuer...")
        demo_plne_example()
