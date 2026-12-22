"""Network descriptors used in the original molecular classification study."""

import networkx as nx
import numpy as np


def extract_basic_features(graph):
    """Compute 14 descriptors; path statistics use the largest component.

    Size, degree, density, clustering, and cycle counts describe the full graph.
    The input must be a nonempty, simple, undirected graph.
    """
    _validate_graph(graph)
    n = graph.number_of_nodes()
    m = graph.number_of_edges()
    degrees = np.array([degree for _, degree in graph.degree()])
    components = list(nx.connected_components(graph))
    largest = graph.subgraph(max(components, key=len))
    cycles = m - n + len(components)

    return {
        "nodes": n,
        "edges": m,
        "mean_degree": np.mean(degrees),
        "max_degree": np.max(degrees),
        "std_degree": np.std(degrees),
        "fraction_degree_1": np.mean(degrees == 1),
        "fraction_degree_3plus": np.mean(degrees >= 3),
        "density": nx.density(graph),
        "clustering": nx.average_clustering(graph),
        "cycles": cycles,
        "cycles_per_node": cycles / n,
        "components": len(components),
        "avg_shortest_path": nx.average_shortest_path_length(largest),
        "diameter": nx.diameter(largest),
    }


def largest_component_graph(molecule):
    """Convert an OGB (graph dictionary, label) pair; retain original node IDs."""
    graph_data, _ = molecule
    graph = nx.Graph()
    graph.add_nodes_from(range(int(graph_data["num_nodes"])))
    graph.add_edges_from(graph_data["edge_index"].T.tolist())
    _validate_graph(graph)
    nodes = max(nx.connected_components(graph), key=len)
    return graph.subgraph(nodes).copy()


def count_graphlets3(graph):
    """Count induced three-node paths and triangles, once per vertex set."""
    _validate_graph(graph)
    triangles = nx.triangles(graph)
    paths = sum(
        degree * (degree - 1) // 2 - triangles[node] for node, degree in graph.degree()
    )
    return {
        "graphlet3_path": paths,
        "graphlet3_triangle": sum(triangles.values()) // 3,
    }


def _validate_graph(graph):
    if (
        not graph.number_of_nodes()
        or graph.is_directed()
        or graph.is_multigraph()
        or nx.number_of_selfloops(graph)
    ):
        raise ValueError("Expected a nonempty, simple, undirected graph without loops.")
