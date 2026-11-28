"""Visual desktop application for Escape Plan: Adamson University campus (OZ, ST and CT buildings)."""

from __future__ import annotations

import math
import re
import tkinter as tk
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

import customtkinter as ctk

from algorithms import PathResult, astar_search, find_nearest_exit
from data_structures import CampusGraph, Node
from oz_data import (
    ArchitecturalBox,
    FloorPlanVisuals,
    NODE_DIMENSIONS,
    PRIMARY_EXITS,
    ST_PLACARD_LABELS,
    build_ct_graph,
    build_oz_labs_annex_graph,
    build_oz_main_multifloor_graph,
    build_st_multifloor_graph,
    get_ct_visuals,
    get_oz_labs_floor_visuals,
    get_oz_main_floor_visuals,
    get_selectable_start_nodes,
    get_st_floor3_visuals,
    get_st_ground_visuals,
)


PALETTES: Dict[str, Dict[str, str]] = {
    "light": {
        "app_bg": "#E9EEF6",
        "panel_bg": "#FFFFFF",
        "card_bg": "#F3F6FB",
        "text_primary": "#0F172A",
        "text_secondary": "#475569",
        "accent_primary": "#0B4BA8",
        "accent_primary_hover": "#083A82",
        "accent_text": "#FFFFFF",
        "secondary_btn": "#E3EAF5",
        "secondary_btn_hover": "#CCD8EA",
        "canvas_bg": "#F4F7FB",
        "floor_fill": "#FFFFFF",
        "corridor_fill": "#DCE7F7",
        "room_fill": "#FFFFFF",
        "wall_stroke": "#0B2F66",
        "room_stroke": "#64748B",
        "hallway_fill": "#FFFFFF",
        "hallway_stroke": "#47505E",
        "edge_normal": "#94A3B8",
        "edge_label": "#334155",
        "exit_stroke": "#0E6E44",
        "open_stroke": "#92400E",
        "closed_stroke": "#334155",
        "current_ring": "#B45309",
        "hazard_stroke": "#B91C1C",
        "hover_ring": "#0B4BA8",
        "wing_label": "#475569",
    },
    "dark": {
        "app_bg": "#0B1220",
        "panel_bg": "#141D2E",
        "card_bg": "#1B2639",
        "text_primary": "#F1F5F9",
        "text_secondary": "#94A3B8",
        "accent_primary": "#2F6FD6",
        "accent_primary_hover": "#245AB3",
        "accent_text": "#FFFFFF",
        "secondary_btn": "#22304A",
        "secondary_btn_hover": "#2D3F5F",
        "canvas_bg": "#0E1626",
        "floor_fill": "#141D2E",
        "corridor_fill": "#1B2A44",
        "room_fill": "#1A222D",
        "wall_stroke": "#64748B",
        "room_stroke": "#64748B",
        "hallway_fill": "#1A222D",
        "hallway_stroke": "#94A3B8",
        "edge_normal": "#475569",
        "edge_label": "#CBD5E1",
        "exit_stroke": "#4ADE80",
        "open_stroke": "#FBBF24",
        "closed_stroke": "#93C5FD",
        "current_ring": "#FBBF24",
        "hazard_stroke": "#F87171",
        "hover_ring": "#93C5FD",
        "wing_label": "#94A3B8",
    },
}

SPEED_DELAY_MS: Dict[str, int] = {
    "Slow": 420,
    "Normal": 190,
    "Fast": 70,
}

HALLWAY_SHORT_NAMES: Dict[str, str] = {
    "HW_SOUTH_WEST": "HW-SW",
    "HW_SOUTH_MID": "HW-SM",
    "HW_SOUTH_EAST": "HW-SE",
    "HW_SPINE_LOWER": "SP-LOW",
    "HW_SPINE_MID": "SP-MID",
    "HW_SPINE_UPPER": "SP-TOP",
    "F2_HW_SW": "HW-SW",
    "F2_HW_SM": "HW-SM",
    "F2_HW_SE": "HW-SE",
    "F2_HW_SP_LOW": "SP-LOW",
    "F2_HW_SP_MID": "SP-MID",
    "F2_HW_SP_TOP": "SP-TOP",
    "F2_HW_EAST_END": "SP-END",
    "F3_HW_EAST_END": "SP-END",
    "F3_HW_SW": "HW-SW",
    "F3_HW_SM": "HW-SM",
    "F3_HW_SE": "HW-SE",
    "F3_HW_SP_LOW": "SP-LOW",
    "F3_HW_SP_MID": "SP-MID",
    "F3_HW_SP_TOP": "SP-TOP",
    "F4_HW_SW": "HW-SW",
    "F4_HW_SM": "HW-SM",
    "F4_HW_SE": "HW-SE",
    "F4_HW_SP_LOW": "SP-LOW",
    "F4_HW_SP_MID": "SP-MID",
    "F4_HW_SP_TOP": "SP-TOP",
    "ANNEX_HW_1": "CORR-1F",
    "ANNEX_HW_2": "CORR-2F",
    "ST_HW_NW_TOP": "HW-NWO",
    "ST_HW_NW": "HW-NW",
    "ST_HW_NC": "HW-NC",
    "ST_HW_N_MID": "HW-NM",
    "ST_HW_NE": "HW-NE",
    "ST_HW_E_TOP": "HW-ET",
    "ST_HW_E_MID": "HW-EM",
    "ST_HW_E_LOW": "HW-EL",
    "ST_HW_W_LOW": "HW-WL",
    "ST_HW_SW": "HW-SW",
    "STG_HW_N1": "N-W",
    "STG_HW_N2": "N",
    "STG_HW_N3": "N-C",
    "STG_HW_N4": "N-E",
    "STG_HW_N5": "NE",
    "STG_HW_C1": "C-UP",
    "STG_HW_C_103": "C",
    "STG_HW_C2": "C",
    "STG_HW_C_102": "C",
    "STG_HW_C_101": "C",
    "STG_HW_C3": "C-LOW",
    "STG_HW_E_TOP": "E-UP",
    "STG_HW_E_MID": "E",
    "STG_HW_E_LOW": "E-LOW",
    "STG_HW_S1": "S-W",
    "STG_HW_S2": "S",
    "STG_HW_S3": "S-C",
    "STG_HW_S4": "S-E",
    "STG_HW_S5": "SE",
}


HALLWAY_SHORT_NAMES["HW_CORE_F1"] = "CORE"
HALLWAY_SHORT_NAMES["F3_HW_AVR_DOOR"] = "DOOR"
for _fl in (2, 3, 4):
    HALLWAY_SHORT_NAMES[f"F{_fl}_HW_CORE_TOP"] = "CORE"

for _fl in range(2, 8):
    HALLWAY_SHORT_NAMES.update({
        f"CT{_fl}_HW_WL": "W-LOB",
        f"CT{_fl}_HW_W": "W",
        f"CT{_fl}_HW_C": "C",
        f"CT{_fl}_HW_E1": "E",
        f"CT{_fl}_HW_E2": "E-END",
        f"CT{_fl}_HW_CORE": "CORE",
    })


def _point_to_segment_distance(
    px: float, py: float, x1: float, y1: float, x2: float, y2: float
) -> float:
    dx = x2 - x1
    dy = y2 - y1
    seg_len_sq = dx * dx + dy * dy
    if seg_len_sq == 0.0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / seg_len_sq))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _draw_treads(c: tk.Canvas, x1: float, y1: float, x2: float, y2: float, color: str) -> None:
    """Draw stair treads across the flight: the flight runs along the box's long side."""
    for i in range(1, 7):
        if (x2 - x1) > (y2 - y1):  # wide box: flight runs east-west, treads are vertical
            tx = x1 + (x2 - x1) * i / 7.0
            c.create_line(tx, y1, tx, y2, fill=color, width=1.0)
        else:
            ty = y1 + (y2 - y1) * i / 7.0
            c.create_line(x1, ty, x2, ty, fill=color, width=1.0)


