import numpy as np
from typing import List, Tuple, Optional, Union, Dict, Any
import math
from copy import deepcopy
from dataclasses import dataclass, field
import pulp
from enum import Enum
import heapq
from collections import deque

class NodeType(Enum):
    """Type de noeud dans l'arbre de Branch and Bound"""
    FRACTIONAL = 1
    FEASIBLE = 2
    INFEASIBLE = 3
    PRUNED = 4


@dataclass
class Node:
    """
    Représente un noeud dans l'arbre de recherche Branch and Bound.
    """
    constraints: List[Tuple[List[float], str, float]]  # Contraintes supplémentaires
    parent: Optional['Node'] = None
    depth: int = 0
    var_to_branch: Optional[int] = None
    branch_value: Optional[float] = None
    is_left_child: Optional[bool] = None
    node_id: int = 0  # ID unique pour la visualisation
    
    # Résultats de la relaxation
    solution: Optional[Dict[str, float]] = None
    value: Optional[float] = None
    status: Optional[NodeType] = None
    
    def __post_init__(self):
        if self.parent is not None:
            self.depth = self.parent.depth + 1
    
    def __lt__(self, other):
        """Comparaison pour Best-First (par valeur de relaxation)"""
        if self.value is None:
            return True
        if other.value is None:
            return False
        return self.value < other.value
    
