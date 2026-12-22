"""Small graphs with known answers guard the scientific feature definitions."""

import sys
import unittest
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from network_features import (
    count_graphlets3,
    extract_basic_features,
    largest_component_graph,
)


class NetworkFeatureTests(unittest.TestCase):
    def test_triangle_is_not_an_induced_path(self):
        self.assertEqual(
            count_graphlets3(nx.complete_graph(3)),
            {"graphlet3_path": 0, "graphlet3_triangle": 1},
        )

    def test_four_node_star_has_three_induced_paths(self):
        self.assertEqual(count_graphlets3(nx.star_graph(3))["graphlet3_path"], 3)

    def test_clique_counts_each_triangle_once(self):
        self.assertEqual(
            count_graphlets3(nx.complete_graph(4)),
            {"graphlet3_path": 0, "graphlet3_triangle": 4},
        )

    def test_disconnected_graph_uses_largest_component_for_paths(self):
        graph = nx.disjoint_union(nx.cycle_graph(4), nx.path_graph(2))
        features = extract_basic_features(graph)
        self.assertEqual(features["nodes"], 6)
        self.assertEqual(features["edges"], 5)
        self.assertEqual(features["components"], 2)
        self.assertEqual(features["cycles"], 1)
        self.assertEqual(features["diameter"], 2)
        self.assertAlmostEqual(features["avg_shortest_path"], 4 / 3)

    def test_single_atom_is_supported(self):
        features = extract_basic_features(nx.empty_graph(1))
        self.assertEqual(features["diameter"], 0)
        self.assertEqual(features["avg_shortest_path"], 0)
        self.assertEqual(features["cycles_per_node"], 0)

    def test_conversion_preserves_atom_ids_and_deduplicates_edges(self):
        molecule = (
            {
                "num_nodes": 5,
                "edge_index": np.array([[2, 3, 3, 4], [3, 2, 4, 3]]),
            },
            np.array([1]),
        )
        graph = largest_component_graph(molecule)
        self.assertEqual(set(graph), {2, 3, 4})
        self.assertEqual(graph.number_of_edges(), 2)

    def test_invalid_graphs_fail_explicitly(self):
        for graph in [nx.Graph(), nx.DiGraph([(0, 1)]), nx.Graph([(0, 0)])]:
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                extract_basic_features(graph)


if __name__ == "__main__":
    unittest.main()
