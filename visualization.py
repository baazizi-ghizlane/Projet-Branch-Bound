"""
Module de visualisation de l'arbre Branch and Bound.
Utilise matplotlib et networkx pour dessiner l'arbre de recherche.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import networkx as nx
from typing import Optional, Dict, List, Tuple
import numpy as np
from branch_and_bound import BranchAndBound, Node, NodeType


def visualize_tree(bb: BranchAndBound, title: str = "Arbre Branch and Bound", 
                   figsize: Tuple[int, int] = (16, 12), save_path: Optional[str] = None):
    """
    Visualise l'arbre de recherche Branch and Bound.
    
    Args:
        bb: Instance de BranchAndBound après résolution
        title: Titre du graphique
        figsize: Taille de la figure
        save_path: Chemin pour sauvegarder l'image (optionnel)
    """
    if not bb.all_nodes:
        print("Aucun nœud à visualiser. Exécutez d'abord solve().")
        return
    
    # Créer le graphe
    G = nx.DiGraph()
    
    # Couleurs selon le type de nœud
    node_colors_map = {
        NodeType.FEASIBLE: '#4CAF50',      # Vert - solution entière réalisable
        NodeType.INFEASIBLE: '#F44336',    # Rouge - non réalisable
        NodeType.PRUNED: '#FF9800',        # Orange - élagué
        NodeType.FRACTIONAL: '#2196F3',    # Bleu - fractionnaire
        None: '#9E9E9E'                    # Gris - non résolu
    }
    
    # Ajouter les nœuds et les arêtes
    for node in bb.all_nodes:
        node_label = _create_node_label(node, bb)
        G.add_node(node.node_id, label=node_label, node=node)
        
        if node.parent is not None:
            G.add_edge(node.parent.node_id, node.node_id)
    
    # Positionner les nœuds
    if bb.root_node:
        pos = _hierarchical_layout(G, bb.root_node.node_id)
    else:
        pos = nx.spring_layout(G, k=2, iterations=50)
    
    # Créer la figure
    fig, ax = plt.subplots(figsize=figsize)
    
    # Dessiner les arêtes
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color='gray', 
                          arrows=True, arrowsize=20, arrowstyle='->', 
                          connectionstyle='arc3,rad=0.1', alpha=0.6)
    
    # Dessiner les nœuds avec leurs couleurs
    for node_id in G.nodes():
        node = G.nodes[node_id]['node']
        status = node.status if node.status else None
        color = node_colors_map.get(status, '#9E9E9E')
        
        # Dessiner le nœud
        x, y = pos[node_id]
        circle = plt.Circle((x, y), 0.1, color=color, zorder=3)
        ax.add_patch(circle)
        
        # Ajouter le label
        label = G.nodes[node_id]['label']
        ax.text(x, y - 0.15, label, ha='center', va='top', 
                fontsize=8, bbox=dict(boxstyle='round,pad=0.3', 
                facecolor='white', alpha=0.8, edgecolor='none'))
    
    # Légende
    legend_elements = [
        mpatches.Patch(color='#4CAF50', label='Solution entière réalisable'),
        mpatches.Patch(color='#2196F3', label='Solution fractionnaire'),
        mpatches.Patch(color='#F44336', label='Non réalisable'),
        mpatches.Patch(color='#FF9800', label='Élagué'),
        mpatches.Patch(color='#9E9E9E', label='Non résolu')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
    
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.axis('off')
    ax.set_aspect('equal')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Graphique sauvegardé dans {save_path}")
    
    plt.show()


def _create_node_label(node: Node, bb: BranchAndBound) -> str:
    """Crée un label pour un nœud."""
    label_parts = [f"N{node.node_id}"]
    
    if node.value is not None:
        label_parts.append(f"Z={node.value:.2f}")
    
    if node.status == NodeType.FEASIBLE:
        label_parts.append("✓")
    elif node.status == NodeType.INFEASIBLE:
        label_parts.append("✗")
    elif node.status == NodeType.PRUNED:
        label_parts.append("✂")
    
    if node.var_to_branch is not None:
        label_parts.append(f"x{node.var_to_branch+1}")
        if node.branch_value is not None:
            if node.is_left_child:
                label_parts.append(f"≤{int(node.branch_value)}")
            else:
                label_parts.append(f"≥{int(node.branch_value)}")
    
    return "\n".join(label_parts)


def _hierarchical_layout(G: nx.DiGraph, root: int, 
                        node_size: float = 0.2, 
                        vertical_spacing: float = 1.5,
                        horizontal_spacing: float = 2.0) -> Dict[int, Tuple[float, float]]:
    """
    Positionne les nœuds de manière hiérarchique (arbre de haut en bas).
    """
    pos = {}
    
    # Calculer les profondeurs
    depths = {}
    def compute_depth(node_id, depth=0):
        depths[node_id] = depth
        for child in G.successors(node_id):
            compute_depth(child, depth + 1)
    
    compute_depth(root)
    
    # Calculer les positions horizontales (positionnement niveau par niveau)
    levels = {}
    for node_id, depth in depths.items():
        if depth not in levels:
            levels[depth] = []
        levels[depth].append(node_id)
    
    # Positionner les nœuds
    for depth, nodes_at_level in levels.items():
        y = -depth * vertical_spacing
        n_nodes = len(nodes_at_level)
        total_width = (n_nodes - 1) * horizontal_spacing
        
        for i, node_id in enumerate(nodes_at_level):
            x = i * horizontal_spacing - total_width / 2
            pos[node_id] = (x, y)
    
    return pos


def plot_performance_comparison(results: Dict[str, Dict], 
                               metrics: List[str] = ['nodes', 'time'],
                               figsize: Tuple[int, int] = (12, 5)):
    """
    Compare les performances de différentes stratégies.
    
    Args:
        results: Dictionnaire {strategy: {metric: value}}
        metrics: Liste des métriques à comparer
        figsize: Taille de la figure
    """
    n_metrics = len(metrics)
    fig, axes = plt.subplots(1, n_metrics, figsize=figsize)
    
    if n_metrics == 1:
        axes = [axes]
    
    strategies = list(results.keys())
    
    for idx, metric in enumerate(metrics):
        values = [results[s].get(metric, 0) for s in strategies]
        
        bars = axes[idx].bar(strategies, values, color=['#2196F3', '#4CAF50', '#FF9800'])
        axes[idx].set_ylabel(metric.capitalize())
        axes[idx].set_title(f'Comparaison des stratégies - {metric.capitalize()}')
        axes[idx].grid(axis='y', alpha=0.3)
        
        # Ajouter les valeurs sur les barres
        for bar, value in zip(bars, values):
            height = bar.get_height()
            axes[idx].text(bar.get_x() + bar.get_width()/2., height,
                          f'{value:.2f}',
                          ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.show()


def plot_solution_comparison(bb_solution: np.ndarray, lp_solution: np.ndarray,
                            labels: Optional[List[str]] = None,
                            title: str = "Comparaison des solutions"):
    """
    Compare visuellement les solutions B&B et LP (relaxation).
    
    Args:
        bb_solution: Solution Branch and Bound
        lp_solution: Solution relaxation linéaire
        labels: Labels des variables
        title: Titre du graphique
    """
    n_vars = len(bb_solution)
    if labels is None:
        labels = [f'x{i+1}' for i in range(n_vars)]
    
    x = np.arange(n_vars)
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars1 = ax.bar(x - width/2, bb_solution, width, label='Branch & Bound (entier)', 
                   color='#4CAF50', alpha=0.8)
    bars2 = ax.bar(x + width/2, lp_solution, width, label='Relaxation LP (continu)', 
                   color='#2196F3', alpha=0.8)
    
    ax.set_xlabel('Variables')
    ax.set_ylabel('Valeurs')
    ax.set_title(title)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    # Ajouter les valeurs sur les barres
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            if height > 0.01:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.2f}',
                       ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.show()
