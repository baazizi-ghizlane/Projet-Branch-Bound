"""
Module de comparaison entre Branch & Bound et relaxation linéaire (Simplexe).
"""

import numpy as np
import pulp
from typing import List, Tuple, Optional, Dict
import time
from branch_and_bound import BranchAndBound
from visualization import plot_solution_comparison


def solve_lp_relaxation(c: List[float], A: List[List[float]], b: List[float],
                        constraint_types: List[str], problem_type: str = 'max') -> Tuple[bool, np.ndarray, float]:
    """
    Résout la relaxation linéaire du problème (sans contraintes d'intégralité).
    
    Args:
        c: Coefficients de la fonction objectif
        A: Matrice des contraintes
        b: Second membre des contraintes
        constraint_types: Types de contraintes ('<=', '>=', '=')
        problem_type: 'max' ou 'min'
        
    Returns:
        Tuple (faisable, solution, valeur)
    """
    # Création du problème LP
    if problem_type == 'max':
        prob = pulp.LpProblem("LP_Relaxation", pulp.LpMaximize)
    else:
        prob = pulp.LpProblem("LP_Relaxation", pulp.LpMinimize)
    
    # Création des variables continues
    num_vars = len(c)
    vars_lp = [pulp.LpVariable(f"x{i}", 0, None, pulp.LpContinuous) for i in range(num_vars)]
    
    # Fonction objectif
    prob += pulp.lpSum([c[i] * vars_lp[i] for i in range(num_vars)])
    
    # Contraintes
    for i in range(len(A)):
        lhs = pulp.lpSum([A[i][j] * vars_lp[j] for j in range(num_vars)])
        rhs = b[i]
        
        if constraint_types[i] == '<=':
            prob += (lhs <= rhs, f"constraint_{i}")
        elif constraint_types[i] == '>=':
            prob += (lhs >= rhs, f"constraint_{i}")
        else:  # '='
            prob += (lhs == rhs, f"constraint_{i}")
    
    # Résolution
    prob.solve(pulp.PULP_CBC_CMD(msg=False))
    
    if pulp.LpStatus[prob.status] == 'Optimal':
        solution = np.array([vars_lp[i].value() for i in range(num_vars)])
        value = pulp.value(prob.objective)
        return True, solution, value
    else:
        return False, np.zeros(num_vars), 0.0


def compare_methods(c: List[float], A: List[List[float]], b: List[float],
                   constraint_types: List[str], var_types: List[str],
                   problem_type: str = 'max', max_nodes: int = 1000,
                   strategy: str = 'dfs') -> Dict:
    """
    Compare Branch & Bound et relaxation linéaire.
    
    Args:
        c, A, b, constraint_types, var_types, problem_type: Paramètres du problème
        max_nodes: Nombre maximum de nœuds pour B&B
        strategy: Stratégie de parcours pour B&B
        
    Returns:
        Dictionnaire avec les résultats de la comparaison
    """
    results = {}
    
    # Résolution relaxation LP
    print("=== Résolution par Relaxation Linéaire (Simplexe) ===")
    start_time = time.time()
    lp_feasible, lp_solution, lp_value = solve_lp_relaxation(c, A, b, constraint_types, problem_type)
    lp_time = time.time() - start_time
    
    results['lp'] = {
        'feasible': lp_feasible,
        'solution': lp_solution,
        'value': lp_value,
        'time': lp_time,
        'method': 'Relaxation LP (Simplexe)'
    }
    
    if lp_feasible:
        print(f"Solution LP: {lp_solution}")
        print(f"Valeur LP: {lp_value:.4f}")
        print(f"Temps LP: {lp_time:.4f} secondes\n")
    else:
        print("Aucune solution LP trouvée.\n")
    
    # Résolution Branch & Bound
    print(f"=== Résolution par Branch & Bound (stratégie: {strategy}) ===")
    bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type)
    start_time = time.time()
    bb_feasible, bb_solution, bb_value = bb.solve(max_nodes=max_nodes, strategy=strategy)
    bb_time = time.time() - start_time
    
    results['bb'] = {
        'feasible': bb_feasible,
        'solution': bb_solution,
        'value': bb_value,
        'time': bb_time,
        'nodes': bb.num_nodes_explored,
        'method': f'Branch & Bound ({strategy})'
    }
    
    if bb_feasible:
        print(f"Solution B&B: {bb_solution}")
        print(f"Valeur B&B: {bb_value:.4f}")
        print(f"Temps B&B: {bb_time:.4f} secondes")
        print(f"Nombre de nœuds explorés: {bb.num_nodes_explored}\n")
    else:
        print("Aucune solution B&B trouvée.\n")
    
    # Analyse comparative
    print("=== Analyse Comparative ===")
    if lp_feasible and bb_feasible:
        gap = abs(bb_value - lp_value) / max(abs(lp_value), 1e-10) * 100
        print(f"Écart relatif: {gap:.2f}%")
        
        if problem_type == 'max':
            print(f"Meilleure borne supérieure (LP): {lp_value:.4f}")
            print(f"Meilleure solution entière (B&B): {bb_value:.4f}")
            print(f"Écart: {lp_value - bb_value:.4f}")
        else:
            print(f"Meilleure borne inférieure (LP): {lp_value:.4f}")
            print(f"Meilleure solution entière (B&B): {bb_value:.4f}")
            print(f"Écart: {bb_value - lp_value:.4f}")
        
        results['gap'] = gap
        results['optimality_gap'] = abs(lp_value - bb_value)
        
        # Vérifier si la solution LP est entière
        lp_is_integer = all(abs(round(x) - x) < 1e-6 for x in lp_solution)
        if lp_is_integer:
            print("\n✓ La solution LP est entière - c'est la solution optimale du PLNE!")
            results['lp_is_optimal'] = True
        else:
            print("\n✗ La solution LP n'est pas entière - B&B est nécessaire.")
            results['lp_is_optimal'] = False
    
    print(f"\nRapport de temps: B&B / LP = {bb_time / lp_time:.2f}x")
    results['time_ratio'] = bb_time / lp_time if lp_time > 0 else float('inf')
    
    return results


