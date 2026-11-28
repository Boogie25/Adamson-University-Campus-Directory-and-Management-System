"""Unit and UI integration tests for Escape Plan: OZ Building (Multi-Floor & Annex)."""

from __future__ import annotations

import math
import random
from types import SimpleNamespace

import pytest

from algorithms import euclidean_distance, find_nearest_exit
from data_structures import CampusGraph, MinHeap
from main import EscapePlanApp, describe_route, find_route
from oz_data import (
    NODE_DIMENSIONS,
    build_ct_graph,
    build_oz_floor1_graph,
    build_oz_labs_annex_graph,
    build_oz_main_multifloor_graph,
    build_st_floor3_graph,
    build_st_ground_graph,
    build_st_multifloor_graph,
    get_selectable_start_nodes,
)


def test_minheap_push_pop_decrease_key() -> None:
    heap = MinHeap()
    assert heap.is_empty()

    heap.push("A", 10.0)
    heap.push("B", 4.0)
    heap.push("C", 7.0)
    heap.push("D", 15.0)
    assert not heap.is_empty()
    assert len(heap) == 4
    assert "D" in heap

    heap.decrease_key("D", 2.0)
    heap.decrease_key("A", 1.5)

    popped = [heap.pop() for _ in range(4)]
    assert popped == [("A", 1.5), ("D", 2.0), ("B", 4.0), ("C", 7.0)]
    assert heap.is_empty()

    with pytest.raises(IndexError):
        heap.pop()
    with pytest.raises(KeyError):
        heap.decrease_key("MISSING", 1.0)


def test_minheap_randomized_invariants() -> None:
    rng = random.Random(42)
    heap = MinHeap()
    expected = {}
    for i in range(250):
        key = f"N{i}"
        val = rng.uniform(1.0, 500.0)
        heap.push(key, val)
        expected[key] = val

    for i in range(0, 250, 3):
        key = f"N{i}"
        new_val = expected[key] * rng.uniform(0.05, 0.95)
        heap.decrease_key(key, new_val)
        expected[key] = new_val

    with pytest.raises(ValueError):
        heap.decrease_key("N1", expected["N1"] + 50.0)

    out = []
    while not heap.is_empty():
        node_id, prio = heap.pop()
        assert math.isclose(prio, expected[node_id])
        out.append(prio)
    assert out == sorted(out)


def test_oz_floor1_topology_completeness_and_admissibility() -> None:
    graph = build_oz_floor1_graph()
    required_rooms = {
        "O101", "O101B", "OFFME", "SQLME", "MDR", "ECE_DEPT", "ME_DEPT",
        "HYLAB", "CHERM", "OZ107", "LABOF", "WSPLAB", "OZ108", "O110",
        "MACSHP", "LABOP", "MELAB",
    }
    required_hallways = {
        "HW_SOUTH_WEST", "HW_SOUTH_MID", "HW_SOUTH_EAST",
        "HW_SPINE_LOWER", "HW_SPINE_MID", "HW_SPINE_UPPER",
    }
    required_exits_stairs = {
        "EXIT_1_SOUTH", "EXIT_2_SOUTH",
        "EXIT_4_NORTH", "STAIR_MAIN_UP",
    }

    all_required = required_rooms | required_hallways | required_exits_stairs
    assert all_required.issubset(set(graph.nodes.keys()))

    exits = {n.id for n in graph.get_exits(include_blocked=True)}
    assert exits == {"EXIT_1_SOUTH", "EXIT_2_SOUTH", "EXIT_4_NORTH"}

    for u, v, edge in graph.get_undirected_edges():
        rev = graph.get_edge(v, u)
        assert rev is not None
        assert math.isclose(edge.distance, rev.distance)
        h_uv = euclidean_distance(graph.nodes[u], graph.nodes[v])
        assert edge.distance >= h_uv - 1e-9


@pytest.mark.parametrize(
    "builder",
    [
        build_oz_main_multifloor_graph,
        build_oz_labs_annex_graph,
        build_st_floor3_graph,
        build_st_ground_graph,
        build_st_multifloor_graph,
        build_ct_graph,
    ],
)
def test_multifloor_graphs_non_overlapping_and_admissible(builder) -> None:
    graph = builder()

    for u, v, edge in graph.get_undirected_edges():
        rev = graph.get_edge(v, u)
        assert rev is not None
        assert math.isclose(edge.distance, rev.distance)
        h_uv = euclidean_distance(graph.nodes[u], graph.nodes[v])
        assert edge.distance >= h_uv - 1e-9

    # Verify zero visual bounding-box overlaps among nodes on the same floor
    floors = sorted({n.floor for n in graph.nodes.values()})
    for fl in floors:
        box_ids = [
            n.id for n in graph.nodes.values() if n.floor == fl and n.id in NODE_DIMENSIONS
        ]
        for i in range(len(box_ids)):
            for j in range(i + 1, len(box_ids)):
                a = graph.nodes[box_ids[i]]
                b = graph.nodes[box_ids[j]]
                wa, ha = NODE_DIMENSIONS[a.id]
                wb, hb = NODE_DIMENSIONS[b.id]
                overlap_x = abs(a.x - b.x) < (wa + wb) / 2.0 - 1e-6
                overlap_y = abs(a.y - b.y) < (ha + hb) / 2.0 - 1e-6
                assert not (overlap_x and overlap_y), (
                    f"Overlapping boxes on {fl}F: {a.id} and {b.id}"
                )


