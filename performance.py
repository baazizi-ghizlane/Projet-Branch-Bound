"""
Module d'analyse des performances de l'algorithme Branch & Bound.
"""

import numpy as np
import time
from typing import List, Dict, Tuple, Optional
from branch_and_bound import BranchAndBound
from visualization import plot_performance_comparison


class PerformanceAnalyzer:
    """
    Analyse les performances de l'algorithme Branch & Bound.
    """
    
    def __init__(self, bb: BranchAndBound):
        """
        Initialise l'analyseur de performances.
        
        Args:
            bb: Instance de BranchAndBound
        """
        self.bb = bb
        self.metrics = {}
    
    def analyze(self, max_nodes: int = 1000, strategy: str = 'dfs',
                use_initial_heuristic: bool = True) -> Dict:
        """
        Analyse les performances pour une configuration donnée.
        
        Args:
            max_nodes: Nombre maximum de nœuds
            strategy: Stratégie de parcours
            use_initial_heuristic: Utiliser heuristique initiale
            
        Returns:
            Dictionnaire de métriques
        """
        # Réinitialiser les métriques
        self.metrics = {}
        
        # Mesurer le temps d'exécution
        start_time = time.time()
        feasible, solution, value = self.bb.solve(
            max_nodes=max_nodes,
            strategy=strategy,
            use_initial_heuristic=use_initial_heuristic
        )
        elapsed_time = time.time() - start_time
        
        # Collecter les métriques
        self.metrics = {
            'feasible': feasible,
            'value': value,
            'time': elapsed_time,
            'nodes_explored': self.bb.num_nodes_explored,
            'total_nodes': len(self.bb.all_nodes),
            'strategy': strategy,
            'max_nodes': max_nodes,
            'use_initial_heuristic': use_initial_heuristic
        }
        
        # Analyser les nœuds par type
        if self.bb.all_nodes:
            self._analyze_nodes()
        
        return self.metrics
    
    def _analyze_nodes(self):
        """Analyse la distribution des nœuds par type."""
        from branch_and_bound import NodeType
        
        node_counts = {
            'feasible': 0,
            'infeasible': 0,
            'pruned': 0,
            'fractional': 0,
            'unexplored': 0
        }
        
        depths = []
        
        for node in self.bb.all_nodes:
            if node.status == NodeType.FEASIBLE:
                node_counts['feasible'] += 1
            elif node.status == NodeType.INFEASIBLE:
                node_counts['infeasible'] += 1
            elif node.status == NodeType.PRUNED:
                node_counts['pruned'] += 1
            elif node.status == NodeType.FRACTIONAL:
                node_counts['fractional'] += 1
            else:
                node_counts['unexplored'] += 1
            
            depths.append(node.depth)
        
        self.metrics['node_counts'] = node_counts
        if depths:
            self.metrics['max_depth'] = max(depths)
            self.metrics['avg_depth'] = np.mean(depths)
            self.metrics['min_depth'] = min(depths)
    
    def print_report(self):
        """Affiche un rapport de performances."""
        if not self.metrics:
            print("Aucune analyse effectuée. Appelez analyze() d'abord.")
            return
        
        print("\n" + "="*60)
        print("RAPPORT DE PERFORMANCES")
        print("="*60)
        
        print(f"\nConfiguration:")
        print(f"  Stratégie: {self.metrics.get('strategy', 'N/A')}")
        print(f"  Heuristique initiale: {self.metrics.get('use_initial_heuristic', False)}")
        print(f"  Nœuds maximum: {self.metrics.get('max_nodes', 'N/A')}")
        
        print(f"\nRésultats:")
        print(f"  Solution trouvée: {'Oui' if self.metrics.get('feasible') else 'Non'}")
        if self.metrics.get('value') is not None:
            print(f"  Valeur optimale: {self.metrics['value']:.4f}")
        print(f"  Temps d'exécution: {self.metrics.get('time', 0):.4f} secondes")
        print(f"  Nœuds explorés: {self.metrics.get('nodes_explored', 0)}")
        print(f"  Total de nœuds créés: {self.metrics.get('total_nodes', 0)}")
        
        if 'max_depth' in self.metrics:
            print(f"\nProfondeur de l'arbre:")
            print(f"  Maximum: {self.metrics['max_depth']}")
            print(f"  Moyenne: {self.metrics['avg_depth']:.2f}")
            print(f"  Minimum: {self.metrics['min_depth']}")
        
        if 'node_counts' in self.metrics:
            print(f"\nDistribution des nœuds:")
            counts = self.metrics['node_counts']
            print(f"  Réalisables (entiers): {counts.get('feasible', 0)}")
            print(f"  Non réalisables: {counts.get('infeasible', 0)}")
            print(f"  Élagués: {counts.get('pruned', 0)}")
            print(f"  Fractionnaires: {counts.get('fractional', 0)}")
            print(f"  Non explorés: {counts.get('unexplored', 0)}")
        
        # Efficacité
        if self.metrics.get('nodes_explored', 0) > 0:
            efficiency = self.metrics.get('feasible', 0) / self.metrics['nodes_explored']
            print(f"\nEfficacité: {efficiency*100:.2f}% (solutions/nœuds explorés)")
        
        print("="*60 + "\n")


def compare_all_strategies(c: List[float], A: List[List[float]], b: List[float],
                           constraint_types: List[str], var_types: List[str],
                           problem_type: str = 'max', max_nodes: int = 1000) -> Dict:
    """
    Compare les performances de toutes les stratégies.
    
    Args:
        c, A, b, constraint_types, var_types, problem_type: Paramètres du problème
        max_nodes: Nombre maximum de nœuds
        
    Returns:
        Dictionnaire avec les résultats de chaque stratégie
    """
    strategies = ['dfs', 'bfs', 'best-first']
    results = {}
    
    print("="*60)
    print("COMPARAISON COMPLÈTE DES STRATÉGIES")
    print("="*60)
    
    for strategy in strategies:
        print(f"\n--- Analyse de la stratégie: {strategy.upper()} ---")
        bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type)
        analyzer = PerformanceAnalyzer(bb)
        metrics = analyzer.analyze(max_nodes=max_nodes, strategy=strategy)
        results[strategy] = metrics
        analyzer.print_report()
    
    return results


def print_strategy_comparison(results: Dict):
    """
    Affiche un tableau comparatif des stratégies.
    
    Args:
        results: Résultats de compare_all_strategies()
    """
    print("\n" + "="*80)
    print("TABLEAU COMPARATIF DES STRATÉGIES")
    print("="*80)
    
    strategies = list(results.keys())
    
    # En-tête
    print(f"\n{'Stratégie':<15} {'Temps (s)':<15} {'Nœuds':<15} {'Profondeur':<15} {'Valeur':<15}")
    print("-"*80)
    
    for strategy in strategies:
        metrics = results[strategy]
        time_val = metrics.get('time', 0)
        nodes = metrics.get('nodes_explored', 0)
        depth = metrics.get('max_depth', 0)
        value = metrics.get('value', 0)
        
        print(f"{strategy.upper():<15} {time_val:<15.4f} {nodes:<15} {depth:<15} {value:<15.4f}")
    
    print("="*80 + "\n")