def print_comparison_report(results: Dict):
    """
    Affiche un rapport de comparaison formaté.
    
    Args:
        results: Résultats de compare_methods()
    """
    print("\n" + "="*60)
    print("RAPPORT DE COMPARAISON")
    print("="*60)
    
    lp = results.get('lp', {})
    bb = results.get('bb', {})
    
    print(f"\n{'Méthode':<30} {'Valeur':<15} {'Temps (s)':<15}")
    print("-"*60)
    if lp.get('feasible'):
        print(f"{lp['method']:<30} {lp['value']:<15.4f} {lp['time']:<15.4f}")
    if bb.get('feasible'):
        print(f"{bb['method']:<30} {bb['value']:<15.4f} {bb['time']:<15.4f}")
    
    if 'gap' in results:
        print(f"\nÉcart relatif: {results['gap']:.2f}%")
        print(f"Écart absolu: {results['optimality_gap']:.4f}")
    
    if 'time_ratio' in results:
        print(f"Rapport de temps (B&B/LP): {results['time_ratio']:.2f}x")
    
    if bb.get('nodes'):
        print(f"Nombre de nœuds explorés (B&B): {bb['nodes']}")


def compare_strategies(c: List[float], A: List[List[float]], b: List[float],
                      constraint_types: List[str], var_types: List[str],
                      problem_type: str = 'max', max_nodes: int = 1000) -> Dict:
    """
    Compare les différentes stratégies de parcours (DFS, BFS, Best-First).
    
    Args:
        c, A, b, constraint_types, var_types, problem_type: Paramètres du problème
        max_nodes: Nombre maximum de nœuds
        
    Returns:
        Dictionnaire avec les résultats de chaque stratégie
    """
    strategies = ['dfs', 'bfs', 'best-first']
    results = {}
    
    print("="*60)
    print("COMPARAISON DES STRATÉGIES DE PARCOURS")
    print("="*60)
    
    for strategy in strategies:
        print(f"\n--- Stratégie: {strategy.upper()} ---")
        bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type)
        start_time = time.time()
        feasible, solution, value = bb.solve(max_nodes=max_nodes, strategy=strategy)
        elapsed_time = time.time() - start_time
        
        results[strategy] = {
            'feasible': feasible,
            'solution': solution,
            'value': value,
            'time': elapsed_time,
            'nodes': bb.num_nodes_explored
        }
        
        if feasible:
            print(f"Solution: {solution}")
            print(f"Valeur: {value:.4f}")
            print(f"Temps: {elapsed_time:.4f} secondes")
            print(f"Nœuds explorés: {bb.num_nodes_explored}")
    
    return results
