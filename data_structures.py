"""Core graph and priority-queue data structures for Escape Plan: OZ Building."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict, List, Optional, Tuple


class MinHeap:
    """Array-backed binary min-heap with O(log V) decrease-key via index map."""

    def __init__(self) -> None:
        self._heap: List[Tuple[float, str]] = []
        self._positions: Dict[str, int] = {}

    def __len__(self) -> int:
        return len(self._heap)

    def __contains__(self, node_id: str) -> bool:
        return node_id in self._positions

    def is_empty(self) -> bool:
        """Return True when the heap holds no elements."""
        return len(self._heap) == 0

    def contains(self, node_id: str) -> bool:
        """Return True if node_id is currently in the heap."""
        return node_id in self._positions

    def keys(self) -> frozenset[str]:
        """Return a snapshot of all node IDs currently in the heap."""
        return frozenset(self._positions.keys())

    def get_priority(self, node_id: str) -> float:
        """Return the current priority for node_id, raising KeyError if absent."""
        idx = self._positions[node_id]
        return self._heap[idx][0]

    def push(self, node_id: str, priority: float) -> None:
        """Insert a node with its priority, or lower it if already queued."""
        if node_id in self._positions:
            current_priority = self._heap[self._positions[node_id]][0]
            if priority < current_priority:
                self.decrease_key(node_id, priority)
            return

        index = len(self._heap)
        self._heap.append((priority, node_id))
        self._positions[node_id] = index
        self._sift_up(index)

    def pop(self) -> Tuple[str, float]:
        """Remove and return the (node_id, priority) pair with lowest priority."""
        if not self._heap:
            raise IndexError("pop from an empty MinHeap")

        top_priority, top_node_id = self._heap[0]
        last_entry = self._heap.pop()
        del self._positions[top_node_id]

        if self._heap:
            self._heap[0] = last_entry
            self._positions[last_entry[1]] = 0
            self._sift_down(0)

        return top_node_id, top_priority

    def decrease_key(self, node_id: str, new_priority: float) -> None:
        """Lower the priority of an existing node in O(log V) time."""
        if node_id not in self._positions:
            raise KeyError(f"Node '{node_id}' is not present in MinHeap")

        index = self._positions[node_id]
        current_priority = self._heap[index][0]
        if new_priority > current_priority:
            raise ValueError(
                f"New priority ({new_priority}) exceeds current priority ({current_priority})"
            )

        self._heap[index] = (new_priority, node_id)
        self._sift_up(index)

    def _sift_up(self, index: int) -> None:
        while index > 0:
            parent = (index - 1) // 2
            if self._heap[index] < self._heap[parent]:
                self._swap(index, parent)
                index = parent
            else:
                break

    def _sift_down(self, index: int) -> None:
        size = len(self._heap)
        while True:
            smallest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < size and self._heap[left] < self._heap[smallest]:
                smallest = left
            if right < size and self._heap[right] < self._heap[smallest]:
                smallest = right

            if smallest != index:
                self._swap(index, smallest)
                index = smallest
            else:
                break

    def _swap(self, i: int, j: int) -> None:
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
        self._positions[self._heap[i][1]] = i
        self._positions[self._heap[j][1]] = j


@dataclass
class Node:
    """Navigable point on a building floor plan."""

    id: str
    label: str
    x: float
    y: float
    floor: int
    node_type: str
    is_exit: bool
    blocked: bool = False


@dataclass
class Edge:
    """Directed corridor or doorway link between two nodes."""

    target_id: str
    distance: float
    is_stairs: bool = False
    blocked: bool = False


class CampusGraph:
    """Explicit adjacency-list graph representing building rooms, corridors, and exits."""

    def __init__(self) -> None:
        self.nodes: Dict[str, Node] = {}
        self.adjacency_list: Dict[str, List[Edge]] = {}

    def add_node(self, node: Node) -> None:
        """Register a node and initialize its adjacency list."""
        self.nodes[node.id] = node
        if node.id not in self.adjacency_list:
            self.adjacency_list[node.id] = []

    def add_edge(
        self,
        source_id: str,
        target_id: str,
        distance: float,
        is_stairs: bool = False,
        blocked: bool = False,
        bidirectional: bool = True,
    ) -> None:
        """Connect source_id to target_id, validating endpoints exist."""
        if source_id not in self.nodes:
            raise KeyError(f"Unknown source node: '{source_id}'")
        if target_id not in self.nodes:
            raise KeyError(f"Unknown target node: '{target_id}'")
        if distance < 0:
            raise ValueError(f"Edge distance cannot be negative: {distance}")

        self.adjacency_list[source_id].append(
            Edge(target_id=target_id, distance=distance, is_stairs=is_stairs, blocked=blocked)
        )
        if bidirectional:
            self.adjacency_list[target_id].append(
                Edge(target_id=source_id, distance=distance, is_stairs=is_stairs, blocked=blocked)
            )

    def get_neighbors(self, node_id: str) -> List[Edge]:
        """Return outgoing edges for node_id."""
        return self.adjacency_list.get(node_id, [])

    def get_edge(self, source_id: str, target_id: str) -> Optional[Edge]:
        """Return the directed Edge from source_id to target_id, or None."""
        for edge in self.adjacency_list.get(source_id, []):
            if edge.target_id == target_id:
                return edge
        return None

    def get_exits(self, include_blocked: bool = False) -> List[Node]:
        """Return all exit nodes, optionally excluding blocked exits."""
        return [
            node
            for node in self.nodes.values()
            if node.is_exit and (include_blocked or not node.blocked)
        ]

    def get_undirected_edges(self) -> List[Tuple[str, str, Edge]]:
        """Return one canonical (u, v, Edge) tuple per corridor segment for rendering."""
        seen = set()
        result: List[Tuple[str, str, Edge]] = []
        for u, edges in self.adjacency_list.items():
            for edge in edges:
                key = tuple(sorted((u, edge.target_id)))
                if key not in seen:
                    seen.add(key)
                    result.append((u, edge.target_id, edge))
        return result

    def effective_weight(self, source_id: str, edge: Edge) -> float:
        """Return traversal weight in meters, or infinity when blocked by hazard."""
        if edge.blocked:
            return math.inf
        source_node = self.nodes.get(source_id)
        target_node = self.nodes.get(edge.target_id)
        if (source_node and source_node.blocked) or (target_node and target_node.blocked):
            return math.inf
        return edge.distance

    def set_edge_blocked(self, u: str, v: str, blocked: bool) -> None:
        """Mark both directions of corridor (u, v) as blocked or clear."""
        for edge in self.adjacency_list.get(u, []):
            if edge.target_id == v:
                edge.blocked = blocked
        for edge in self.adjacency_list.get(v, []):
            if edge.target_id == u:
                edge.blocked = blocked

    def toggle_edge_blocked(self, u: str, v: str) -> bool:
        """Toggle the hazard status of corridor (u, v) and return the new blocked state."""
        edge = self.get_edge(u, v) or self.get_edge(v, u)
        if edge is None:
            raise KeyError(f"No edge exists between '{u}' and '{v}'")
        new_state = not edge.blocked
        self.set_edge_blocked(u, v, new_state)
        return new_state

    def set_node_blocked(self, node_id: str, blocked: bool) -> None:
        """Mark a node (room, hallway, or exit) as blocked or clear."""
        if node_id not in self.nodes:
            raise KeyError(f"Unknown node: '{node_id}'")
        self.nodes[node_id].blocked = blocked

    def toggle_node_blocked(self, node_id: str) -> bool:
        """Toggle the hazard status of node_id and return the new blocked state."""
        if node_id not in self.nodes:
            raise KeyError(f"Unknown node: '{node_id}'")
        node = self.nodes[node_id]
        node.blocked = not node.blocked
        return node.blocked

    def clear_all_hazards(self) -> None:
        """Remove all node and edge blockages across the graph."""
        for node in self.nodes.values():
            node.blocked = False
        for edges in self.adjacency_list.values():
            for edge in edges:
                edge.blocked = False