def _dijkstra_shortest(graph: CampusGraph, start_id: str, goal_id: str) -> float:
    heap = MinHeap()
    heap.push(start_id, 0.0)
    dist = {start_id: 0.0}
    while not heap.is_empty():
        u, d = heap.pop()
        if u == goal_id:
            return d
        if d > dist.get(u, math.inf):
            continue
        for edge in graph.get_neighbors(u):
            w = graph.effective_weight(u, edge)
            if math.isinf(w):
                continue
            nd = d + w
            if nd < dist.get(edge.target_id, math.inf):
                dist[edge.target_id] = nd
                heap.push(edge.target_id, nd)
    return math.inf


@pytest.mark.parametrize(
    "builder",
    [
        build_oz_floor1_graph,
        build_oz_main_multifloor_graph,
        build_oz_labs_annex_graph,
        build_st_floor3_graph,
        build_st_ground_graph,
        build_st_multifloor_graph,
        build_ct_graph,
    ],
)
def test_astar_matches_dijkstra_across_all_floors(builder) -> None:
    graph = builder()
    exits = graph.get_exits()
    for start_node in get_selectable_start_nodes(graph):
        best = find_nearest_exit(graph, start_node.id)
        assert best.found is True
        assert best.path[0] == start_node.id
        assert best.path[-1] == best.exit_id
        assert best.nodes_expanded >= 1
        assert best.compute_time_us > 0.0
        assert len(best.steps) >= 1

        dijkstra_best = min(_dijkstra_shortest(graph, start_node.id, e.id) for e in exits)
        assert math.isclose(best.total_distance, dijkstra_best, rel_tol=1e-9)


def test_multifloor_stairwell_rerouting_and_hazard_states() -> None:
    graph = build_oz_main_multifloor_graph()

    # Central core: the left stair (F3_STAIR_WEST) is the flight going down; it lands at
    # the right stair (F2_STAIR_MAIN) of the floor below.
    res = find_nearest_exit(graph, "F3_CHE_FACRM")
    assert res.found
    assert "F3_STAIR_WEST" in res.path and "F2_STAIR_MAIN" in res.path
    assert res.exit_id in {"EXIT_1_SOUTH", "EXIT_2_SOUTH", "EXIT_3_LOBBY"}

    # Block the core's down flight -> A* must reroute across 3F to F3_STAIR_NORTH down to EXIT_4_NORTH
    graph.toggle_node_blocked("F3_STAIR_WEST")
    rerouted = find_nearest_exit(graph, "F3_CHE_FACRM")
    assert rerouted.found
    assert "F3_STAIR_NORTH" in rerouted.path
    assert rerouted.exit_id == "EXIT_4_NORTH"
    assert rerouted.total_distance > res.total_distance

    # Block F3_STAIR_NORTH as well -> 3F/4F isolated from 1F exits
    graph.toggle_node_blocked("F3_STAIR_NORTH")
    isolated = find_nearest_exit(graph, "F3_CHE_FACRM")
    assert not isolated.found
    assert isolated.error_reason is not None

    graph.clear_all_hazards()
    recovered = find_nearest_exit(graph, "F3_CHE_FACRM")
    assert recovered.found
    assert "F3_STAIR_WEST" in recovered.path


def test_describe_route_reads_as_directions() -> None:
    graph = build_oz_main_multifloor_graph()
    res = find_nearest_exit(graph, "F3_CHE_FACRM")
    steps = describe_route(graph, res.path)

    assert steps[0].startswith("Start at CHE FACRM")
    assert steps[-1].startswith("Leave the building")
    # Central core: down to 2F, cross under the elevator, then down to the ground floor
    assert sum("Take the stairs" in s for s in steps) == 2
    assert any("down to 2F" in s for s in steps)
    assert any("Passage below Elevator" in s for s in steps)
    assert any("down to 1F" in s for s in steps)
    # Directions use room names, never raw node IDs like F3_HW_SM
    assert not any("_" in s for s in steps)