class BranchAndBound:
    """
    Implémentation de l'algorithme Branch and Bound pour la résolution
    de problèmes de programmation linéaire en nombres entiers.
    """
    
    def __init__(self, c: List[float], A: List[List[float]], b: List[float], 
                 constraint_types: List[str], var_types: List[str] = None, 
                 problem_type: str = 'max', epsilon: float = 1e-6):
        """
        Initialise le solveur Branch and Bound.
        
        Args:
            c: Coefficients de la fonction objectif
            A: Matrice des contraintes
            b: Second membre des contraintes
            constraint_types: Types de contraintes ('<=', '>=', '=')
            var_types: Types des variables ('int', 'bin', 'cont')
            problem_type: 'max' pour maximisation, 'min' pour minimisation
            epsilon: Tolérance pour les comparaisons numériques
        """
        self.c = np.array(c, dtype=float)
        self.A = np.array(A, dtype=float)
        self.b = np.array(b, dtype=float)
        self.constraint_types = constraint_types
        self.problem_type = problem_type.lower()
        self.epsilon = epsilon
        self.num_vars = len(c)
        
        # Par défaut, toutes les variables sont supposées entières
        self.var_types = var_types if var_types else ['int'] * self.num_vars
        
        # Vérification des dimensions
        if len(self.A) != len(self.b) or len(self.A) != len(self.constraint_types):
            raise ValueError("Dimensions incohérentes entre A, b et constraint_types")
        
        if self.num_vars != len(self.A[0]):
            raise ValueError("Le nombre de colonnes de A doit correspondre à la longueur de c")
            
        if self.problem_type not in ['min', 'max']:
            raise ValueError("Le type de problème doit être 'min' ou 'max'")
            
        # Meilleure solution trouvée
        self.best_solution = None
        self.best_value = -math.inf if self.problem_type == 'max' else math.inf
        self.num_nodes_explored = 0
        
        # Suivi de l'arbre pour visualisation
        self.all_nodes: List[Node] = []
        self.next_node_id = 0
        self.root_node: Optional[Node] = None
    
    def create_lp_problem(self, node: Node) -> pulp.LpProblem:
        """Crée un problème LP à partir du noeud courant."""
        # Création du problème
        if self.problem_type == 'max':
            prob = pulp.LpProblem("BranchAndBound", pulp.LpMaximize)
        else:
            prob = pulp.LpProblem("BranchAndBound", pulp.LpMinimize)
        
        # Création des variables
        vars_lp = []
        for i in range(self.num_vars):
            var_type = self.var_types[i]
            if var_type == 'bin':
                var = pulp.LpVariable(f"x{i}", 0, 1, pulp.LpContinuous)
            elif var_type == 'int':
                var = pulp.LpVariable(f"x{i}", 0, None, pulp.LpContinuous)
            else:  # 'cont'
                var = pulp.LpVariable(f"x{i}", 0, None, pulp.LpContinuous)
            vars_lp.append(var)
        
        # Fonction objectif
        prob += pulp.lpSum([self.c[i] * vars_lp[i] for i in range(self.num_vars)])
        
        # Contraintes originales
        for i in range(len(self.A)):
            lhs = pulp.lpSum([self.A[i][j] * vars_lp[j] for j in range(self.num_vars)])
            rhs = self.b[i]
            
            if self.constraint_types[i] == '<=':
                prob += (lhs <= rhs, f"original_constraint_{i}")
            elif self.constraint_types[i] == '>=':
                prob += (lhs >= rhs, f"original_constraint_{i}")
            else:  # '='
                prob += (lhs == rhs, f"original_constraint_{i}")
        
        # Contraintes de branchement
        for i, (coeffs, op, rhs) in enumerate(node.constraints):
            lhs = pulp.lpSum([coeffs[j] * vars_lp[j] for j in range(self.num_vars)])
            
            if op == '<=':
                prob += (lhs <= rhs, f"branch_constraint_{i}")
            elif op == '>=':
                prob += (lhs >= rhs, f"branch_constraint_{i}")
            else:  # '='
                prob += (lhs == rhs, f"branch_constraint_{i}")
        
        return prob, vars_lp
    
    def solve_relaxation(self, node: Node) -> Tuple[bool, Dict[str, float], float]:
        """
        Résout la relaxation linéaire du problème.
        
        Args:
            node: Noeud à résoudre
            
        Returns:
            Tuple (faisable, solution, valeur)
        """
        try:
            # Création du problème LP
            prob, vars_lp = self.create_lp_problem(node)
            
            # Résolution
            prob.solve(pulp.PULP_CBC_CMD(msg=False))
            
            if pulp.LpStatus[prob.status] == 'Optimal':
                # Récupération de la solution
                solution = {var.name: var.value() for var in vars_lp}
                value = pulp.value(prob.objective)
                return True, solution, value
            else:
                return False, {}, 0.0
                
        except Exception as e:
            print(f"Erreur lors de la résolution: {e}")
            return False, {}, 0.0
    
    def is_integer_solution(self, solution: Dict[str, float]) -> bool:
        """Vérifie si une solution est entière pour les variables entières."""
        for var_name, value in solution.items():
            var_idx = int(var_name[1:])  # Extrait l'indice de la variable (x0 -> 0, x1 -> 1, etc.)
            if self.var_types[var_idx] in ['int', 'bin'] and not math.isclose(value, round(value), abs_tol=self.epsilon):
                return False
        return True
    
    def select_branching_variable(self, solution: Dict[str, float]) -> Tuple[int, float]:
        """
        Sélectionne une variable de branchement en utilisant la règle du plus grand écart fractionnaire.
        
        Returns:
            Tuple (index de la variable, valeur fractionnaire)
        """
        max_frac = -1
        selected_var = -1
        selected_value = 0
        
        for var_name, value in solution.items():
            var_idx = int(var_name[1:])  # Extrait l'indice de la variable
            
            # On ne branche que sur les variables entières non entières
            if self.var_types[var_idx] in ['int', 'bin']:
                frac = abs(round(value) - value)
                if frac > self.epsilon and frac > max_frac:
                    max_frac = frac
                    selected_var = var_idx
                    selected_value = value
        
        return selected_var, selected_value
    
    def update_best_solution(self, solution: Dict[str, float], value: float):
        """Met à jour la meilleure solution trouvée si nécessaire."""
        if self.problem_type == 'max' and value > self.best_value:
            self.best_value = value
            self.best_solution = solution
        elif self.problem_type == 'min' and value < self.best_value:
            self.best_value = value
            self.best_solution = solution
    
    def should_prune(self, value: float) -> bool:
        """Détermine si un noeud doit être élagué."""
        if self.best_solution is None:
            return False
            
        if self.problem_type == 'max':
            return value <= self.best_value
        else:  # min
            return value >= self.best_value
    
    def get_initial_solution(self) -> Optional[Dict[str, float]]:
        """
        Génère une solution initiale heuristique en arrondissant la solution
        de la relaxation LP initiale.
        
        Returns:
            Solution initiale (dict) ou None si non trouvée
        """
        try:
            # Résoudre la relaxation initiale
            root_node = Node(constraints=[], node_id=self.next_node_id)
            self.next_node_id += 1
            prob, vars_lp = self.create_lp_problem(root_node)
            prob.solve(pulp.PULP_CBC_CMD(msg=False))
            
            if pulp.LpStatus[prob.status] == 'Optimal':
                solution = {var.name: var.value() for var in vars_lp}
                # Arrondir vers le bas pour les variables entières
                rounded_solution = {}
                for var_name, value in solution.items():
                    var_idx = int(var_name[1:])
                    if self.var_types[var_idx] in ['int', 'bin']:
                        rounded_solution[var_name] = math.floor(value) if value >= 0 else math.ceil(value)
                    else:
                        rounded_solution[var_name] = value
                
                # Vérifier si la solution arrondie est réalisable
                if self._check_feasibility(rounded_solution):
                    return rounded_solution
        except Exception:
            pass
        return None
    
    def _check_feasibility(self, solution: Dict[str, float]) -> bool:
        """Vérifie si une solution satisfait les contraintes."""
        solution_array = np.zeros(self.num_vars)
        for var_name, value in solution.items():
            var_idx = int(var_name[1:])
            solution_array[var_idx] = value
        
        # Vérifier les contraintes originales
        for i in range(len(self.A)):
            lhs = np.dot(self.A[i], solution_array)
            rhs = self.b[i]
            
            if self.constraint_types[i] == '<=':
                if lhs > rhs + self.epsilon:
                    return False
            elif self.constraint_types[i] == '>=':
                if lhs < rhs - self.epsilon:
                    return False
            else:  # '='
                if abs(lhs - rhs) > self.epsilon:
                    return False
        
        # Vérifier les bornes des variables
        for var_name, value in solution.items():
            var_idx = int(var_name[1:])
            if value < -self.epsilon:
                return False
            if self.var_types[var_idx] == 'bin' and value > 1 + self.epsilon:
                return False
        
        return True
    
    def solve(self, max_nodes: int = 1000, strategy: str = 'dfs', 
               use_initial_heuristic: bool = True) -> Tuple[bool, Optional[np.ndarray], float]:
        """
        Résout le problème PLNE en utilisant l'algorithme Branch and Bound.
        
        Args:
            max_nodes: Nombre maximum de noeuds à explorer
            strategy: Stratégie de parcours ('dfs', 'bfs', 'best-first')
            use_initial_heuristic: Utiliser une solution initiale heuristique
            
        Returns:
            Tuple (faisable, solution, valeur)
        """
        # Réinitialisation
        self.best_solution = None
        self.best_value = -math.inf if self.problem_type == 'max' else math.inf
        self.num_nodes_explored = 0
        self.all_nodes = []
        self.next_node_id = 0
        
        # Solution initiale heuristique
        if use_initial_heuristic:
            initial_solution = self.get_initial_solution()
            if initial_solution:
                initial_value = sum(self.c[i] * initial_solution[f"x{i}"] for i in range(self.num_vars))
                self.update_best_solution(initial_solution, initial_value)
        
        # Initialiser la structure de données selon la stratégie
        if strategy == 'dfs':
            queue = deque()  # Stack pour DFS
        elif strategy == 'bfs':
            queue = deque()  # Queue pour BFS
        elif strategy == 'best-first':
            queue = []  # Heap pour Best-First
        else:
            raise ValueError(f"Stratégie inconnue: {strategy}. Utilisez 'dfs', 'bfs' ou 'best-first'")
        
        # Noeud racine (pas de contraintes supplémentaires)
        root_node = Node(constraints=[], node_id=self.next_node_id)
        self.next_node_id += 1
        self.root_node = root_node
        self.all_nodes.append(root_node)
        
        if strategy == 'best-first':
            heapq.heappush(queue, (self._get_priority(root_node, strategy), root_node))
        else:
            queue.append(root_node)
        
        while queue and self.num_nodes_explored < max_nodes:
            # Prendre le prochain noeud selon la stratégie
            if strategy == 'best-first':
                _, node = heapq.heappop(queue)
            elif strategy == 'dfs':
                node = queue.pop()  # LIFO
            else:  # bfs
                node = queue.popleft()  # FIFO
            
            self.num_nodes_explored += 1
            
            # Résoudre la relaxation
            is_feasible, solution, value = self.solve_relaxation(node)
            
            # Mettre à jour le noeud
            node.solution = solution
            node.value = value
            
            # Vérifier la faisabilité
            if not is_feasible:
                node.status = NodeType.INFEASIBLE
                continue
            
            # Vérifier l'élagage par borne
            if self.should_prune(value):
                node.status = NodeType.PRUNED
                continue
                
            # Vérifier si la solution est entière
            if self.is_integer_solution(solution):
                node.status = NodeType.FEASIBLE
                self.update_best_solution(solution, value)
                continue
                
            # Sélectionner une variable de branchement
            node.status = NodeType.FRACTIONAL
            branch_var, branch_value = self.select_branching_variable(solution)
            
            if branch_var == -1:
                continue  # Aucune variable de branchement trouvée (ne devrait pas arriver)
            
            # Créer les nouveaux noeuds
            floor_v = math.floor(branch_value)
            ceil_v = math.ceil(branch_value)
            
            # Noeud avec x_i <= floor(v)
            new_constraints_1 = deepcopy(node.constraints)
            new_constraints_1.append(([1 if i == branch_var else 0 for i in range(self.num_vars)], '<=', floor_v))
            node1 = Node(constraints=new_constraints_1, parent=node, var_to_branch=branch_var, 
                        branch_value=floor_v, is_left_child=True, node_id=self.next_node_id)
            self.next_node_id += 1
            self.all_nodes.append(node1)
            
            # Noeud avec x_i >= ceil(v)
            new_constraints_2 = deepcopy(node.constraints)
            new_constraints_2.append(([1 if i == branch_var else 0 for i in range(self.num_vars)], '>=', ceil_v))
            node2 = Node(constraints=new_constraints_2, parent=node, var_to_branch=branch_var, 
                        branch_value=ceil_v, is_left_child=False, node_id=self.next_node_id)
            self.next_node_id += 1
            self.all_nodes.append(node2)
            
            # Ajouter les noeuds selon la stratégie
            if strategy == 'best-first':
                heapq.heappush(queue, (self._get_priority(node1, strategy), node1))
                heapq.heappush(queue, (self._get_priority(node2, strategy), node2))
            else:
                queue.append(node1)
                queue.append(node2)
        
        # Retourner la meilleure solution trouvée
        if self.best_solution is not None:
            # Convertir la solution en format numpy array ordonné
            solution_array = np.zeros(self.num_vars)
            for var_name, value in self.best_solution.items():
                var_idx = int(var_name[1:])  # Extrait l'indice de la variable
                solution_array[var_idx] = value
                
            return True, solution_array, self.best_value
        else:
            return False, None, 0.0
    
    def _get_priority(self, node: Node, strategy: str) -> float:
        """Calcule la priorité d'un noeud pour Best-First."""
        if strategy == 'best-first':
            # Pour maximisation: priorité négative (plus grande valeur = meilleure)
            # Pour minimisation: priorité positive (plus petite valeur = meilleure)
            if node.value is None:
                return math.inf if self.problem_type == 'max' else -math.inf
            return -node.value if self.problem_type == 'max' else node.value
        return 0.0

def print_solution(feasible: bool, solution: Optional[np.ndarray], value: float):
    """
    Affiche la solution de manière lisible.
    
    Args:
        feasible: Si le problème a une solution réalisable
        solution: Vecteur solution
        value: Valeur de la fonction objectif
    """
    if not feasible or solution is None:
        print("Aucune solution entière réalisable trouvée.")
        return
    
    print("\n=== Solution optimale trouvée ===")
    print("Variables de décision :")
    for i, x in enumerate(solution):
        print(f"  x{i+1} = {x:.4f}")
    print(f"\nValeur de la fonction objectif : {value:.4f}")
    
    # Vérification de l'intégralité
    is_integer = all(abs(round(x) - x) < 1e-6 for x in solution)
    if is_integer:
        print("La solution est entière.")
    else:
        print("Attention : la solution n'est pas entière.")
