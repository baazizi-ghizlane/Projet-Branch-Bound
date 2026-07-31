"""
Interface graphique pour le projet Branch & Bound.
Utilise Tkinter pour une interface interactive.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import numpy as np
from branch_and_bound import BranchAndBound, print_solution, NodeType
from visualization import visualize_tree, plot_solution_comparison
from comparison import compare_methods, solve_lp_relaxation
from performance import PerformanceAnalyzer
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading


class BranchAndBoundGUI:
    """Interface graphique pour Branch & Bound."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Projet Branch & Bound - Interface Graphique")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Variables
        self.bb = None
        self.results = None
        
        # Créer l'interface
        self.create_widgets()
        
    def create_widgets(self):
        """Crée tous les widgets de l'interface."""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configuration du grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # === PANEL GAUCHE : Entrée des données ===
        left_panel = ttk.LabelFrame(main_frame, text="Paramètres du Problème", padding="10")
        left_panel.grid(row=0, column=0, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Type de problème
        ttk.Label(left_panel, text="Type de problème:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.problem_type = tk.StringVar(value="max")
        ttk.Radiobutton(left_panel, text="Maximisation", variable=self.problem_type, value="max").grid(row=0, column=1, sticky=tk.W)
        ttk.Radiobutton(left_panel, text="Minimisation", variable=self.problem_type, value="min").grid(row=0, column=2, sticky=tk.W)
        
        # Nombre de variables
        ttk.Label(left_panel, text="Nombre de variables:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.num_vars = tk.IntVar(value=2)
        num_vars_spin = ttk.Spinbox(left_panel, from_=1, to=10, textvariable=self.num_vars, width=10, command=self.update_var_inputs)
        num_vars_spin.grid(row=1, column=1, sticky=tk.W)
        
        # Fonction objectif
        obj_frame = ttk.LabelFrame(left_panel, text="Fonction objectif (coefficients c)", padding="5")
        obj_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        self.objective_frame = ttk.Frame(obj_frame)
        self.objective_frame.pack(fill=tk.BOTH, expand=True)
        self.objective_entries = []
        
        # Contraintes
        constraint_frame = ttk.LabelFrame(left_panel, text="Contraintes (A x ≤/≥/= b)", padding="5")
        constraint_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Header pour contraintes
        header_frame = ttk.Frame(constraint_frame)
        header_frame.pack(fill=tk.X)
        
        # Types de variables
        var_types_frame = ttk.LabelFrame(left_panel, text="Types de variables", padding="5")
        var_types_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        self.var_types_frame = ttk.Frame(var_types_frame)
        self.var_types_frame.pack(fill=tk.BOTH, expand=True)
        self.var_types_vars = []
        
        # Options de résolution
        options_frame = ttk.LabelFrame(left_panel, text="Options de résolution", padding="5")
        options_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(options_frame, text="Stratégie:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.strategy = tk.StringVar(value="dfs")
        strategy_combo = ttk.Combobox(options_frame, textvariable=self.strategy, 
                                     values=["dfs", "bfs", "best-first"], state="readonly", width=15)
        strategy_combo.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(options_frame, text="Max nœuds:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.max_nodes = tk.IntVar(value=1000)
        ttk.Spinbox(options_frame, from_=10, to=10000, textvariable=self.max_nodes, width=15).grid(row=1, column=1, sticky=tk.W, padx=5)
        
        self.use_heuristic = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Utiliser heuristique initiale", 
                       variable=self.use_heuristic).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Boutons
        button_frame = ttk.Frame(left_panel)
        button_frame.grid(row=6, column=0, columnspan=3, pady=20)
        
        ttk.Button(button_frame, text="Résoudre", command=self.solve_problem, width=20).pack(pady=5)
        ttk.Button(button_frame, text="Exemple 1", command=self.load_example1, width=20).pack(pady=5)
        ttk.Button(button_frame, text="Exemple PLNE", command=self.load_example_plne, width=20).pack(pady=5)
        ttk.Button(button_frame, text="Visualiser arbre", command=self.visualize_tree, width=20).pack(pady=5)
        ttk.Button(button_frame, text="Comparer avec LP", command=self.compare_with_lp, width=20).pack(pady=5)
        ttk.Button(button_frame, text="Effacer", command=self.clear_all, width=20).pack(pady=5)
        
        # === PANEL DROIT : Résultats ===
        right_panel = ttk.Frame(main_frame)
        right_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_panel.columnconfigure(0, weight=1)
        right_panel.rowconfigure(0, weight=1)
        
        # Notebook pour onglets
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Onglet Résultats
        results_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(results_frame, text="Résultats")
        
        self.results_text = scrolledtext.ScrolledText(results_frame, wrap=tk.WORD, height=30, font=("Courier", 10))
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Onglet Performance
        perf_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(perf_frame, text="Performance")
        
        self.perf_text = scrolledtext.ScrolledText(perf_frame, wrap=tk.WORD, height=30, font=("Courier", 10))
        self.perf_text.pack(fill=tk.BOTH, expand=True)
        
        # Initialiser les entrées
        self.update_var_inputs()
        
    def update_var_inputs(self):
        """Met à jour les champs de saisie selon le nombre de variables."""
        n = self.num_vars.get()
        
        # Mettre à jour la fonction objectif
        for widget in self.objective_frame.winfo_children():
            widget.destroy()
        self.objective_entries = []
        
        for i in range(n):
            ttk.Label(self.objective_frame, text=f"c{i+1}:").grid(row=0, column=i, padx=5, pady=5)
            entry = ttk.Entry(self.objective_frame, width=8)
            entry.grid(row=1, column=i, padx=5, pady=5)
            if i < 2:
                entry.insert(0, ["3", "2"][i])
            self.objective_entries.append(entry)
        
        # Mettre à jour les types de variables
        for widget in self.var_types_frame.winfo_children():
            widget.destroy()
        self.var_types_vars = []
        
        for i in range(n):
            ttk.Label(self.var_types_frame, text=f"x{i+1}:").grid(row=0, column=i*2, padx=5, pady=5)
            var_type = tk.StringVar(value="int")
            combo = ttk.Combobox(self.var_types_frame, textvariable=var_type, 
                               values=["int", "bin", "cont"], state="readonly", width=8)
            combo.grid(row=1, column=i*2, padx=5, pady=5)
            self.var_types_vars.append(var_type)
    
    def get_inputs(self):
        """Récupère les valeurs saisies."""
        try:
            n = self.num_vars.get()
            
            # Coefficients de la fonction objectif
            c = []
            for entry in self.objective_entries:
                value = entry.get().strip()
                if not value:
                    raise ValueError("Veuillez remplir tous les coefficients de la fonction objectif")
                c.append(float(value))
            
            # Types de variables
            var_types = [var.get() for var in self.var_types_vars]
            
            return c, var_types, n
        except ValueError as e:
            messagebox.showerror("Erreur", f"Erreur dans les données saisies: {str(e)}")
            return None, None, None
    
    def solve_problem(self):
        """Résout le problème."""
        c, var_types, n = self.get_inputs()
        if c is None:
            return
        
        # Pour cette version simplifiée, on utilise un exemple prédéfini
        # Dans une version complète, on ajouterait une interface pour saisir les contraintes
        messagebox.showinfo("Information", 
                          "Interface simplifiée. Utilisez les exemples ou consultez examples.py pour voir comment définir les contraintes.")
        
        # Utiliser l'exemple 1 par défaut
        self.load_example1()
        self.actually_solve()
    
    def actually_solve(self):
        """Résout réellement le problème (méthode interne)."""
        if self.bb is None:
            return
        
        strategy = self.strategy.get()
        max_nodes = self.max_nodes.get()
        use_heuristic = self.use_heuristic.get()
        
        # Afficher le message de résolution
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, f"Résolution en cours avec stratégie {strategy.upper()}...\n")
        self.results_text.update()
        
        # Résoudre dans un thread séparé pour ne pas bloquer l'interface
        def solve_thread():
            try:
                feasible, solution, value = self.bb.solve(max_nodes=max_nodes, strategy=strategy, use_initial_heuristic=use_heuristic)
                
                # Afficher les résultats
                self.results_text.delete(1.0, tk.END)
                self.results_text.insert(tk.END, "="*60 + "\n")
                self.results_text.insert(tk.END, "RÉSULTATS DE LA RÉSOLUTION\n")
                self.results_text.insert(tk.END, "="*60 + "\n\n")
                
                if feasible:
                    self.results_text.insert(tk.END, f"✓ Solution trouvée!\n\n")
                    self.results_text.insert(tk.END, "Variables de décision:\n")
                    for i, x in enumerate(solution):
                        self.results_text.insert(tk.END, f"  x{i+1} = {x:.4f}\n")
                    self.results_text.insert(tk.END, f"\nValeur de la fonction objectif: {value:.4f}\n")
                    self.results_text.insert(tk.END, f"\nNombre de nœuds explorés: {self.bb.num_nodes_explored}\n")
                    self.results_text.insert(tk.END, f"Stratégie utilisée: {strategy.upper()}\n")
                else:
                    self.results_text.insert(tk.END, "✗ Aucune solution trouvée.\n")
                
                # Analyse de performance
                analyzer = PerformanceAnalyzer(self.bb)
                metrics = analyzer.analyze(max_nodes=max_nodes, strategy=strategy, use_initial_heuristic=use_heuristic)
                
                self.perf_text.delete(1.0, tk.END)
                self.perf_text.insert(tk.END, "="*60 + "\n")
                self.perf_text.insert(tk.END, "ANALYSE DE PERFORMANCE\n")
                self.perf_text.insert(tk.END, "="*60 + "\n\n")
                self.perf_text.insert(tk.END, f"Temps d'exécution: {metrics.get('time', 0):.4f} secondes\n")
                self.perf_text.insert(tk.END, f"Nœuds explorés: {metrics.get('nodes_explored', 0)}\n")
                self.perf_text.insert(tk.END, f"Total de nœuds créés: {metrics.get('total_nodes', 0)}\n")
                if 'max_depth' in metrics:
                    self.perf_text.insert(tk.END, f"Profondeur maximale: {metrics['max_depth']}\n")
                if 'node_counts' in metrics:
                    self.perf_text.insert(tk.END, f"\nDistribution des nœuds:\n")
                    counts = metrics['node_counts']
                    self.perf_text.insert(tk.END, f"  Réalisables: {counts.get('feasible', 0)}\n")
                    self.perf_text.insert(tk.END, f"  Non réalisables: {counts.get('infeasible', 0)}\n")
                    self.perf_text.insert(tk.END, f"  Élagués: {counts.get('pruned', 0)}\n")
                    self.perf_text.insert(tk.END, f"  Fractionnaires: {counts.get('fractional', 0)}\n")
                
                self.results = (feasible, solution, value)
                
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de la résolution: {str(e)}")
                self.results_text.insert(tk.END, f"\nErreur: {str(e)}\n")
        
        thread = threading.Thread(target=solve_thread)
        thread.daemon = True
        thread.start()
    
    def load_example1(self):
        """Charge l'exemple 1."""
        # Max Z = 3x1 + 2x2
        # s.c. x1 + x2 <= 4
        #      x1 <= 2
        #      x1, x2 entiers >= 0
        
        self.problem_type.set("max")
        self.num_vars.set(2)
        self.update_var_inputs()
        
        # Remplir les coefficients
        self.objective_entries[0].delete(0, tk.END)
        self.objective_entries[0].insert(0, "3")
        self.objective_entries[1].delete(0, tk.END)
        self.objective_entries[1].insert(0, "2")
        
        # Créer le problème
        c = [3, 2]
        A = [[1, 1], [1, 0]]
        b = [4, 2]
        constraint_types = ['<=', '<=']
        var_types = ['int', 'int']
        
        self.bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
        
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Exemple 1 chargé:\n")
        self.results_text.insert(tk.END, "Max Z = 3x1 + 2x2\n")
        self.results_text.insert(tk.END, "s.c. x1 + x2 ≤ 4\n")
        self.results_text.insert(tk.END, "     x1 ≤ 2\n")
        self.results_text.insert(tk.END, "     x1, x2 entiers ≥ 0\n\n")
        self.results_text.insert(tk.END, "Cliquez sur 'Résoudre' pour lancer la résolution.\n")
        
        self.actually_solve()
    
    def load_example_plne(self):
        """Charge l'exemple PLNE de l'image."""
        # Max Z = 45X1 + 80X2 + 120X3 + 100X4
        # s.c. 2X1 + 4X2 + 6X3 + 5X4 <= 30
        #      3X1 + 2X2 + 5X3 + 4X4 <= 25
        #      X3 + X4 = 1
        #      -X1 - X2 <= 1
        
        self.problem_type.set("max")
        self.num_vars.set(4)
        self.update_var_inputs()
        
        # Remplir les coefficients
        coeffs = ["45", "80", "120", "100"]
        for i, entry in enumerate(self.objective_entries):
            entry.delete(0, tk.END)
            entry.insert(0, coeffs[i])
        
        # Types de variables
        var_types_list = ["int", "int", "bin", "bin"]
        for i, var_type in enumerate(self.var_types_vars):
            var_type.set(var_types_list[i])
        
        # Créer le problème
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
        
        self.bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
        
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Exemple PLNE chargé:\n")
        self.results_text.insert(tk.END, "Max Z = 45X1 + 80X2 + 120X3 + 100X4\n")
        self.results_text.insert(tk.END, "s.c. 2X1 + 4X2 + 6X3 + 5X4 ≤ 30\n")
        self.results_text.insert(tk.END, "     3X1 + 2X2 + 5X3 + 4X4 ≤ 25\n")
        self.results_text.insert(tk.END, "     X3 + X4 = 1\n")
        self.results_text.insert(tk.END, "     -X1 - X2 ≤ 1\n\n")
        self.results_text.insert(tk.END, "Cliquez sur 'Résoudre' pour lancer la résolution.\n")
        
        self.actually_solve()
    
    def visualize_tree(self):
        """Visualise l'arbre B&B."""
        if self.bb is None or not self.bb.all_nodes:
            messagebox.showwarning("Attention", "Résolvez d'abord un problème pour visualiser l'arbre.")
            return
        
        try:
            visualize_tree(self.bb, title="Arbre Branch & Bound")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la visualisation: {str(e)}")
    
    def compare_with_lp(self):
        """Compare avec la relaxation LP."""
        if self.bb is None:
            messagebox.showwarning("Attention", "Charguez d'abord un exemple.")
            return
        
        try:
            # Pour simplifier, on utilise les données du problème actuel
            # Dans une version complète, on extrairait les données de self.bb
            messagebox.showinfo("Information", 
                              "Fonctionnalité de comparaison disponible. Utilisez comparison.py pour des comparaisons détaillées.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
    def clear_all(self):
        """Efface tous les résultats."""
        self.results_text.delete(1.0, tk.END)
        self.perf_text.delete(1.0, tk.END)
        self.bb = None
        self.results = None


def main():
    """Fonction principale."""
    root = tk.Tk()
    app = BranchAndBoundGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
