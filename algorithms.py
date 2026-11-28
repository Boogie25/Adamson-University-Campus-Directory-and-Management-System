"""A* evacuation pathfinding engine and dynamic nearest-exit solver."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import time
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

from data_structures import CampusGraph, MinHeap, Node


def euclidean_distance(node_a: Node, node_b: Node) -> float:
    """Compute straight-line 2D Euclidean heuristic h(u, v) in meters."""
    return math.hypot(node_a.x - node_b.x, node_a.y - node_b.y)


@dataclass(frozen=True)
class SearchStep:
    """Snapshot of A* open and closed sets after expanding one node."""

    current_id: str
    g_score: float
    f_score: float
    open_set: FrozenSet[str]
    closed_set: FrozenSet[str]
    target_exit_id: str


@dataclass(frozen=True)
class ExitEvaluation:
    """Distance evaluation summary for a single candidate exit."""

    exit_id: str
    exit_label: str
    reachable: bool
    distance: float
    nodes_expanded: int


@dataclass
class PathResult:
    """Outcome and telemetry produced by A* or the nearest-exit solver."""

    found: bool
    start_id: str
    exit_id: Optional[str]
    exit_label: Optional[str]
    path: List[str]
    total_distance: float
    nodes_expanded: int
    compute_time_us: float
    visited_order: List[str] = field(default_factory=list)
    steps: List[SearchStep] = field(default_factory=list)
    exit_evaluations: List[ExitEvaluation] = field(default_factory=list)
    error_reason: Optional[str] = None


def _reconstruct_path(came_from: Dict[str, str], goal_id: str) -> List[str]:
    path = [goal_id]
    current = goal_id
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def astar_search(graph: CampusGraph, start_id: str, goal_id: str) -> PathResult:
    """Run A* from start_id to goal_id using Euclidean 2D distance heuristic."""
    start_ns = time.perf_counter_ns()

    if start_id not in graph.nodes:
        return PathResult(
            found=False,
            start_id=start_id,
            exit_id=goal_id,
            exit_label=None,
            path=[],
            total_distance=math.inf,
            nodes_expanded=0,
            compute_time_us=(time.perf_counter_ns() - start_ns) / 1000.0,
            error_reason=f"Unknown start location: {start_id}",
        )

    if goal_id not in graph.nodes:
        return PathResult(
            found=False,
            start_id=start_id,
            exit_id=goal_id,
            exit_label=None,
            path=[],
            total_distance=math.inf,
            nodes_expanded=0,
            compute_time_us=(time.perf_counter_ns() - start_ns) / 1000.0,
            error_reason=f"Unknown target exit: {goal_id}",
        )

    start_node = graph.nodes[start_id]
    goal_node = graph.nodes[goal_id]

    if start_node.blocked:
        return PathResult(
            found=False,
            start_id=start_id,
            exit_id=goal_id,
            exit_label=goal_node.label,
            path=[],
            total_distance=math.inf,
            nodes_expanded=0,
            compute_time_us=(time.perf_counter_ns() - start_ns) / 1000.0,
            error_reason=f"Start node '{start_node.label}' is blocked by a hazard.",
        )

    if goal_node.blocked:
        return PathResult(
            found=False,
            start_id=start_id,
            exit_id=goal_id,
            exit_label=goal_node.label,
            path=[],
            total_distance=math.inf,
            nodes_expanded=0,
            compute_time_us=(time.perf_counter_ns() - start_ns) / 1000.0,
            error_reason=f"Target exit '{goal_node.label}' is blocked by a hazard.",
        )

    open_heap = MinHeap()
    open_heap.push(start_id, euclidean_distance(start_node, goal_node))

    came_from: Dict[str, str] = {}
    g_scores: Dict[str, float] = {start_id: 0.0}
    closed_set: Set[str] = set()
    visited_order: List[str] = []
    steps: List[SearchStep] = []

    while not open_heap.is_empty():
        current_id, current_f = open_heap.pop()
        if current_id in closed_set:
            continue

        closed_set.add(current_id)
        visited_order.append(current_id)

        if current_id == goal_id:
            steps.append(
                SearchStep(
                    current_id=current_id,
                    g_score=g_scores[current_id],
                    f_score=current_f,
                    open_set=open_heap.keys(),
                    closed_set=frozenset(closed_set),
                    target_exit_id=goal_id,
                )
            )
            elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
            return PathResult(
                found=True,
                start_id=start_id,
                exit_id=goal_id,
                exit_label=goal_node.label,
                path=_reconstruct_path(came_from, goal_id),
                total_distance=g_scores[goal_id],
                nodes_expanded=len(visited_order),
                compute_time_us=elapsed_us,
                visited_order=visited_order,
                steps=steps,
            )

        current_g = g_scores[current_id]
        for edge in graph.get_neighbors(current_id):
            neighbor_id = edge.target_id
            if neighbor_id in closed_set:
                continue

            weight = graph.effective_weight(current_id, edge)
            if math.isinf(weight):
                continue

            tentative_g = current_g + weight
            if tentative_g < g_scores.get(neighbor_id, math.inf):
                came_from[neighbor_id] = current_id
                g_scores[neighbor_id] = tentative_g
                f_score = tentative_g + euclidean_distance(graph.nodes[neighbor_id], goal_node)
                if open_heap.contains(neighbor_id):
                    open_heap.decrease_key(neighbor_id, f_score)
                else:
                    open_heap.push(neighbor_id, f_score)

        steps.append(
            SearchStep(
                current_id=current_id,
                g_score=current_g,
                f_score=current_f,
                open_set=open_heap.keys(),
                closed_set=frozenset(closed_set),
                target_exit_id=goal_id,
            )
        )

    elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
    return PathResult(
        found=False,
        start_id=start_id,
        exit_id=goal_id,
        exit_label=goal_node.label,
        path=[],
        total_distance=math.inf,
        nodes_expanded=len(visited_order),
        compute_time_us=elapsed_us,
        visited_order=visited_order,
        steps=steps,
        error_reason=f"No unblocked route reaches '{goal_node.label}'.",
    )


def find_nearest_exit(graph: CampusGraph, start_id: str) -> PathResult:
    """Dynamically evaluate all unblocked exits and return the shortest A* route."""
    start_ns = time.perf_counter_ns()

    if start_id not in graph.nodes:
        return PathResult(
            found=False,
            start_id=start_id,
            exit_id=None,
            exit_label=None,
            path=[],
            total_distance=math.inf,
            nodes_expanded=0,
            compute_time_us=(time.perf_counter_ns() - start_ns) / 1000.0,
            error_reason=f"Unknown start location: {start_id}",
        )

    start_node = graph.nodes[start_id]
    if start_node.blocked:
        return PathResult(
            found=False,
            start_id=start_id,
            exit_id=None,
            exit_label=None,
            path=[],
            total_distance=math.inf,
            nodes_expanded=0,
            compute_time_us=(time.perf_counter_ns() - start_ns) / 1000.0,
            error_reason=f"Start location '{start_node.label}' is blocked by a fire hazard.",
        )

    candidate_exits = graph.get_exits(include_blocked=False)
    if not candidate_exits:
        return PathResult(
            found=False,
            start_id=start_id,
            exit_id=None,
            exit_label=None,
            path=[],
            total_distance=math.inf,
            nodes_expanded=0,
            compute_time_us=(time.perf_counter_ns() - start_ns) / 1000.0,
            error_reason="All emergency exits are currently blocked by hazards.",
        )

    # Order exits by Euclidean lower bound so closer exits are evaluated first.
    ordered_exits = sorted(
        candidate_exits,
        key=lambda exit_node: euclidean_distance(start_node, exit_node),
    )

    best_result: Optional[PathResult] = None
    evaluations: List[ExitEvaluation] = []

    for exit_node in ordered_exits:
        result = astar_search(graph, start_id, exit_node.id)
        evaluations.append(
            ExitEvaluation(
                exit_id=exit_node.id,
                exit_label=exit_node.label,
                reachable=result.found,
                distance=result.total_distance,
                nodes_expanded=result.nodes_expanded,
            )
        )
        if result.found and (
            best_result is None or result.total_distance < best_result.total_distance
        ):
            best_result = result

    total_elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0

    if best_result is None:
        return PathResult(
            found=False,
            start_id=start_id,
            exit_id=None,
            exit_label=None,
            path=[],
            total_distance=math.inf,
            nodes_expanded=sum(ev.nodes_expanded for ev in evaluations),
            compute_time_us=total_elapsed_us,
            exit_evaluations=evaluations,
            error_reason="No unblocked evacuation path exists from this location.",
        )

    best_result.compute_time_us = total_elapsed_us
    best_result.exit_evaluations = evaluations
    return best_result
