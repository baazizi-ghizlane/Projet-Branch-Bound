"""
Interface graphique simplifiée pour le projet Branch & Bound.
Version améliorée avec saisie complète des contraintes.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from branch_and_bound import BranchAndBound
from visualization import visualize_tree
from performance import PerformanceAnalyzer
import threading


class SimpleBranchAndBoundGUI:
    """Interface graphique simplifiée pour Branch & Bound."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🧠 Branch & Bound - Interface Graphique")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f5f5f5')
        
        # Variables
        self.bb = None
        
        self.create_widgets()
    
    def create_widgets(self):
        """Crée l'interface."""
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Frame principal
        main_container = ttk.Frame(self.root, padding="10")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # === TITRE ===
        title_frame = ttk.Frame(main_container)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, text="🧠 Branch & Bound Solver", 
                              font=("Arial", 18, "bold"), bg='#f5f5f5', fg='#2c3e50')
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, text="Résolvez vos problèmes PLNE facilement", 
                                 font=("Arial", 10), bg='#f5f5f5', fg='#7f8c8d')
        subtitle_label.pack()
        
        # === CONTENU PRINCIPAL ===
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Panel gauche - Exemples
        left_panel = ttk.LabelFrame(content_frame, text="📋 Exemples", padding="15")
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_panel.config(width=300)
        
        # Description
        desc_text = tk.Text(left_panel, height=8, wrap=tk.WORD, font=("Arial", 9), 
                           bg='#ffffff', relief=tk.FLAT)
        desc_text.pack(fill=tk.X, pady=(0, 15))
        desc_text.insert(1.0, "Chargez un exemple prédéfini ou créez votre propre problème dans examples.py")
        desc_text.config(state=tk.DISABLED)
        
        # Boutons d'exemples
        button_frame = ttk.Frame(left_panel)
        button_frame.pack(fill=tk.X)
        
        btn1 = tk.Button(button_frame, text="📊 Exemple 1\n(Simple)", 
                        command=self.load_example1, bg='#3498db', fg='white',
                        font=("Arial", 10, "bold"), relief=tk.FLAT, padx=10, pady=10,
                        cursor='hand2')
        btn1.pack(fill=tk.X, pady=5)
        
        btn2 = tk.Button(button_frame, text="📈 Exemple PLNE\n", 
                        command=self.load_example_plne, bg='#9b59b6', fg='white',
                        font=("Arial", 10, "bold"), relief=tk.FLAT, padx=10, pady=10,
                        cursor='hand2')
        btn2.pack(fill=tk.X, pady=5)
        
        btn3 = tk.Button(button_frame, text="🎒 Sac à Dos", 
                        command=self.load_knapsack, bg='#e67e22', fg='white',
                        font=("Arial", 10, "bold"), relief=tk.FLAT, padx=10, pady=10,
                        cursor='hand2')
        btn3.pack(fill=tk.X, pady=5)
        
        # Options de résolution
        options_frame = ttk.LabelFrame(left_panel, text="⚙️ Options", padding="10")
        options_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Label(options_frame, text="Stratégie:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.strategy = tk.StringVar(value="best-first")
        strategy_combo = ttk.Combobox(options_frame, textvariable=self.strategy, 
                                     values=["dfs", "bfs", "best-first"], 
                                     state="readonly", width=12)
        strategy_combo.grid(row=0, column=1, pady=5)
        
        ttk.Label(options_frame, text="Max nœuds:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.max_nodes = tk.IntVar(value=1000)
        ttk.Spinbox(options_frame, from_=10, to=10000, textvariable=self.max_nodes, width=15).grid(row=1, column=1, pady=5)
        
        self.use_heuristic = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Heuristique initiale", 
                       variable=self.use_heuristic).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Bouton résoudre
        solve_btn = tk.Button(left_panel, text="▶️ RÉSOUDRE", 
                             command=self.solve_problem, bg='#27ae60', fg='white',
                             font=("Arial", 12, "bold"), relief=tk.FLAT, padx=20, pady=15,
                             cursor='hand2')
        solve_btn.pack(fill=tk.X, pady=(15, 10))
        
        # Boutons supplémentaires
        extra_frame = ttk.Frame(left_panel)
        extra_frame.pack(fill=tk.X)
        
        viz_btn = tk.Button(extra_frame, text="🌳 Visualiser Arbre", 
                           command=self.visualize_tree, bg='#16a085', fg='white',
                           font=("Arial", 9), relief=tk.FLAT, padx=10, pady=8,
                           cursor='hand2')
        viz_btn.pack(fill=tk.X, pady=2)
        
        clear_btn = tk.Button(extra_frame, text="🗑️ Effacer", 
                             command=self.clear_all, bg='#e74c3c', fg='white',
                             font=("Arial", 9), relief=tk.FLAT, padx=10, pady=8,
                             cursor='hand2')
        clear_btn.pack(fill=tk.X, pady=2)
        
        # Panel droit - Résultats
        right_panel = ttk.Frame(content_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Notebook pour onglets
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Onglet Résultats
        results_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(results_frame, text="📊 Résultats")
        
        self.results_text = scrolledtext.ScrolledText(
            results_frame, wrap=tk.WORD, height=25, font=("Consolas", 10),
            bg='#ffffff', fg='#2c3e50', relief=tk.FLAT, borderwidth=2
        )
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Onglet Performance
        perf_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(perf_frame, text="⚡ Performance")
        
        self.perf_text = scrolledtext.ScrolledText(
            perf_frame, wrap=tk.WORD, height=25, font=("Consolas", 10),
            bg='#ffffff', fg='#2c3e50', relief=tk.FLAT, borderwidth=2
        )
        self.perf_text.pack(fill=tk.BOTH, expand=True)
        
        # Message initial
        self.show_welcome()
    
    def show_welcome(self):
        """Affiche le message de bienvenue."""
        welcome_text = """
╔═══════════════════════════════════════════════════════════╗
║        🧠 BRANCH & BOUND SOLVER - Interface Graphique     ║
╚═══════════════════════════════════════════════════════════╝

Bienvenue ! 🎉

Cette interface vous permet de résoudre des problèmes de 
programmation linéaire en nombres entiers (PLNE) en utilisant 
l'algorithme Branch & Bound.

📋 INSTRUCTIONS:
1. Chargez un exemple prédéfini (gauche)
2. Choisissez votre stratégie de résolution
3. Cliquez sur "RÉSOUDRE"
4. Visualisez les résultats et l'arbre de recherche

💡 Pour créer votre propre problème, modifiez examples.py
   et utilisez-le dans cette interface.

═══════════════════════════════════════════════════════════
        """
        self.results_text.insert(1.0, welcome_text)
        self.results_text.config(state=tk.DISABLED)
    
    def load_example1(self):
        """Charge l'exemple 1."""
        # Max Z = 3x1 + 2x2
        # s.c. x1 + x2 <= 4
        #      x1 <= 2
        
        c = [3, 2]
        A = [[1, 1], [1, 0]]
        b = [4, 2]
        constraint_types = ['<=', '<=']
        var_types = ['int', 'int']
        
        self.bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
        
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "📊 EXEMPLE 1 CHARGÉ\n\n")
        self.results_text.insert(tk.END, "Problème:\n")
        self.results_text.insert(tk.END, "Max Z = 3x1 + 2x2\n")
        self.results_text.insert(tk.END, "Sous contraintes:\n")
        self.results_text.insert(tk.END, "  x1 + x2 ≤ 4\n")
        self.results_text.insert(tk.END, "  x1 ≤ 2\n")
        self.results_text.insert(tk.END, "  x1, x2 entiers ≥ 0\n\n")
        self.results_text.insert(tk.END, "➡️ Cliquez sur 'RÉSOUDRE' pour lancer la résolution.\n")
        self.results_text.config(state=tk.DISABLED)
    
    def load_example_plne(self):
        """Charge l'exemple PLNE."""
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
        
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "📈 EXEMPLE PLNE CHARGÉ\n\n")
        self.results_text.insert(tk.END, "Problème:\n")
        self.results_text.insert(tk.END, "Max Z = 45X1 + 80X2 + 120X3 + 100X4\n")
        self.results_text.insert(tk.END, "Sous contraintes:\n")
        self.results_text.insert(tk.END, "  2X1 + 4X2 + 6X3 + 5X4 ≤ 30\n")
        self.results_text.insert(tk.END, "  3X1 + 2X2 + 5X3 + 4X4 ≤ 25\n")
        self.results_text.insert(tk.END, "  X3 + X4 = 1\n")
        self.results_text.insert(tk.END, "  -X1 - X2 ≤ 1\n")
        self.results_text.insert(tk.END, "  X1, X2 entiers ≥ 0\n")
        self.results_text.insert(tk.END, "  X3, X4 binaires\n\n")
        self.results_text.insert(tk.END, "➡️ Cliquez sur 'RÉSOUDRE' pour lancer la résolution.\n")
        self.results_text.config(state=tk.DISABLED)
    
    def load_knapsack(self):
        """Charge l'exemple sac à dos."""
        c = [60, 100, 120]
        A = [[10, 20, 30]]
        b = [50]
        constraint_types = ['<=']
        var_types = ['bin', 'bin', 'bin']
        
        self.bb = BranchAndBound(c, A, b, constraint_types, var_types, problem_type='max')
        
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "🎒 EXEMPLE SAC À DOS CHARGÉ\n\n")
        self.results_text.insert(tk.END, "Problème:\n")
        self.results_text.insert(tk.END, "Max Z = 60x1 + 100x2 + 120x3\n")
        self.results_text.insert(tk.END, "Sous contraintes:\n")
        self.results_text.insert(tk.END, "  10x1 + 20x2 + 30x3 ≤ 50\n")
        self.results_text.insert(tk.END, "  x1, x2, x3 binaires (0 ou 1)\n\n")
        self.results_text.insert(tk.END, "➡️ Cliquez sur 'RÉSOUDRE' pour lancer la résolution.\n")
        self.results_text.config(state=tk.DISABLED)
    
    def solve_problem(self):
        """Résout le problème."""
        if self.bb is None:
            messagebox.showwarning("Attention", "Veuillez d'abord charger un exemple.")
            return
        
        strategy = self.strategy.get()
        max_nodes = self.max_nodes.get()
        use_heuristic = self.use_heuristic.get()
        
        # Mettre à jour l'interface
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, f"⏳ Résolution en cours avec stratégie {strategy.upper()}...\n")
        self.results_text.insert(tk.END, "Veuillez patienter...\n")
        self.results_text.config(state=tk.DISABLED)
        self.root.update()
        
        # Résoudre dans un thread séparé
        def solve_thread():
            try:
                feasible, solution, value = self.bb.solve(
                    max_nodes=max_nodes, 
                    strategy=strategy, 
                    use_initial_heuristic=use_heuristic
                )
                
                # Afficher les résultats
                self.results_text.config(state=tk.NORMAL)
                self.results_text.delete(1.0, tk.END)
                self.results_text.insert(tk.END, "="*60 + "\n")
                self.results_text.insert(tk.END, "✅ RÉSULTATS DE LA RÉSOLUTION\n")
                self.results_text.insert(tk.END, "="*60 + "\n\n")
                
                if feasible:
                    self.results_text.insert(tk.END, "✓ Solution trouvée!\n\n")
                    self.results_text.insert(tk.END, "📊 Variables de décision:\n")
                    for i, x in enumerate(solution):
                        self.results_text.insert(tk.END, f"   x{i+1} = {x:.4f}\n")
                    self.results_text.insert(tk.END, f"\n💎 Valeur de la fonction objectif: {value:.4f}\n")
                    self.results_text.insert(tk.END, f"\n🌳 Nombre de nœuds explorés: {self.bb.num_nodes_explored}\n")
                    self.results_text.insert(tk.END, f"⚙️ Stratégie utilisée: {strategy.upper()}\n")
                else:
                    self.results_text.insert(tk.END, "✗ Aucune solution trouvée.\n")
                
                # Analyse de performance
                analyzer = PerformanceAnalyzer(self.bb)
                metrics = analyzer.analyze(
                    max_nodes=max_nodes, 
                    strategy=strategy, 
                    use_initial_heuristic=use_heuristic
                )
                
                self.perf_text.config(state=tk.NORMAL)
                self.perf_text.delete(1.0, tk.END)
                self.perf_text.insert(tk.END, "="*60 + "\n")
                self.perf_text.insert(tk.END, "⚡ ANALYSE DE PERFORMANCE\n")
                self.perf_text.insert(tk.END, "="*60 + "\n\n")
                self.perf_text.insert(tk.END, f"⏱️ Temps d'exécution: {metrics.get('time', 0):.4f} secondes\n")
                self.perf_text.insert(tk.END, f"🌳 Nœuds explorés: {metrics.get('nodes_explored', 0)}\n")
                self.perf_text.insert(tk.END, f"📈 Total de nœuds créés: {metrics.get('total_nodes', 0)}\n")
                
                if 'max_depth' in metrics:
                    self.perf_text.insert(tk.END, f"📏 Profondeur maximale: {metrics['max_depth']}\n")
                    self.perf_text.insert(tk.END, f"📊 Profondeur moyenne: {metrics.get('avg_depth', 0):.2f}\n")
                
                if 'node_counts' in metrics:
                    self.perf_text.insert(tk.END, f"\n📋 Distribution des nœuds:\n")
                    counts = metrics['node_counts']
                    self.perf_text.insert(tk.END, f"   ✓ Réalisables (entiers): {counts.get('feasible', 0)}\n")
                    self.perf_text.insert(tk.END, f"   ✗ Non réalisables: {counts.get('infeasible', 0)}\n")
                    self.perf_text.insert(tk.END, f"   ✂ Élagués: {counts.get('pruned', 0)}\n")
                    self.perf_text.insert(tk.END, f"   ➗ Fractionnaires: {counts.get('fractional', 0)}\n")
                
                self.results_text.config(state=tk.DISABLED)
                self.perf_text.config(state=tk.DISABLED)
                
            except Exception as e:
                self.results_text.config(state=tk.NORMAL)
                self.results_text.insert(tk.END, f"\n❌ Erreur: {str(e)}\n")
                self.results_text.config(state=tk.DISABLED)
                messagebox.showerror("Erreur", f"Erreur lors de la résolution: {str(e)}")
        
        thread = threading.Thread(target=solve_thread)
        thread.daemon = True
        thread.start()
    
    def visualize_tree(self):
        """Visualise l'arbre."""
        if self.bb is None or not self.bb.all_nodes:
            messagebox.showwarning("Attention", "Résolvez d'abord un problème pour visualiser l'arbre.")
            return
        
        try:
            visualize_tree(self.bb, title="Arbre Branch & Bound")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la visualisation: {str(e)}")
    
    def clear_all(self):
        """Efface tout."""
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.config(state=tk.DISABLED)
        
        self.perf_text.config(state=tk.NORMAL)
        self.perf_text.delete(1.0, tk.END)
        self.perf_text.config(state=tk.DISABLED)
        
        self.bb = None
        self.show_welcome()


def main():
    """Point d'entrée principal."""
    root = tk.Tk()
    app = SimpleBranchAndBoundGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
