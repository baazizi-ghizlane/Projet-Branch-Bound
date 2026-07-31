"""
Tests unitaires pour le projet Branch & Bound.
"""

import unittest
import numpy as np
from branch_and_bound import BranchAndBound, Node, NodeType
from comparison import solve_lp_relaxation, compare_methods
from performance import PerformanceAnalyzer


class TestBranchAndBound(unittest.TestCase):
    """Tests pour la classe BranchAndBound."""
    
    def setUp(self):
        """Configuration initiale pour les tests."""
        # Exemple simple
        self.c = [3, 2]
        self.A = [[1, 1], [1, 0]]
        self.b = [4, 2]
        self.constraint_types = ['<=', '<=']
        self.var_types = ['int', 'int']
    
    def test_initialization(self):
        """Test de l'initialisation."""
        bb = BranchAndBound(self.c, self.A, self.b, self.constraint_types,
                           self.var_types, problem_type='max')
        self.assertEqual(len(bb.c), 2)
        self.assertEqual(bb.problem_type, 'max')
        self.assertEqual(bb.num_vars, 2)
    
    def test_solve_maximization(self):
        """Test de résolution d'un problème de maximisation."""
        bb = BranchAndBound(self.c, self.A, self.b, self.constraint_types,
                           self.var_types, problem_type='max')
        feasible, solution, value = bb.solve(max_nodes=100)
        
        self.assertTrue(feasible)
        self.assertIsNotNone(solution)
        self.assertGreater(value, 0)
        # Solution attendue: x1=2, x2=2, Z=10
        self.assertAlmostEqual(value, 10.0, places=1)
    
    def test_solve_minimization(self):
        """Test de résolution d'un problème de minimisation."""
        c = [1, 1]
        A = [[2, 1], [1, 2]]
        b = [4, 4]
        constraint_types = ['>=', '>=']
        
        bb = BranchAndBound(c, A, b, constraint_types, 
                           var_types=['int', 'int'], problem_type='min')
        feasible, solution, value = bb.solve(max_nodes=100)
        
        self.assertTrue(feasible)
        self.assertIsNotNone(solution)
        # Solution attendue: x1=1, x2=2 ou x1=2, x2=1, Z=3
        self.assertAlmostEqual(value, 3.0, places=1)
    
    def test_dfs_strategy(self):
        """Test de la stratégie DFS."""
        bb = BranchAndBound(self.c, self.A, self.b, self.constraint_types,
                           self.var_types, problem_type='max')
        feasible, solution, value = bb.solve(max_nodes=100, strategy='dfs')
        self.assertTrue(feasible)
        self.assertGreater(bb.num_nodes_explored, 0)
    
    def test_bfs_strategy(self):
        """Test de la stratégie BFS."""
        bb = BranchAndBound(self.c, self.A, self.b, self.constraint_types,
                           self.var_types, problem_type='max')
        feasible, solution, value = bb.solve(max_nodes=100, strategy='bfs')
        self.assertTrue(feasible)
        self.assertGreater(bb.num_nodes_explored, 0)
    
    def test_best_first_strategy(self):
        """Test de la stratégie Best-First."""
        bb = BranchAndBound(self.c, self.A, self.b, self.constraint_types,
                           self.var_types, problem_type='max')
        feasible, solution, value = bb.solve(max_nodes=100, strategy='best-first')
        self.assertTrue(feasible)
        self.assertGreater(bb.num_nodes_explored, 0)
    
    def test_binary_variables(self):
        """Test avec variables binaires."""
        c = [60, 100, 120]
        A = [[10, 20, 30]]
        b = [50]
        constraint_types = ['<=']
        var_types = ['bin', 'bin', 'bin']
        
        bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
        feasible, solution, value = bb.solve(max_nodes=100)
        
        self.assertTrue(feasible)
        # Vérifier que les variables sont binaires
        for x in solution:
            self.assertTrue(x == 0 or x == 1)
    
    def test_initial_heuristic(self):
        """Test de l'heuristique initiale."""
        bb = BranchAndBound(self.c, self.A, self.b, self.constraint_types,
                           self.var_types, problem_type='max')
        initial_solution = bb.get_initial_solution()
        
        # L'heuristique peut retourner None si aucune solution valide
        # Si elle retourne une solution, vérifier qu'elle est réalisable
        if initial_solution is not None:
            self.assertIsInstance(initial_solution, dict)
    
    def test_tree_tracking(self):
        """Test du suivi de l'arbre."""
        bb = BranchAndBound(self.c, self.A, self.b, self.constraint_types,
                           self.var_types, problem_type='max')
        feasible, solution, value = bb.solve(max_nodes=100)
        
        self.assertIsNotNone(bb.root_node)
        self.assertGreater(len(bb.all_nodes), 0)
        self.assertEqual(bb.all_nodes[0].node_id, bb.root_node.node_id)
    
    def test_infeasible_problem(self):
        """Test avec un problème non réalisable."""
        c = [1, 1]
        A = [[1, 0], [0, 1]]
        b = [-1, -1]  # Contraintes impossibles
        constraint_types = ['>=', '>=']
        
        bb = BranchAndBound(c, A, b, constraint_types, 
                           var_types=['int', 'int'], problem_type='min')
        feasible, solution, value = bb.solve(max_nodes=50)
        
        # Le problème peut être non réalisable
        # Si une solution est trouvée, elle doit être valide
        if feasible:
            self.assertIsNotNone(solution)


class TestComparison(unittest.TestCase):
    """Tests pour le module de comparaison."""
    
    def test_lp_relaxation(self):
        """Test de la résolution de relaxation LP."""
        c = [3, 2]
        A = [[1, 1], [1, 0]]
        b = [4, 2]
        constraint_types = ['<=', '<=']
        
        feasible, solution, value = solve_lp_relaxation(c, A, b, constraint_types, 'max')
        self.assertTrue(feasible)
        self.assertIsNotNone(solution)
        self.assertGreater(value, 0)
    
    def test_compare_methods(self):
        """Test de la comparaison B&B vs LP."""
        c = [3, 2]
        A = [[1, 1], [1, 0]]
        b = [4, 2]
        constraint_types = ['<=', '<=']
        var_types = ['int', 'int']
        
        results = compare_methods(c, A, b, constraint_types, var_types,
                                 problem_type='max', max_nodes=100, strategy='dfs')
        
        self.assertIn('lp', results)
        self.assertIn('bb', results)
        self.assertTrue(results['lp']['feasible'])
        self.assertTrue(results['bb']['feasible'])


class TestPerformance(unittest.TestCase):
    """Tests pour le module de performance."""
    
    def test_performance_analyzer(self):
        """Test de l'analyseur de performances."""
        c = [3, 2]
        A = [[1, 1], [1, 0]]
        b = [4, 2]
        constraint_types = ['<=', '<=']
        var_types = ['int', 'int']
        
        bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
        analyzer = PerformanceAnalyzer(bb)
        metrics = analyzer.analyze(max_nodes=100, strategy='dfs')
        
        self.assertIn('time', metrics)
        self.assertIn('nodes_explored', metrics)
        self.assertIn('feasible', metrics)
        self.assertGreater(metrics['nodes_explored'], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