def test_ct_east_wing_uses_designated_central_stair_with_fallback() -> None:
    graph = build_ct_graph()

    # 6F east room: the west stair is the shorter walk, but the wing's designated
    # (placard) route is the central stairwell, looping via CORE on each floor below.
    nearest = find_nearest_exit(graph, "CT6_R03")
    assert nearest.exit_id == "CT1_EXIT_W"
    route = find_route(graph, "CT6_R03")
    assert route.found and route.exit_id == "CT1_EXIT_C"
    for fl in (5, 4, 3, 2):
        assert f"CT{fl}_HW_CORE" in route.path  # corridor loop to STAIR down on each floor
    assert route.total_distance >= nearest.total_distance

    # Block the central stair's ground exit -> fall back to the nearest reachable exit.
    graph.toggle_node_blocked("CT1_EXIT_C")
    fallback = find_route(graph, "CT6_R03")
    assert fallback.found and fallback.exit_id == "CT1_EXIT_W"

    # Rooms without a designated exit still get the plain nearest exit.
    graph.clear_all_hazards()
    assert find_route(graph, "CT6_R01").exit_id == find_nearest_exit(graph, "CT6_R01").exit_id


def test_ui_multifloor_interactive_flow_and_themes() -> None:
    app = EscapePlanApp()
    app.update()

    # 1. Switch to Floor 3 via floor button callback and select F3_OZ_AVR
    app.select_floor(3)
    assert app.active_floor == 3
    app._on_dropdown_selected(app.id_to_dropdown_label["F3_OZ_AVR"])
    assert app.selected_start_id == "F3_OZ_AVR"

    # 2. Run instant evacuation search from 3F down to 1F ground exit
    app.step_mode_var.set(False)
    app.run_evacuation_search()
    app.update()
    assert app.current_result is not None
    assert app.current_result.found
    assert app.graph.nodes[app.current_result.exit_id].floor == 1

    # 3. Step-by-step mode runs via after() and completes cleanly
    app.step_mode_var.set(True)
    app.speed_var.set("Fast")
    app.run_evacuation_search()
    for _ in range(300):  # generous budget; stops as soon as the animation finishes
        app.update()
        if app.viz_show_final_path:
            break
        app.after(40, app.quit)
        app.mainloop()
    assert app.viz_show_final_path is True

    # 4. Left-click on O101 after switching to 1F selects O101
    app.select_floor(1)
    cx, cy = app.world_to_canvas(app.graph.nodes["O101"].x, app.graph.nodes["O101"].y)
    app._on_canvas_left_click(SimpleNamespace(x=cx, y=cy))
    app.update()
    assert app.selected_start_id == "O101"
    assert app.current_result.exit_id == "EXIT_1_SOUTH"

    # 5. Right-click EXIT_1_SOUTH blocks it & reroutes to EXIT_2_SOUTH (just closer than EXIT_3_LOBBY)
    ex, ey = app.world_to_canvas(
        app.graph.nodes["EXIT_1_SOUTH"].x, app.graph.nodes["EXIT_1_SOUTH"].y
    )
    app._on_canvas_right_click(SimpleNamespace(x=ex, y=ey))
    app.update()
    assert app.current_result.exit_id == "EXIT_2_SOUTH"

    # 6. Route from merged 2F Annex ECE Lab down Annex stairwell to 1F Annex exit
    app._on_dropdown_selected(app.id_to_dropdown_label["ANNEX_F2_ECE_W"])
    app.step_mode_var.set(False)
    app.run_evacuation_search()
    app.update()
    assert app.current_result is not None and app.current_result.found
    assert app.current_result.exit_id in {"ANNEX_EXIT_SW", "ANNEX_EXIT_SE"}

    # 7. Switch building to ST Building (Ground + 3rd Floor) and route from Computer Lab 11
    app.select_building("ST Building (Ground + 3rd Floor)")
    assert app.active_building == "ST Building (Ground + 3rd Floor)"
    app._on_dropdown_selected(app.id_to_dropdown_label["ST_CLAB11"])
    app.run_evacuation_search()
    app.update()
    assert app.current_result is not None and app.current_result.found
    # Computer Lab 11 takes the south-west stairwell beside it down to a ground-floor exit.
    assert "ST_EXIT_W_MID" in app.current_result.path
    assert app.graph.nodes[app.current_result.exit_id].floor == 1

    # 8. Ground floor rooms route to a ground floor exit
    app._on_dropdown_selected(app.id_to_dropdown_label["STG_CLAB1"])
    app.run_evacuation_search()
    app.update()
    assert app.current_result is not None and app.current_result.found
    assert app.current_result.exit_id in {
        "STG_EXIT_NW", "STG_EXIT_NE", "STG_EXIT_E", "STG_EXIT_SW",
    }
    assert app.graph.nodes[app.current_result.exit_id].floor == 1

    # 9. Theme toggle works cleanly in both Light and Dark mode
    app.toggle_theme()
    app.update()
    assert app.theme_mode == "dark"
    app.toggle_theme()
    app.update()
    assert app.theme_mode == "light"

    app.destroy()