def _format_node_dropdown_label(node: Node) -> str:
    return f"[{node.floor}F] {node.id} - {node.label}"


def find_route(graph: CampusGraph, start_id: str) -> PathResult:
    """Route to the start's designated exit (placard primary route), else the nearest.

    Every exit is still evaluated with A* (find_nearest_exit) so the panel can compare
    them. If the room's wing has a designated exit and A* can reach it, that route is
    used; if it is blocked, the nearest reachable exit is used instead.
    """
    nearest = find_nearest_exit(graph, start_id)
    primary = PRIMARY_EXITS.get(start_id)
    if not nearest.found or primary is None or nearest.exit_id == primary[0]:
        return nearest
    exit_id, other_stairwell = primary
    # Keep A* inside the designated stairwell: close the other one for this search only.
    closed = [nid for nid in other_stairwell if not graph.nodes[nid].blocked]
    for nid in closed:
        graph.set_node_blocked(nid, True)
    try:
        designated = astar_search(graph, start_id, exit_id)
    finally:
        for nid in closed:
            graph.set_node_blocked(nid, False)
    if not designated.found:
        return nearest
    designated.exit_evaluations = nearest.exit_evaluations
    designated.compute_time_us += nearest.compute_time_us
    return designated


def _stair_name(label: str) -> str:
    """'STAIR: West Stairwell (3F)' -> 'West Stairwell' (drop the prefix and trailing note)."""
    name = re.sub(r"^STAIR:\s*", "", label)
    name = re.sub(r"\s*\([^)]*\)$", "", name)
    # A route can enter a stairwell at its landing or one of its flights; name the stairwell.
    return re.sub(r"\s+(landing|up flight|down flight)$", "", name)


def describe_route(graph: CampusGraph, path: List[str]) -> List[str]:
    """Turn an A* node path into short, readable directions.

    Runs of corridor waypoints collapse into one "follow" step, and a chain of
    stair nodes across floors collapses into one "take the stairs" step.
    """
    steps: List[str] = []
    i = 0
    while i < len(path):
        node = graph.nodes[path[i]]
        if i == 0:
            steps.append(f"Start at {node.label}")
            i += 1
        elif node.is_exit:
            steps.append(f"Leave the building: {node.label}")
            i += 1
        elif node.node_type == "stairs":
            j = i
            while j + 1 < len(path) and graph.nodes[path[j + 1]].node_type == "stairs":
                j += 1
            end_floor = graph.nodes[path[j + 1]].floor if j + 1 < len(path) else graph.nodes[path[j]].floor
            if end_floor == node.floor:
                steps.append(f"Go through the stairwell ({_stair_name(node.label)})")
            else:
                way = "down" if end_floor < node.floor else "up"
                steps.append(f"Take the stairs ({_stair_name(node.label)}) {way} to {end_floor}F")
            i = j + 1
        elif node.node_type == "hallway":
            j = i
            while j + 1 < len(path) and graph.nodes[path[j + 1]].node_type == "hallway":
                j += 1
            last = graph.nodes[path[j]]
            steps.append(
                f"Follow the {node.label}" if j == i else f"Follow the {node.label} to the {last.label}"
            )
            i = j + 1
        else:
            steps.append(f"Go through {node.label}")
            i += 1
    return steps


class EscapePlanApp(ctk.CTk):
    """Main desktop window for Escape Plan: Adamson Campus."""

    def __init__(self) -> None:
        super().__init__()

        self.theme_mode = "light"
        ctk.set_appearance_mode("light")

        self.title("Escape Plan - Adamson University Campus Evacuation System")
        self.geometry("1320x810")
        self.minsize(1060, 680)
        self.state("zoomed")  # open maximized so the floor plan gets the most room

        self.building_graphs: Dict[str, CampusGraph] = {
            "OZ Building (Main + Annex)": build_oz_main_multifloor_graph(),
            "ST Building (Ground + 3rd Floor)": build_st_multifloor_graph(),
            "CT Building (2nd-7th Floor)": build_ct_graph(),
        }
        self.building_visuals: Dict[str, Dict[int, FloorPlanVisuals]] = {
            "OZ Building (Main + Annex)": get_oz_main_floor_visuals(),
            "ST Building (Ground + 3rd Floor)": {
                **get_st_ground_visuals(),
                **get_st_floor3_visuals(),
            },
            "CT Building (2nd-7th Floor)": get_ct_visuals(),
        }

        self.active_building: str = "OZ Building (Main + Annex)"
        self.active_floor: int = 1
        self.selected_start_id: str = "O101"
        self.current_result: Optional[PathResult] = None
        self.hovered_node_id: Optional[str] = None
        self.hovered_edge: Optional[Tuple[str, str]] = None

        self.step_mode_var = tk.BooleanVar(value=True)
        self.speed_var = tk.StringVar(value="Normal")
        self.building_var = tk.StringVar(value=self.active_building)
        self.anim_after_id: Optional[str] = None
        self.anim_step_index: int = 0
        self.viz_open_set: FrozenSet[str] = frozenset()
        self.viz_closed_set: FrozenSet[str] = frozenset()
        self.viz_current_id: Optional[str] = None
        self.viz_show_final_path: bool = False

        self.dropdown_label_to_id: Dict[str, str] = {}
        self.id_to_dropdown_label: Dict[str, str] = {}
        self.floor_buttons: Dict[int, ctk.CTkButton] = {}

        self._build_layout()
        self._sync_building_controls()
        self._bind_shortcuts()
        self._apply_theme()
        self._update_metrics_empty()

    @property
    def graph(self) -> CampusGraph:
        return self.building_graphs[self.active_building]

    @property
    def floor_visual(self) -> FloorPlanVisuals:
        return self.building_visuals[self.active_building][self.active_floor]

    @property
    def palette(self) -> Dict[str, str]:
        return PALETTES[self.theme_mode]

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(0, weight=1)

        # Left column: Architectural Canvas + Building/Floor Switcher + Status Bar
        self.canvas_frame = ctk.CTkFrame(self, corner_radius=14)
        self.canvas_frame.grid(row=0, column=0, padx=(14, 8), pady=14, sticky="nsew")
        self.canvas_frame.grid_rowconfigure(1, weight=1)
        self.canvas_frame.grid_columnconfigure(0, weight=1)

        self.canvas_header = ctk.CTkFrame(self.canvas_frame, fg_color="transparent")
        self.canvas_header.grid(row=0, column=0, padx=14, pady=(10, 4), sticky="ew")
        self.canvas_header.grid_columnconfigure(0, weight=1)

        self.canvas_title_label = ctk.CTkLabel(
            self.canvas_header,
            text="OZ Main Building - 1st Floor",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            anchor="w",
        )
        self.canvas_title_label.grid(row=0, column=0, sticky="w")

        self.floor_tabs_frame = ctk.CTkFrame(self.canvas_header, fg_color="transparent")
        self.floor_tabs_frame.grid(row=0, column=1, sticky="e")

        self.canvas_hint_label = ctk.CTkLabel(
            self.canvas_header,
            text="Click a room to set the start. Right-click to block it.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            anchor="w",
        )
        self.canvas_hint_label.grid(row=1, column=0, columnspan=2, pady=(2, 0), sticky="w")

        self.map_canvas = tk.Canvas(
            self.canvas_frame,
            highlightthickness=1,
            cursor="crosshair",
            takefocus=True,
        )
        self.map_canvas.grid(row=1, column=0, padx=12, pady=(4, 6), sticky="nsew")
        self.map_canvas.bind("<Configure>", lambda _e: self.redraw_canvas())
        self.map_canvas.bind("<Button-1>", self._on_canvas_left_click)
        self.map_canvas.bind("<Button-3>", self._on_canvas_right_click)
        self.map_canvas.bind("<Motion>", self._on_canvas_motion)
        self.map_canvas.bind("<Leave>", self._on_canvas_leave)

        self.status_bar_label = ctk.CTkLabel(
            self.canvas_frame,
            text="Select a room, then find the nearest exit.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            anchor="w",
        )
        self.status_bar_label.grid(row=2, column=0, padx=14, pady=(0, 10), sticky="ew")

        # Right column: Controls & Metrics Rail
        self.side_panel = ctk.CTkScrollableFrame(self, width=356, corner_radius=14)
        self.side_panel.grid(row=0, column=1, padx=(4, 14), pady=14, sticky="ns")
        self.side_panel.grid_columnconfigure(0, weight=1)

        self._build_header_section()
        self._build_controls_section()
        self._build_metrics_section()
        self._build_legend_section()

    def _build_header_section(self) -> None:
        header_box = ctk.CTkFrame(self.side_panel, fg_color="transparent")
        header_box.grid(row=0, column=0, padx=8, pady=(6, 10), sticky="ew")
        header_box.grid_columnconfigure(0, weight=1)

        self.app_title = ctk.CTkLabel(
            header_box,
            text="Escape Plan\nAdamson University Campus",
            font=ctk.CTkFont(family="Segoe UI", size=17, weight="bold"),
            justify="left",
            anchor="w",
        )
        self.app_title.grid(row=0, column=0, sticky="w")

        self.theme_toggle_btn = ctk.CTkButton(
            header_box,
            text="Dark Mode",
            width=92,
            height=28,
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self.toggle_theme,
        )
        self.theme_toggle_btn.grid(row=0, column=1, sticky="e")

    def _build_controls_section(self) -> None:
        self.controls_card = ctk.CTkFrame(self.side_panel)
        self.controls_card.grid(row=1, column=0, padx=6, pady=(0, 10), sticky="ew")
        self.controls_card.grid_columnconfigure(0, weight=1)

        self.building_lbl = ctk.CTkLabel(
            self.controls_card,
            text="Building",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            anchor="w",
        )
        self.building_lbl.grid(row=0, column=0, padx=12, pady=(10, 4), sticky="ew")

        self.building_menu = ctk.CTkOptionMenu(
            self.controls_card,
            values=list(self.building_graphs.keys()),
            variable=self.building_var,
            command=self.select_building,
            height=32,
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=12),
        )
        self.building_menu.grid(row=1, column=0, padx=12, pady=(0, 8), sticky="ew")

        self.start_lbl = ctk.CTkLabel(
            self.controls_card,
            text="Start location",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            anchor="w",
        )
        self.start_lbl.grid(row=2, column=0, padx=12, pady=(2, 4), sticky="ew")

        self.start_var = tk.StringVar(value="")
        self.start_dropdown = ctk.CTkOptionMenu(
            self.controls_card,
            values=[""],
            variable=self.start_var,
            command=self._on_dropdown_selected,
            height=34,
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=12),
        )
        self.start_dropdown.grid(row=3, column=0, padx=12, pady=(0, 10), sticky="ew")

        self.solve_btn = ctk.CTkButton(
            self.controls_card,
            text="Find nearest exit",
            height=40,
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=self.run_evacuation_search,
        )
        self.solve_btn.grid(row=4, column=0, padx=12, pady=(0, 10), sticky="ew")

        viz_row = ctk.CTkFrame(self.controls_card, fg_color="transparent")
        viz_row.grid(row=5, column=0, padx=12, pady=(0, 6), sticky="ew")
        viz_row.grid_columnconfigure(0, weight=1)

        self.step_switch = ctk.CTkSwitch(
            viz_row,
            text="Step-by-step A*",
            variable=self.step_mode_var,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
        )
        self.step_switch.grid(row=0, column=0, sticky="w")

        self.speed_menu = ctk.CTkOptionMenu(
            viz_row,
            values=["Slow", "Normal", "Fast"],
            variable=self.speed_var,
            width=86,
            height=28,
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=12),
        )
        self.speed_menu.grid(row=0, column=1, sticky="e")

        self.clear_hazards_btn = ctk.CTkButton(
            self.controls_card,
            text="Clear hazards (0)",
            height=32,
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self.clear_hazards,
        )
        self.clear_hazards_btn.grid(row=6, column=0, padx=12, pady=(4, 12), sticky="ew")

    def _build_metrics_section(self) -> None:
        self.metrics_card = ctk.CTkFrame(self.side_panel)
        self.metrics_card.grid(row=2, column=0, padx=6, pady=(0, 10), sticky="ew")
        self.metrics_card.grid_columnconfigure(1, weight=1)

        self.metrics_heading = ctk.CTkLabel(
            self.metrics_card,
            text="Route",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            anchor="w",
        )
        self.metrics_heading.grid(row=0, column=0, columnspan=2, padx=12, pady=(10, 4), sticky="ew")

        self.state_banner = ctk.CTkLabel(
            self.metrics_card,
            text="",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            wraplength=304,
            justify="left",
            anchor="w",
        )
        self.state_banner.grid(row=1, column=0, columnspan=2, padx=12, pady=(0, 8), sticky="ew")

        self.metric_value_labels: Dict[str, ctk.CTkLabel] = {}
        self.metric_name_labels: List[ctk.CTkLabel] = []
        fields = [
            ("target_exit", "Exit"),
            ("distance", "Distance"),
            ("expanded", "Nodes"),
            ("compute_us", "Time"),
        ]
        for idx, (key, title) in enumerate(fields, start=2):
            name_lbl = ctk.CTkLabel(
                self.metrics_card,
                text=title,
                font=ctk.CTkFont(family="Segoe UI", size=12),
                anchor="w",
            )
            name_lbl.grid(row=idx, column=0, padx=(12, 6), pady=3, sticky="w")
            self.metric_name_labels.append(name_lbl)

            val_lbl = ctk.CTkLabel(
                self.metrics_card,
                text="--",
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                anchor="e",
                justify="right",
                wraplength=220,  # exit names can be long
            )
            val_lbl.grid(row=idx, column=1, padx=(6, 12), pady=3, sticky="e")
            self.metric_value_labels[key] = val_lbl

        self.path_seq_title = ctk.CTkLabel(
            self.metrics_card,
            text="Directions",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            anchor="w",
        )
        self.path_seq_title.grid(row=6, column=0, columnspan=2, padx=12, pady=(8, 2), sticky="ew")

        self.path_seq_value = ctk.CTkLabel(
            self.metrics_card,
            text="--",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            wraplength=304,
            justify="left",
            anchor="w",
        )
        self.path_seq_value.grid(row=7, column=0, columnspan=2, padx=12, pady=(0, 8), sticky="ew")

        self.exit_eval_title = ctk.CTkLabel(
            self.metrics_card,
            text="Exits compared",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            anchor="w",
        )
        self.exit_eval_title.grid(row=8, column=0, columnspan=2, padx=12, pady=(4, 2), sticky="ew")

        self.exit_eval_value = ctk.CTkLabel(
            self.metrics_card,
            text="--",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            wraplength=304,
            justify="left",
            anchor="w",
        )
        self.exit_eval_value.grid(row=9, column=0, columnspan=2, padx=12, pady=(0, 10), sticky="ew")

    def _build_legend_section(self) -> None:
        self.legend_card = ctk.CTkFrame(self.side_panel)
        self.legend_card.grid(row=3, column=0, padx=6, pady=(0, 8), sticky="ew")
        self.legend_card.grid_columnconfigure(1, weight=1)

        self.legend_heading = ctk.CTkLabel(
            self.legend_card,
            text="Legend",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            anchor="w",
        )
        self.legend_heading.grid(row=0, column=0, columnspan=2, padx=12, pady=(10, 6), sticky="ew")

        self.legend_swatches: List[Tuple[tk.Frame, str]] = []
        self.legend_labels: List[ctk.CTkLabel] = []
        items = [
            ("accent_primary", "Start room"),
            ("exit_stroke", "Route and exit"),
            ("open_stroke", "Search frontier"),
            ("closed_stroke", "Searched node"),
            ("hazard_stroke", "Blocked"),
        ]
        for idx, (color_key, desc) in enumerate(items, start=1):
            swatch = tk.Frame(self.legend_card, width=14, height=14)
            swatch.grid(row=idx, column=0, padx=(12, 8), pady=3, sticky="w")
            self.legend_swatches.append((swatch, color_key))

            lbl = ctk.CTkLabel(
                self.legend_card,
                text=desc,
                font=ctk.CTkFont(family="Segoe UI", size=11),
                anchor="w",
            )
            lbl.grid(row=idx, column=1, padx=(0, 12), pady=3, sticky="w")
            self.legend_labels.append(lbl)

        self.shortcut_label = ctk.CTkLabel(
            self.legend_card,
            text="Enter solve  ·  1-4 floor  ·  Esc finish  ·  Ctrl+R clear  ·  Ctrl+T theme",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            wraplength=304,
            justify="left",
            anchor="w",
        )
        self.shortcut_label.grid(
            row=len(items) + 1, column=0, columnspan=2, padx=12, pady=(6, 10), sticky="ew"
        )

    def _bind_shortcuts(self) -> None:
        self.bind("<Return>", lambda _e: self.run_evacuation_search())
        self.bind("<F5>", lambda _e: self.run_evacuation_search())
        self.bind("<Escape>", lambda _e: self._cancel_animation_and_finish())
        self.bind("<Control-r>", lambda _e: self.clear_hazards())
        self.bind("<Control-R>", lambda _e: self.clear_hazards())
        self.bind("<Control-t>", lambda _e: self.toggle_theme())
        self.bind("<Control-T>", lambda _e: self.toggle_theme())
        for fl in (1, 2, 3, 4):
            self.bind(str(fl), lambda _e, floor=fl: self.select_floor(floor))

    def _sync_building_controls(self) -> None:
        self._cancel_animation()
        self.current_result = None
        self.viz_open_set = frozenset()
        self.viz_closed_set = frozenset()
        self.viz_current_id = None
        self.viz_show_final_path = False
        self.hovered_node_id = None
        self.hovered_edge = None

        # Rebuild floor selector buttons for the active building
        for btn in self.floor_buttons.values():
            btn.destroy()
        self.floor_buttons.clear()

        floors = sorted(self.building_visuals[self.active_building].keys())
        if self.active_floor not in floors:
            self.active_floor = floors[0]

        for col_idx, fl in enumerate(floors):
            btn = ctk.CTkButton(
                self.floor_tabs_frame,
                text=f"{fl}F",
                width=50,
                height=28,
                corner_radius=8,
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                command=lambda floor=fl: self.select_floor(floor),
            )
            btn.grid(row=0, column=col_idx, padx=(4, 0))
            self.floor_buttons[fl] = btn

        # Populate start location dropdown with all selectable rooms across all floors
        selectable = get_selectable_start_nodes(self.graph)
        self.dropdown_label_to_id = {
            _format_node_dropdown_label(node): node.id for node in selectable
        }
        self.id_to_dropdown_label = {v: k for k, v in self.dropdown_label_to_id.items()}

        values = list(self.dropdown_label_to_id.keys())
        self.start_dropdown.configure(values=values)
        if self.selected_start_id not in self.id_to_dropdown_label:
            self.selected_start_id = selectable[0].id
        self.start_var.set(self.id_to_dropdown_label[self.selected_start_id])

        self._update_hazard_count_button()
        self._refresh_floor_tab_styles()
        self.canvas_title_label.configure(text=self.floor_visual.title)
        self._update_metrics_empty()
        self.redraw_canvas()

    def select_building(self, building_name: str) -> None:
        """Switch the map, start list and floors to another campus building."""
        if building_name not in self.building_graphs or building_name == self.active_building:
            return
        self.active_building = building_name
        self.building_var.set(building_name)  # keep the dropdown in step when switched from code
        self.active_floor = 1
        if "ST_CLAB11" in self.graph.nodes:
            self.selected_start_id = "ST_CLAB11"
        else:
            self.selected_start_id = get_selectable_start_nodes(self.graph)[0].id
        self._sync_building_controls()
        self._apply_theme()

    def select_floor(self, floor: int) -> None:
        """Switch the displayed floor plan canvas to the requested floor."""
        if floor not in self.building_visuals[self.active_building]:
            return
        self.active_floor = floor
        self.hovered_node_id = None
        self.hovered_edge = None
        self.canvas_title_label.configure(text=self.floor_visual.title)
        self._refresh_floor_tab_styles()
        self.redraw_canvas()

    def _refresh_floor_tab_styles(self) -> None:
        p = self.palette
        route_floors: Set[int] = set()
        if self.current_result and self.current_result.found:
            route_floors = {self.graph.nodes[nid].floor for nid in self.current_result.path}

        for fl, btn in self.floor_buttons.items():
            in_route = fl in route_floors
            label = f"{fl}F"
            if fl == self.active_floor:
                btn.configure(
                    text=label,
                    fg_color=p["accent_primary"],
                    hover_color=p["accent_primary_hover"],
                    text_color=p["accent_text"],
                )
            else:
                btn.configure(
                    text=label,
                    fg_color=p["secondary_btn"],
                    hover_color=p["secondary_btn_hover"],
                    text_color=p["exit_stroke"] if in_route else p["text_primary"],
                )

    def toggle_theme(self) -> None:
        """Switch between Light Architectural and Dark Dispatch modes."""
        self.theme_mode = "dark" if self.theme_mode == "light" else "light"
        ctk.set_appearance_mode(self.theme_mode)
        self._apply_theme()

    def _apply_theme(self) -> None:
        p = self.palette
        self.configure(fg_color=p["app_bg"])

        self.canvas_frame.configure(fg_color=p["panel_bg"])
        self.side_panel.configure(fg_color=p["panel_bg"])
        for card in (self.controls_card, self.metrics_card, self.legend_card):
            card.configure(fg_color=p["card_bg"], corner_radius=12)

        self.map_canvas.configure(
            bg=p["canvas_bg"], highlightbackground=p["canvas_bg"], highlightcolor=p["accent_primary"]
        )

        self.canvas_title_label.configure(text_color=p["text_primary"])
        self.canvas_hint_label.configure(text_color=p["text_secondary"])
        self.status_bar_label.configure(text_color=p["text_secondary"])
        self.app_title.configure(text_color=p["text_primary"])

        self.theme_toggle_btn.configure(
            text="Light Mode" if self.theme_mode == "dark" else "Dark Mode",
            fg_color=p["secondary_btn"],
            hover_color=p["secondary_btn_hover"],
            text_color=p["text_primary"],
        )

        self.building_lbl.configure(text_color=p["text_primary"])
        self.building_menu.configure(
            fg_color=p["panel_bg"],
            button_color=p["secondary_btn"],
            button_hover_color=p["secondary_btn_hover"],
            text_color=p["text_primary"],
        )
        self.start_lbl.configure(text_color=p["text_primary"])
        self.start_dropdown.configure(
            fg_color=p["panel_bg"],
            button_color=p["accent_primary"],
            button_hover_color=p["accent_primary_hover"],
            text_color=p["text_primary"],
        )
        self.solve_btn.configure(
            fg_color=p["accent_primary"],
            hover_color=p["accent_primary_hover"],
            text_color=p["accent_text"],
        )
        self.step_switch.configure(
            text_color=p["text_primary"],
            progress_color=p["accent_primary"],
        )
        self.speed_menu.configure(
            fg_color=p["panel_bg"],
            button_color=p["secondary_btn"],
            button_hover_color=p["secondary_btn_hover"],
            text_color=p["text_primary"],
        )
        self.clear_hazards_btn.configure(
            fg_color=p["secondary_btn"],
            hover_color=p["secondary_btn_hover"],
            text_color=p["text_primary"],
        )

        self.metrics_heading.configure(text_color=p["text_primary"])
        for lbl in self.metric_name_labels:
            lbl.configure(text_color=p["text_secondary"])
        for lbl in self.metric_value_labels.values():
            lbl.configure(text_color=p["text_primary"])
        self.path_seq_title.configure(text_color=p["text_primary"])
        self.path_seq_value.configure(text_color=p["text_secondary"])
        self.exit_eval_title.configure(text_color=p["text_primary"])
        self.exit_eval_value.configure(text_color=p["text_secondary"])

        self.legend_heading.configure(text_color=p["text_primary"])
        for swatch, key in self.legend_swatches:
            swatch.configure(bg=p[key])
        for lbl in self.legend_labels:
            lbl.configure(text_color=p["text_primary"])
        self.shortcut_label.configure(text_color=p["text_secondary"])

        self._refresh_floor_tab_styles()
        self._refresh_banner_colors()
        self.redraw_canvas()

    def _refresh_banner_colors(self) -> None:
        p = self.palette
        if self.current_result is None:
            color = p["text_secondary"]
        elif self.anim_after_id is not None:
            color = p["open_stroke"]
        elif self.current_result.found:
            color = p["exit_stroke"]
        else:
            color = p["hazard_stroke"]
        self.state_banner.configure(text_color=color)

    def _compute_transform(self) -> Tuple[float, float, float]:
        w = max(self.map_canvas.winfo_width(), 640)
        h = max(self.map_canvas.winfo_height(), 480)
        pad = 12.0
        min_x, max_x, min_y, max_y = self.floor_visual.world_bounds
        kx = self.floor_visual.x_stretch
        world_w = (max_x - min_x) * kx
        world_h = max_y - min_y
        scale = min((w - 2 * pad) / world_w, (h - 2 * pad) / world_h)
        offset_x = (w - world_w * scale) / 2.0 - min_x * scale * kx
        offset_y = (h - world_h * scale) / 2.0 - min_y * scale
        return scale, offset_x, offset_y

    def world_to_canvas(self, wx: float, wy: float) -> Tuple[float, float]:
        scale, ox, oy = self._compute_transform()
        if self.floor_visual.rotate_180:
            # Spin the plan about the centre of its bounds; text labels stay upright.
            min_x, max_x, min_y, max_y = self.floor_visual.world_bounds
            wx, wy = min_x + max_x - wx, min_y + max_y - wy
        return wx * scale * self.floor_visual.x_stretch + ox, wy * scale + oy

    def _node_bbox_canvas(self, node: Node) -> Optional[Tuple[float, float, float, float]]:
        dims = NODE_DIMENSIONS.get(node.id)
        if dims is None:
            return None
        scale, _, _ = self._compute_transform()
        cx, cy = self.world_to_canvas(node.x, node.y)
        half_w = (dims[0] * scale * self.floor_visual.x_stretch) / 2.0
        half_h = (dims[1] * scale) / 2.0
        return cx - half_w, cy - half_h, cx + half_w, cy + half_h

    def _active_floor_nodes(self) -> List[Node]:
        return [n for n in self.graph.nodes.values() if n.floor == self.active_floor]

    def _active_floor_edges(self) -> List[Tuple[str, str, object]]:
        return [
            (u, v, e)
            for u, v, e in self.graph.get_undirected_edges()
            if self.graph.nodes[u].floor == self.active_floor
            and self.graph.nodes[v].floor == self.active_floor
        ]

    def _hit_test_node(self, px: float, py: float) -> Optional[str]:
        scale, _, _ = self._compute_transform()
        for node in self._active_floor_nodes():
            bbox = self._node_bbox_canvas(node)
            if bbox is not None:
                x1, y1, x2, y2 = bbox
                if x1 <= px <= x2 and y1 <= py <= y2:
                    return node.id
            else:
                cx, cy = self.world_to_canvas(node.x, node.y)
                radius = max(11.0, 1.15 * scale)
                if math.hypot(px - cx, py - cy) <= radius:
                    return node.id
        return None

    def _orthogonal_points_world(self, node_u: Node, node_v: Node) -> List[Tuple[float, float]]:
        """Return 2 or 3 world-space points forming a 90-degree orthogonal path."""
        dx = abs(node_u.x - node_v.x)
        dy = abs(node_u.y - node_v.y)
        if dx < 0.8 or dy < 0.8:
            return [(node_u.x, node_u.y), (node_v.x, node_v.y)]

        # Route rooms and exits into their adjacent corridor along the corridor's true axis.
        if (node_u.node_type == "hallway") ^ (node_v.node_type == "hallway"):
            hall = node_u if node_u.node_type == "hallway" else node_v
            other = node_v if node_u.node_type == "hallway" else node_u
            is_vertical_corridor = any(
                tok in hall.id for tok in ("SPINE", "_SP_", "_E_", "_W_")
            )
            # North stairwells open onto the east-west north passage, not the spine.
            if is_vertical_corridor and not (
                other.node_type == "stairs" and "NORTH" in other.id
            ):
                elbow = (hall.x, other.y)
            else:
                elbow = (other.x, hall.y)
        elif node_u.node_type == "stairs" or node_v.node_type == "stairs":
            stair = node_u if node_u.node_type == "stairs" else node_v
            other = node_v if stair is node_u else node_u
            sw, sh = NODE_DIMENSIONS.get(stair.id, (0.0, 0.0))
            # Leave a wide (east-west) flight along its length, a tall one straight out.
            elbow = (other.x, stair.y) if sw > sh else (stair.x, other.y)
        elif "SPINE" in node_v.id or "SP_" in node_v.id or "_E_" in node_v.id:
            elbow = (node_v.x, node_u.y)
        elif "SPINE" in node_u.id or "SP_" in node_u.id or "_E_" in node_u.id:
            elbow = (node_u.x, node_v.y)
        else:
            elbow = (node_v.x, node_u.y)

        return [(node_u.x, node_u.y), elbow, (node_v.x, node_v.y)]

    def _orthogonal_points_canvas(self, node_u: Node, node_v: Node) -> List[Tuple[float, float]]:
        return [self.world_to_canvas(wx, wy) for wx, wy in self._orthogonal_points_world(node_u, node_v)]

    def _hit_test_edge(self, px: float, py: float) -> Optional[Tuple[str, str]]:
        best_edge: Optional[Tuple[str, str]] = None
        best_dist = 11.0
        for u, v, _edge in self._active_floor_edges():
            pts = self._orthogonal_points_canvas(self.graph.nodes[u], self.graph.nodes[v])
            for idx in range(len(pts) - 1):
                dist = _point_to_segment_distance(
                    px, py, pts[idx][0], pts[idx][1], pts[idx + 1][0], pts[idx + 1][1]
                )
                if dist < best_dist:
                    best_dist = dist
                    best_edge = (u, v)
        return best_edge

    def _on_dropdown_selected(self, label: str) -> None:
        node_id = self.dropdown_label_to_id.get(label)
        if node_id:
            self.set_start_node(node_id)

    def set_start_node(self, node_id: str) -> None:
        """Select a room/lab/office/stairwell as the evacuation origin."""
        if node_id not in self.graph.nodes:
            return
        node = self.graph.nodes[node_id]
        if node.is_exit or node.node_type == "hallway":
            return

        self.selected_start_id = node_id
        dropdown_label = self.id_to_dropdown_label.get(node_id)
        if dropdown_label:
            self.start_var.set(dropdown_label)

        # Switch canvas to the selected room's floor for immediate visual confirmation.
        if node.floor != self.active_floor:
            self.select_floor(node.floor)

        self.status_bar_label.configure(
            text=f"Start set to [{node.floor}F] {node.label}."
        )
        if self.current_result is not None:
            self.run_evacuation_search(force_instant=True)
        else:
            self.redraw_canvas()

    def _on_canvas_left_click(self, event: tk.Event) -> None:
        self.map_canvas.focus_set()
        node_id = self._hit_test_node(event.x, event.y)
        if node_id is None:
            return
        node = self.graph.nodes[node_id]
        if node.node_type in {"room", "lab", "office", "stairs"}:
            self.set_start_node(node_id)
        elif node.is_exit:
            self.status_bar_label.configure(
                text=f"{node.label} is a ground-floor exit. Right-click to toggle hazard block."
            )
        else:
            self.status_bar_label.configure(
                text=f"{node.label} is a hallway junction. Right-click to toggle hazard block."
            )

    def _on_canvas_right_click(self, event: tk.Event) -> None:
        self.map_canvas.focus_set()
        node_id = self._hit_test_node(event.x, event.y)
        if node_id is not None:
            blocked = self.graph.toggle_node_blocked(node_id)
            state_txt = "BLOCKED (Fire Hazard)" if blocked else "CLEARED"
            self.status_bar_label.configure(
                text=f"Node {self.graph.nodes[node_id].label} marked {state_txt}."
            )
            self._update_hazard_count_button()
            self.run_evacuation_search(force_instant=True)
            return

        edge_pair = self._hit_test_edge(event.x, event.y)
        if edge_pair is not None:
            u, v = edge_pair
            blocked = self.graph.toggle_edge_blocked(u, v)
            state_txt = "BLOCKED (weight = inf)" if blocked else "CLEARED"
            self.status_bar_label.configure(
                text=f"Corridor {u} <-> {v} marked {state_txt}."
            )
            self._update_hazard_count_button()
            self.run_evacuation_search(force_instant=True)

    def _on_canvas_motion(self, event: tk.Event) -> None:
        node_id = self._hit_test_node(event.x, event.y)
        edge_pair = None if node_id is not None else self._hit_test_edge(event.x, event.y)
        if node_id != self.hovered_node_id or edge_pair != self.hovered_edge:
            self.hovered_node_id = node_id
            self.hovered_edge = edge_pair
            if node_id is not None:
                node = self.graph.nodes[node_id]
                hazard_note = " [BLOCKED]" if node.blocked else ""
                action = (
                    "Left-click: Set Start | Right-click: Toggle Hazard"
                    if node.node_type in {"room", "lab", "office", "stairs"}
                    else "Right-click: Toggle Hazard"
                )
                self.status_bar_label.configure(
                    text=f"[{node.floor}F] {node.label}{hazard_note} - {action}"
                )
            elif edge_pair is not None:
                u, v = edge_pair
                edge = self.graph.get_edge(u, v)
                dist_txt = f"{edge.distance:.1f} m" if edge else ""
                blk_txt = " [BLOCKED]" if edge and edge.blocked else ""
                self.status_bar_label.configure(
                    text=f"Corridor {u} <-> {v} ({dist_txt}){blk_txt} - Right-click: Toggle Hazard"
                )
            self.redraw_canvas()

    def _on_canvas_leave(self, _event: tk.Event) -> None:
        if self.hovered_node_id is not None or self.hovered_edge is not None:
            self.hovered_node_id = None
            self.hovered_edge = None
            self.redraw_canvas()

    def _count_active_hazards(self) -> int:
        blocked_nodes = sum(1 for n in self.graph.nodes.values() if n.blocked)
        blocked_edges = sum(1 for _u, _v, e in self.graph.get_undirected_edges() if e.blocked)
        return blocked_nodes + blocked_edges

    def _update_hazard_count_button(self) -> None:
        count = self._count_active_hazards()
        self.clear_hazards_btn.configure(text=f"Clear hazards ({count})")

    def clear_hazards(self) -> None:
        """Remove every blocked node and edge and recompute route if active."""
        self.graph.clear_all_hazards()
        self._update_hazard_count_button()
        self.status_bar_label.configure(text="All fire hazards cleared.")
        if self.current_result is not None:
            self.run_evacuation_search(force_instant=True)
        else:
            self.redraw_canvas()

    def _cancel_animation(self) -> None:
        if self.anim_after_id is not None:
            self.after_cancel(self.anim_after_id)
            self.anim_after_id = None

    def _cancel_animation_and_finish(self) -> None:
        if self.anim_after_id is not None and self.current_result is not None:
            self._cancel_animation()
            self._finish_visualization()

    def run_evacuation_search(self, force_instant: bool = False) -> None:
        """Compute the optimal nearest-exit evacuation route and visualize it."""
        self._cancel_animation()

        start_floor = self.graph.nodes[self.selected_start_id].floor
        if not force_instant and start_floor != self.active_floor:
            self.select_floor(start_floor)

        result = find_route(self.graph, self.selected_start_id)
        self.current_result = result
        self.viz_open_set = frozenset()
        self.viz_closed_set = frozenset()
        self.viz_current_id = None
        self.viz_show_final_path = False

        if self.step_mode_var.get() and not force_instant and result.steps:
            self.anim_step_index = 0
            self.state_banner.configure(
                text=f"Searching from {self.selected_start_id} ({start_floor}F)..."
            )
            self._refresh_banner_colors()
            self._advance_animation_step()
        else:
            if result.steps:
                last_step = result.steps[-1]
                self.viz_open_set = last_step.open_set
                self.viz_closed_set = last_step.closed_set
            self._finish_visualization()

    def _advance_animation_step(self) -> None:
        if self.current_result is None or self.anim_step_index >= len(self.current_result.steps):
            self.anim_after_id = None
            self._finish_visualization()
            return

        step = self.current_result.steps[self.anim_step_index]
        total_steps = len(self.current_result.steps)
        self.viz_current_id = step.current_id
        self.viz_open_set = step.open_set
        self.viz_closed_set = step.closed_set

        step_floor = self.graph.nodes[step.current_id].floor
        if step_floor != self.active_floor:
            self.select_floor(step_floor)

        self.state_banner.configure(
            text=(
                f"Step {self.anim_step_index + 1}/{total_steps} · floor {step_floor}: "
                f"{step.current_id}  g {step.g_score:.1f}  f {step.f_score:.1f}"
            )
        )
        self.metric_value_labels["target_exit"].configure(text="Searching...")
        self.metric_value_labels["distance"].configure(text=f"{step.g_score:.1f} m")
        self.metric_value_labels["expanded"].configure(text=str(self.anim_step_index + 1))
        self.metric_value_labels["compute_us"].configure(
            text=f"{self.current_result.compute_time_us:.1f} us"
        )
        self._refresh_banner_colors()
        self.redraw_canvas()

        self.anim_step_index += 1
        delay = SPEED_DELAY_MS.get(self.speed_var.get(), 190)
        self.anim_after_id = self.after(delay, self._advance_animation_step)

    def _finish_visualization(self) -> None:
        self.anim_after_id = None
        self.viz_current_id = None
        result = self.current_result
        if result is None:
            self._update_metrics_empty()
            self._refresh_floor_tab_styles()
            self.redraw_canvas()
            return

        if result.found:
            self.viz_show_final_path = True
            # The search frontier/explored marks served the animation; with the route
            # shown they only look like extra route points, so clear them.
            self.viz_open_set = frozenset()
            self.viz_closed_set = frozenset()
            start_floor = self.graph.nodes[result.start_id].floor
            floor_note = f" (from {start_floor}F via stairs to 1F)" if start_floor > 1 else ""
            self.state_banner.configure(
                text=f"Route found via {result.exit_label}{floor_note}.{self._designated_note(result)}"
            )
            self.metric_value_labels["target_exit"].configure(text=result.exit_label or "--")
            self.metric_value_labels["distance"].configure(text=f"{result.total_distance:.1f} m")
            self.metric_value_labels["expanded"].configure(text=str(result.nodes_expanded))
            self.metric_value_labels["compute_us"].configure(
                text=f"{result.compute_time_us:.1f} us"
            )
            steps = describe_route(self.graph, result.path)
            self.path_seq_value.configure(
                text="\n".join(f"{i}. {step}" for i, step in enumerate(steps, start=1))
            )
        else:
            self.viz_show_final_path = False
            self.state_banner.configure(
                text=f"No route: {result.error_reason or 'No path found.'}"
            )
            self.metric_value_labels["target_exit"].configure(text="None reachable")
            self.metric_value_labels["distance"].configure(text="No route")
            self.metric_value_labels["expanded"].configure(text=str(result.nodes_expanded))
            self.metric_value_labels["compute_us"].configure(
                text=f"{result.compute_time_us:.1f} us"
            )
            self.path_seq_value.configure(text="No unblocked path available.")

        if result.exit_evaluations:
            # Nearest first, blocked ones last, by name rather than node ID
            ordered = sorted(result.exit_evaluations, key=lambda ev: ev.distance)
            eval_lines = [
                f"{ev.exit_label}: {ev.distance:.1f} m"
                if ev.reachable
                else f"{ev.exit_label}: blocked"
                for ev in ordered
            ]
            self.exit_eval_value.configure(text="\n".join(eval_lines))
        else:
            self.exit_eval_value.configure(text="No unblocked exits available.")

        self._refresh_floor_tab_styles()
        self._refresh_banner_colors()
        self.redraw_canvas()

    def _designated_note(self, result: PathResult) -> str:
        """Say so when the wing's designated exit is not the shortest walk."""
        primary = PRIMARY_EXITS.get(result.start_id)
        if primary is None or primary[0] != result.exit_id:
            return ""
        reachable = [ev for ev in result.exit_evaluations if ev.reachable]
        if not reachable:
            return ""
        best = min(reachable, key=lambda ev: ev.distance)
        if best.exit_id == result.exit_id:
            return ""
        return (
            f" This wing's designated stair (placard route); the nearest exit is "
            f"{best.exit_label} at {best.distance:.1f} m."
        )

    def _update_metrics_empty(self) -> None:
        self.state_banner.configure(
            text=(
                "Pick a room, then find the nearest exit."
            )
        )
        for key in self.metric_value_labels:
            self.metric_value_labels[key].configure(text="--")
        self.path_seq_value.configure(text="—")
        self.exit_eval_value.configure(text="—")
        self._refresh_banner_colors()

    def redraw_canvas(self) -> None:
        """Render the architectural floor plan, corridor zones, search frontier, and route."""
        c = self.map_canvas
        p = self.palette
        vis = self.floor_visual
        c.delete("all")

        scale, _, _ = self._compute_transform()

        # 1. Building perimeter shell(s) (double-wall architectural border)
        for shell in (vis.shell_polygon, *vis.extra_shells):
            pts: List[float] = []
            for wx, wy in shell:
                cx, cy = self.world_to_canvas(wx, wy)
                pts.extend([cx, cy])
            c.create_polygon(
                pts,
                fill=p["floor_fill"],
                outline=p["wall_stroke"],
                width=max(3, int(0.32 * scale)),
            )

        # 2. Walkable architectural corridor bands behind partitions
        for x1_w, y1_w, x2_w, y2_w in vis.corridor_rects:
            x1, y1 = self.world_to_canvas(x1_w, y1_w)
            x2, y2 = self.world_to_canvas(x2_w, y2_w)
            c.create_rectangle(x1, y1, x2, y2, fill=p["corridor_fill"], outline="")

        # 3. Non-routing architectural bays (Restrooms WC, Courtyard, Open Galleries)
        for box in vis.extra_boxes:
            self._draw_architectural_box(box, scale)

        # Wing headers
        for wx, wy, caption in vis.wing_labels:
            cx, cy = self.world_to_canvas(wx, wy)
            c.create_text(
                cx,
                cy,
                text=caption,
                fill=p["wing_label"],
                font=("Segoe UI", max(8, int(0.72 * scale)), "bold"),
            )

        # 4. Same-floor corridor edges & doorway links (orthogonal 90-degree segments)
        for u, v, edge in self._active_floor_edges():
            node_u = self.graph.nodes[u]
            node_v = self.graph.nodes[v]
            pts = self._orthogonal_points_canvas(node_u, node_v)
            flat_pts = [coord for pt in pts for coord in pt]

            is_hovered = self.hovered_edge in ((u, v), (v, u))
            is_endpoint_blocked = node_u.blocked or node_v.blocked

            # Midpoint along the longest orthogonal segment for label / hazard X
            if len(pts) == 3:
                seg1 = math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
                seg2 = math.hypot(pts[2][0] - pts[1][0], pts[2][1] - pts[1][1])
                mx, my = (
                    ((pts[0][0] + pts[1][0]) / 2.0, (pts[0][1] + pts[1][1]) / 2.0)
                    if seg1 >= seg2
                    else ((pts[1][0] + pts[2][0]) / 2.0, (pts[1][1] + pts[2][1]) / 2.0)
                )
            else:
                mx, my = (pts[0][0] + pts[1][0]) / 2.0, (pts[0][1] + pts[1][1]) / 2.0

            if edge.blocked:
                c.create_line(
                    *flat_pts, fill=p["hazard_stroke"], width=3.0, dash=(6, 4)
                )
                r = 7.0
                c.create_line(mx - r, my - r, mx + r, my + r, fill=p["hazard_stroke"], width=2.5)
                c.create_line(mx - r, my + r, mx + r, my - r, fill=p["hazard_stroke"], width=2.5)
            else:
                line_color = p["hover_ring"] if is_hovered else p["edge_normal"]
                if is_endpoint_blocked:
                    line_color = p["hazard_stroke"]
                line_width = 3.2 if is_hovered else (2.4 if edge.is_stairs else 1.8)
                dash = (4, 3) if edge.is_stairs else None
                c.create_line(*flat_pts, fill=line_color, width=line_width, dash=dash)

        # 5. Active evacuation route segments on the current floor
        stair_transition_notes: Dict[str, str] = {}
        on_path_nodes: Set[str] = set()
        if self.viz_show_final_path and self.current_result and self.current_result.found:
            path = self.current_result.path
            on_path_nodes = set(path)
            for idx in range(len(path) - 1):
                u_id = path[idx]
                v_id = path[idx + 1]
                n1 = self.graph.nodes[u_id]
                n2 = self.graph.nodes[v_id]
                if n1.floor == self.active_floor and n2.floor == self.active_floor:
                    pts = self._orthogonal_points_canvas(n1, n2)
                    flat_pts = [coord for pt in pts for coord in pt]
                    c.create_line(
                        *flat_pts,
                        fill=p["exit_stroke"],
                        width=4.6,
                        arrow=tk.LAST,
                        arrowshape=(11, 13, 5),
                        joinstyle=tk.MITER,
                    )
                elif n1.floor == self.active_floor and n2.floor != self.active_floor:
                    direction = "DOWN" if n2.floor < n1.floor else "UP"
                    stair_transition_notes[u_id] = f"{direction}->{n2.floor}F"
                elif n2.floor == self.active_floor and n1.floor != self.active_floor:
                    stair_transition_notes[v_id] = f"FROM {n1.floor}F"

        # 6. Draw all nodes on the current floor
        for node in self._active_floor_nodes():
            self._draw_node(node, scale, on_path_nodes, stair_transition_notes.get(node.id))

        # 7. Route steps into, out of or inside a stairwell run over the stair boxes
        #    (e.g. across a landing or over an elevator), so redraw them on top.
        if on_path_nodes:
            path = self.current_result.path
            for idx in range(len(path) - 1):
                n1 = self.graph.nodes[path[idx]]
                n2 = self.graph.nodes[path[idx + 1]]
                if (
                    n1.floor == n2.floor == self.active_floor
                    and "stairs" in (n1.node_type, n2.node_type)
                ):
                    pts = self._orthogonal_points_canvas(n1, n2)
                    c.create_line(
                        *[coord for pt in pts for coord in pt],
                        fill=p["exit_stroke"], width=4.6,
                        arrow=tk.LAST, arrowshape=(11, 13, 5), joinstyle=tk.MITER,
                    )

    def _draw_architectural_box(self, box: ArchitecturalBox, scale: float) -> None:
        c = self.map_canvas
        p = self.palette
        cx, cy = self.world_to_canvas(box.x, box.y)
        if box.points:
            pts = [coord for wx, wy in box.points for coord in self.world_to_canvas(wx, wy)]
            c.create_polygon(pts, fill=p["room_fill"], outline=p["room_stroke"], width=1.2)
            if box.label:
                c.create_text(cx, cy, text=box.label, fill=p["text_secondary"], font=("Segoe UI", max(7, min(9, int(0.55 * scale))), "bold"))
            return
        hw = (box.w * scale * self.floor_visual.x_stretch) / 2.0
        hh = (box.h * scale) / 2.0
        x1, y1, x2, y2 = cx - hw, cy - hh, cx + hw, cy + hh

        if box.kind == "courtyard":
            c.create_rectangle(x1, y1, x2, y2, fill=p["canvas_bg"], outline=p["wall_stroke"], width=1.4)
            if box.label:
                c.create_text(cx, cy, text=box.label, fill=p["text_secondary"], font=("Segoe UI", 8, "bold"))
            return

        if box.kind == "shaft":
            c.create_rectangle(x1, y1, x2, y2, fill=p["canvas_bg"], outline=p["wall_stroke"], width=1.4)
            c.create_line(x1, y1, x2, y2, fill=p["wall_stroke"], width=1.2)
            c.create_line(x1, y2, x2, y1, fill=p["wall_stroke"], width=1.2)
            return

        fill_col = p["room_fill"]
        c.create_rectangle(x1, y1, x2, y2, fill=fill_col, outline=p["room_stroke"], width=1.2)
        if box.kind == "stair":
            # Tread lines, the usual floor-plan stair symbol (fits where a text label would not).
            _draw_treads(c, x1, y1, x2, y2, p["room_stroke"])
        if box.kind == "wc":
            mid_x = (x1 + x2) / 2.0
            c.create_line(mid_x, y1, mid_x, y2, fill=p["room_stroke"], width=1.0)
        if box.label:
            c.create_text(cx, cy, text=box.label, fill=p["text_secondary"], font=("Segoe UI", max(7, min(9, int(0.55 * scale))), "bold"))

    def _resolve_node_colors(
        self, node: Node, on_path_nodes: Set[str], stair_note: Optional[str]
    ) -> Tuple[str, str, str]:
        """Return (fill, outline, text_color) for a node."""
        p = self.palette
        if node.blocked:
            return p["panel_bg"], p["hazard_stroke"], p["hazard_stroke"]
        if node.id == self.selected_start_id:
            return p["accent_primary"], p["accent_primary"], p["accent_text"]
        if node.id == self.viz_current_id:
            return p["panel_bg"], p["current_ring"], p["open_stroke"]
        if node.is_exit:
            return p["panel_bg"], p["exit_stroke"], p["exit_stroke"]
        if stair_note:
            return p["panel_bg"], p["exit_stroke"], p["exit_stroke"]
        if node.id in on_path_nodes and self.viz_show_final_path:
            return p["panel_bg"], p["exit_stroke"], p["exit_stroke"]
        if node.id in self.viz_open_set:
            return p["panel_bg"], p["open_stroke"], p["open_stroke"]
        if node.id in self.viz_closed_set:
            return p["panel_bg"], p["closed_stroke"], p["closed_stroke"]
        if node.node_type == "hallway":
            return p["hallway_fill"], p["hallway_stroke"], p["text_primary"]
        return p["room_fill"], p["room_stroke"], p["text_primary"]

    def _draw_node(
        self,
        node: Node,
        scale: float,
        on_path_nodes: Set[str],
        stair_note: Optional[str],
    ) -> None:
        c = self.map_canvas
        p = self.palette
        fill, outline, text_color = self._resolve_node_colors(
            node, on_path_nodes, stair_note
        )
        is_hovered = node.id == self.hovered_node_id

        bbox = self._node_bbox_canvas(node)
        if bbox is None:
            cx, cy = self.world_to_canvas(node.x, node.y)
            r = max(11.0, 1.05 * scale)
            border_w = 3.0 if is_hovered else 1.8
            c.create_oval(
                cx - r,
                cy - r,
                cx + r,
                cy + r,
                fill=fill,
                outline=p["hover_ring"] if is_hovered else outline,
                width=border_w,
            )
            short_name = HALLWAY_SHORT_NAMES.get(node.id, node.id)
            c.create_text(
                cx,
                cy,
                text="X" if node.blocked else short_name,
                fill=text_color,
                font=("Segoe UI", max(7, int(0.54 * scale)), "bold"),
            )
            return

        x1, y1, x2, y2 = bbox
        border_w = 3.0 if is_hovered else 1.6
        c.create_rectangle(
            x1,
            y1,
            x2,
            y2,
            fill=fill,
            outline=p["hover_ring"] if is_hovered else outline,
            width=border_w,
        )

        cx = (x1 + x2) / 2.0
        cy = (y1 + y2) / 2.0
        if node.id in ST_PLACARD_LABELS:
            display_code = ST_PLACARD_LABELS[node.id]
        else:
            display_code = node.label.split("(", 1)[0].strip() if node.floor > 1 else node.id
            if node.node_type == "stairs":
                display_code = "Stair"
            elif node.is_exit:
                display_code = node.label.split(":", 1)[0].strip().title()

        if node.node_type == "stairs" and not display_code:
            # Narrow stairwell: draw treads instead of a label that would not fit.
            _draw_treads(c, x1, y1, x2, y2, outline)
        is_multiline = "\n" in display_code
        title_font_sz = (
            max(6, min(9, int(0.48 * scale)))
            if is_multiline
            else max(7, min(11, int(0.64 * scale)))
        )
        box_h = y2 - y1

        c.create_text(
            cx,
            cy,
            text=display_code,
            fill=text_color,
            justify="center",
            font=("Segoe UI", title_font_sz, "bold"),
        )

        if node.blocked:
            c.create_line(x1 + 3, y1 + 3, x2 - 3, y2 - 3, fill=p["hazard_stroke"], width=1.6)
            c.create_line(x1 + 3, y2 - 3, x2 - 3, y1 + 3, fill=p["hazard_stroke"], width=1.6)


def main() -> None:
    app = EscapePlanApp()
    app.mainloop()


if __name__ == "__main__":
    main()
