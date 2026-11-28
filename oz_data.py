"""Adamson University OZ Building (Main 1F-4F & Labs Annex 1F-2F) topologies."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict, List, Tuple

from data_structures import CampusGraph, Node

# Original Floor 1 shell polygon kept for standalone Floor 1 compatibility.
FLOOR1_BUILDING_OUTLINES: List[List[Tuple[float, float]]] = [
    [
        (2.5, 29.5),
        (32.5, 29.5),
        (32.5, 11.5),
        (41.0, 1.5),
        (59.0, 1.5),
        (59.0, 48.5),
        (28.5, 48.5),
        (28.5, 42.0),
        (23.5, 42.0),
        (23.5, 48.5),
        (2.5, 48.5),
    ]
]


@dataclass(frozen=True)
class ArchitecturalBox:
    """Non-routing architectural feature (wall bay, restroom, or fire extinguisher)."""

    x: float
    y: float
    w: float
    h: float
    label: str
    kind: str  # "wc", "courtyard", "hall_band", "gallery"
    points: Tuple[Tuple[float, float], ...] = ()  # optional outline for non-rectangular rooms


@dataclass(frozen=True)
class FloorPlanVisuals:
    """Architectural rendering blueprint for a single floor of a building."""

    floor: int
    title: str
    shell_polygon: List[Tuple[float, float]]
    corridor_rects: List[Tuple[float, float, float, float]]
    extra_boxes: List[ArchitecturalBox]
    fire_extinguishers: List[Tuple[float, float]]
    wing_labels: List[Tuple[float, float, str]]
    world_bounds: Tuple[float, float, float, float]  # min_x, max_x, min_y, max_y
    extra_shells: Tuple[List[Tuple[float, float]], ...] = ()
    x_stretch: float = 1.0  # draw-only widening so the plan keeps its placard proportions
    rotate_180: bool = False  # draw-only: turn the plan so north is at the top of the screen


# Shared OZ Main Building perimeter traced from the Ground Floor placard
# (IMG_5170): a south wing along the bottom and an east wing whose north end
# is cut by a long diagonal wall running from the north stair up to the
# north-east corner.
#   Grid used for every OZ Main floor (metres):
#     South wing  : north rooms y 35.6-41.6, corridor y 41.6-43.6, south rooms y 43.6-48.4
#     East wing   : west rooms x 34.4-44.2, spine corridor x 44.3-47.9, east rooms x 48.2-58.8
# Draw-only width factor for the OZ plans: 1.0 = as traced, below 1.0 = narrower/taller.
OZ_X_STRETCH = 0.8

# Elevator in the central stair core (every floor); non-routing, never used to evacuate.
OZ_ELEVATOR_BOX = ArchitecturalBox(30.3, 37.45, 2.2, 2.3, "ELEV", "room_bay")  # top of the middle column

# North restrooms under the slanted wall, stacked north-south (male above female, per placard).
OZ_NORTH_CR_BOXES = [
    ArchitecturalBox(42.0, 10.3, 3.2, 1.6, "M. CR", "room_bay"),
    ArchitecturalBox(42.0, 11.9, 3.2, 1.6, "F. CR", "room_bay"),
]

OZ_MAIN_SHELL_F1: List[Tuple[float, float]] = [
    (2.5, 35.6),
    (34.2, 35.6),
    (34.2, 12.0),
    (59.0, 1.5),
    (59.0, 48.5),
    (2.5, 48.5),
]

# Upper-floor perimeters share the exact L-shaped OZ Main footprint above 1F.
OZ_UPPER_SHELL: List[Tuple[float, float]] = OZ_MAIN_SHELL_F1

OZ_F4_SHELL: List[Tuple[float, float]] = OZ_UPPER_SHELL

# OZ Laboratories annex: right-angled triangle north-west of the south wing,
# separated from it by an open walkway (placard alternate escape route).
OZ_LABS_SHELL: List[Tuple[float, float]] = [
    (2.1, 31.9),
    (24.3, 17.6),
    (28.7, 17.6),
    (28.7, 31.9),
]

# Corridor floor bands (x1, y1, x2, y2) drawn behind nodes to form continuous hallways.
OZ_MAIN_CORRIDORS: List[Tuple[float, float, float, float]] = [
    (2.5, 41.6, 47.9, 43.6),   # South Wing East-West corridor
    (26.9, 41.6, 34.9, 48.4),  # Main lobby leading down to Exit 2
    (44.3, 8.0, 47.9, 43.6),   # East Wing North-South spine (top kept below the diagonal wall)
    (34.2, 12.8, 44.3, 14.7),  # North passage past the north stair to Exit 4
    (26.9, 38.7, 34.0, 41.6),  # Under the core stairs and elevator, from the stair to the EXIT 3 door
]

# 3F/4F: same corridors minus the ground-floor lobby; spine runs to the south wall.
OZ_F23_CORRIDORS: List[Tuple[float, float, float, float]] = [
    (2.5, 41.6, 47.9, 43.6),
    (44.3, 8.0, 47.9, 43.6),   # 2F/3F: spine stops at the south corridor (CL 14 / AVR fill below)
    (39.9, 12.8, 44.3, 14.7),
    (26.9, 38.7, 34.0, 41.6),  # Passage below the core stairs and elevator
]

OZ_UPPER_CORRIDORS: List[Tuple[float, float, float, float]] = [
    (2.5, 41.6, 47.9, 43.6),
    (44.3, 8.0, 47.9, 48.4),
    (39.9, 12.8, 44.3, 14.7),  # short landing; the north-west corner is all stairwell
    (26.9, 38.7, 34.0, 41.6),  # Passage below the core stairs and elevator
]

OZ_LABS_CORRIDORS: List[Tuple[float, float, float, float]] = [
    (11.5, 26.0, 28.2, 27.2),  # Annex east-west corridor
    (25.6, 18.4, 28.2, 27.2),  # Annex corridor up to the annex stair
]

# Room box sizes (width_m, height_m) centered on each node.
NODE_DIMENSIONS: Dict[str, Tuple[float, float]] = {
    # OZ Main Floor 1 (traced from Ground Floor evacuation placard)
    "O101": (8.2, 4.6),
    "O101B": (7.8, 4.6),
    "OFFME": (7.6, 4.6),
    "SQLME": (9.6, 4.6),
    "MDR": (5.0, 5.6),
    "ECE_DEPT": (5.1, 5.6),
    "ME_DEPT": (5.0, 5.6),
    "MECLAB": (9.6, 8.4),
    "STAIR_MAIN_UP": (2.6, 2.3),
    "STAIR_NORTH_F1": (5.4, 1.3),  # same footprint as the upper floors' up flight
    "OZ107": (9.6, 2.4),
    "WSPLAB": (9.6, 3.0),
    "OZ108": (9.6, 3.4),
    "MACSHP": (9.6, 8.6),
    "HYLAB": (10.6, 13.2),
    "CHERM": (10.6, 3.2),
    "LABOF": (10.6, 4.0),
    "O110": (10.6, 3.7),
    "MELAB": (10.6, 4.2),
    "LABOP": (10.6, 3.9),
    "CHE_UOLAB": (10.6, 8.4),
    "EXIT_1_SOUTH": (2.0, 2.0),
    "EXIT_2_SOUTH": (4.0, 1.8),
    "EXIT_4_NORTH": (2.0, 1.3),
    "EXIT_3_LOBBY": (1.4, 1.2),
    # OZ Main Floor 2
    "F2_GARC": (4.6, 4.6),
    "F2_SDLAB": (6.8, 4.6),
    "F2_CE_FACRM": (6.8, 4.6),
    "F2_COE_CLNRM": (6.8, 4.6),
    "F2_CALAB": (6.8, 4.6),
    "F2_CL14": (12.5, 4.6),
    "F2_CL15": (10.6, 6.9),
    "F2_CELRM": (8.9, 5.6),
    "F2_BDLAB": (6.7, 5.6),
    "F2_STAIR_MAIN": (2.6, 2.3),
    "F2_STAIR_WEST": (2.2, 2.3),
    "F3_STAIR_WEST": (2.2, 2.3),
    "F4_STAIR_WEST": (2.2, 2.3),
    "F2_DEAN_OFFICE": (9.6, 7.4),
    "F2_EE_DPT": (9.6, 3.6),
    "F2_EE_FRM": (9.6, 3.6),
    "F2_CPEDPT": (9.6, 3.6),
    "F2_CPEFRM": (9.6, 3.6),
    "F2_OZ_CONF": (9.6, 4.2),
    "F2_STAIR_NORTH": (5.4, 1.3),     # lower half: flight going down
    "F2_STAIR_NORTH_UP": (5.4, 1.3),  # upper half: flight going up
    # East column sized from the wall positions on the 2F placard (IMG_5167)
    "F2_ELECL": (10.6, 5.5),
    "F2_EEDPR": (10.6, 5.6),
    "F2_ACDC_MCLAB": (10.6, 6.3),
    "F2_PRDEA": (10.6, 2.6),
    "F2_COE_CNLAB": (10.6, 5.6),
    "F2_CDLAB": (10.6, 4.0),
    "F2_COEAR": (10.6, 4.6),
    # OZ Main Floor 3
    "F3_MPDC": (6.8, 4.6),
    "F3_MSLAB": (6.8, 4.6),
    "F3_IE_FACRM": (6.8, 4.6),
    "F3_OZ_AVR": (24.3, 4.6),
    "F3_O302": (7.9, 5.6),
    "F3_CHE_FACRM": (7.7, 5.6),
    "F3_STAIR_MAIN": (2.6, 2.3),
    "F3_PYHLL_306": (9.6, 4.4),
    "F3_PYHLL_307": (9.6, 6.6),
    "F3_PYHLL_308": (9.6, 5.5),
    "F3_PYHLL_309": (9.6, 5.9),
    "F3_PYDRK": (9.6, 3.4),
    "F3_STAIR_NORTH": (5.4, 1.3),     # lower half: flight going down
    "F3_STAIR_NORTH_UP": (5.4, 1.3),  # upper half: flight going up
    "F3_PYDPT": (10.6, 5.1),
    "F3_PYFRM": (10.6, 5.1),
    "F3_CPAID_PYLAB": (10.6, 5.1),
    "F3_PCLAB": (10.6, 5.1),
    "F3_PYDPR": (10.6, 5.1),
    "F3_MLSWL": (10.6, 5.1),
    "F3_PYMSM": (10.6, 5.1),
    "F3_ERLAB": (10.6, 5.1),
    # Floor 4 (traced from the 4th Floor placard, IMG_5169)
    "F4_FCLTY": (6.6, 4.6),
    "F4_SOUTH_HALL": (35.3, 4.6),
    "F4_CHDSPR": (9.6, 7.4),
    "F4_STCKRA": (9.6, 4.2),
    "F4_STCKRC": (9.6, 2.0),
    "F4_BLNCRM": (9.6, 3.2),
    "F4_LCTRRM": (9.6, 4.3),
    "F4_INTRTR": (9.6, 2.6),
    "F4_STAIR_NORTH": (5.4, 1.3),     # lower half: flight going down
    "F4_READING_EAST": (10.6, 4.7),
    "F4_STACK_NORTH": (10.6, 5.2),
    # OZ Laboratories (Annex) Floors 1 & 2 (triangle north-west of the south wing)
    "ANNEX_CPLAB": (6.4, 3.3),
    "ANNEX_CLAB": (8.0, 3.8),
    "ANNEX_STAIR_F1": (3.0, 2.0),
    "ANNEX_EXIT_SW": (3.6, 1.6),
    "ANNEX_EXIT_SE": (3.6, 1.6),
    "ANNEX_F2_ECE_W": (19.6, 4.0),
    "ANNEX_F2_ECE_E": (6.9, 4.5),
    "ANNEX_STAIR_F2": (3.0, 2.0),
    # ST Building 3rd Floor (traced from the 3rd Floor placard, IMG_5166)
    "ST_CLAB11": (5.3, 3.8),
    "ST_CLAB10": (5.3, 4.4),
    "ST_CS_CONSULT": (4.2, 8.0),
    "ST_PSYCH_LAB": (4.1, 3.8),
    "ST_EXIT_NW": (2.8, 2.6),
    "ST_EXIT_W_MID": (3.2, 2.4),
    "ST_EXIT_NE": (2.2, 1.2),
    "ST_310": (5.15, 2.8),
    "ST_309": (6.4, 4.1),
    "ST_311": (4.4, 2.8),
    "ST_JANITOR": (4.8, 1.6),
    "ST_FEMALE_CR": (3.1, 2.4),
    "ST_EXIT_E_TOP": (1.6, 1.9),
    "ST_312": (4.4, 4.4),
    "ST_313A": (4.5, 4.4),
    "ST_313B": (4.6, 4.4),
    "ST_314": (4.0, 4.4),
    "ST_CS_GUIDANCE": (4.4, 4.4),
    "ST_EXIT_E_MID": (1.9, 1.9),
    "ST_MALE_CR": (2.4, 1.9),
    "ST_316": (3.8, 4.4),
    "ST_317": (4.1, 4.4),
    "ST_318": (3.2, 4.4),
    "ST_REGIS_CLET": (4.6, 5.5),
    "ST_GUIDANCE_LA": (4.6, 5.7),
    "ST_GUIDANCE_EP": (4.6, 4.4),
    "ST_EXIT_S_LAB": (2.0, 2.2),
    # ST Building Ground Floor (evacuation placard layout)
    "STG_CLINIC": (12.5, 8.1),
    "STG_106": (4.95, 4.7),
    "STG_105": (6.75, 4.7),
    "STG_CLAB5": (9.2, 4.95),
    "STG_CLAB6": (10.7, 4.95),
    "STG_TESTING": (5.2, 4.7),
    "STG_104": (5.2, 4.95),
    "STG_103": (5.2, 3.65),
    "STG_102": (5.45, 4.15),
    "STG_101": (5.45, 4.2),
    "STG_CANTEEN": (25.3, 6.0),
    "STG_ITC_OFFICE": (2.6, 5.5),
    "STG_ITC_DIRECTOR": (2.6, 5.5),
    "STG_CLAB3": (7.55, 8.1),
    "STG_CLAB2": (5.45, 8.1),
    "STG_CLAB1": (6.0, 8.1),
    "STG_ELEC": (3.6, 2.35),
    "STG_GUIDANCE_TI": (4.4, 5.45),
    "STG_SECURITY": (4.4, 2.85),
    "STG_INFORMATION": (3.1, 2.1),
    "STG_POSTAL": (4.4, 2.85),
    "STG_PLACEMENT": (4.4, 2.85),
    "STG_FESLA": (4.4, 2.6),
    "STG_EXIT_NW": (1.8, 2.0),
    "STG_EXIT_N": (2.2, 1.6),
    "STG_EXIT_NE": (2.4, 4.7),
    "STG_EXIT_E": (1.8, 2.0),
    "STG_EXIT_SW": (1.8, 2.0),
}

# Multi-line blueprint labels matching the ST Building 3rd Floor wall placard.
ST_PLACARD_LABELS: Dict[str, str] = {
    # OZ Ground Floor placard labels
    "O101": "OZ - 101-B",
    "O101B": "OZ - 101-A",
    "OFFME": "ME DEPT.",
    "SQLME": "SOIL MECHANICS &\nMATERIALS TESTING LAB",
    "MDR": "MINING,\nGEOL. &\nCERAMICS",
    "ECE_DEPT": "ECE DEPT.\n& FAC. RM",
    "ME_DEPT": "MICRO-\nSCOPY\nLAB.",
    "MECLAB": "OZ - 106\nME LAB. 1",
    "OZ107": "OZ - 107",
    "OZ108": "OZ - 108",
    "WSPLAB": "OZ - 109",
    "MACSHP": "MACHINE SHOP\nLABORATORY",
    "HYLAB": "CE FACULTY LAB.\nCOORD. OFFICE\nHYDRAULICS LAB.\nOZ - 105",
    "CHERM": "LAB. 2",
    "O110": "LAB. 1 / INSTRUM.\n& PROCESS CONTROL",
    "LABOF": "ENG'G LAB.\nOFFICE",
    "MELAB": "ME. ENG'G\nLABORATORY",
    "LABOP": "BOILER ROOM",
    "CHE_UOLAB": "CHEM. ENG'G DEPT.\nUNIT OP. LAB",
    "STAIR_NORTH_F1": "STAIR",
    # Empty label: drawn as stair treads (see main.py _draw_node)
    "F2_STAIR_NORTH": "STAIR ↓",  # north stair, down flight
    "F3_STAIR_NORTH": "STAIR ↓",
    "F4_STAIR_NORTH": "STAIR ↓",
    "F2_STAIR_NORTH_UP": "",  # north stair, up flight (treads)
    "F3_STAIR_NORTH_UP": "",
    "F2_STAIR_WEST": "STAIR\n↓",  # left bay: down flight
    "F3_STAIR_WEST": "STAIR\n↓",
    "F4_STAIR_WEST": "STAIR\n↓",
    "F2_STAIR_MAIN": "",  # right bay: up flight, drawn as treads
    "F3_STAIR_MAIN": "",
    # OZ upper-floor labels that need line breaks to fit their rooms
    "F2_SDLAB": "SDLAB\nO-201",
    "F3_MSLAB": "MSLAB\nO-301",
    "F2_CALAB": "PERIGRINE\nHALL",
    "F2_COE_CLNRM": "CIVIL ENG'G\nFACULTY RM",
    "F2_CL14": "CL 14",
    "F2_OZ_CONF": "OZ CONFERENCE\nROOM",
    "F2_CELRM": "CELRM\nO-202",
    "F2_BDLAB": "BDLAB\nO-203",
    "F2_DEAN_OFFICE": "ENGR DEAN'S\nOFFICE",
    "F4_FCLTY": "FACULTY\nROOM",
    "F4_SOUTH_HALL": "CHEMISTRY LAB STATIONS",
    "F4_INTRTR": "INSTRUM. ROOM",
    "F4_STCKRA": "STOCK RM A & B",
    "F4_CHDSPR": "COORDINATOR /\nDISPENSING RM",
    "F4_STACK_NORTH": "FACULTY & STUDENT\nRESEARCH ROOMS",
    "F4_READING_EAST": "CHROMATOGRAPHY\n& AAS ROOMS",
    "ANNEX_CPLAB": "CHEM.\nPROCESS\nIND. LAB",
    "ANNEX_CLAB": "CHEM. ENG'G\nLECTURE ROOM",
    "EXIT_1_SOUTH": "EXIT",
    "EXIT_2_SOUTH": "EXIT",
    "EXIT_4_NORTH": "EXIT",
    "EXIT_3_LOBBY": "EXIT",
    "ANNEX_EXIT_SW": "EXIT",
    "ANNEX_EXIT_SE": "EXIT",
    # ST Building 3rd Floor placard labels
    "ST_CLAB11": "COMPUTER\nLAB. 11",
    "ST_CLAB10": "COMPUTER\nLAB. 10",
    "ST_CS_CONSULT": "CS\nCONSULT.\nROOM",
    "ST_PSYCH_LAB": "CS PSYCH.\nLAB.",
    "ST_310": "ST - 310",
    "ST_309": "ST - 309",
    "ST_311": "ST - 311",
    "ST_JANITOR": "JANITORIAL\nOFFICE",
    "ST_FEMALE_CR": "FEMALE\nCR",
    "ST_312": "ST - 312",
    "ST_313A": "ST-313A",
    "ST_313B": "ST-313B",
    "ST_314": "ST - 314",
    "ST_CS_GUIDANCE": "CS\nGUIDANCE",
    "ST_MALE_CR": "MALE\nCR",
    "ST_316": "ST - 316",
    "ST_317": "ST - 317",
    "ST_318": "ST - 318",
    "ST_REGIS_CLET": "REGIS\nCLET",
    "ST_GUIDANCE_LA": "GUIDANCE\nLIB. ARTS",
    "ST_GUIDANCE_EP": "GUIDANCE\nEDUC. &\nPSYCH.",
    # 3F stairwells down to the ground floor; "" = drawn as treads (too narrow for text)
    "ST_EXIT_NW": "STAIR",
    "ST_EXIT_W_MID": "STAIR",
    "ST_EXIT_NE": "",
    "ST_EXIT_E_TOP": "",
    "ST_EXIT_E_MID": "",
    "ST_EXIT_S_LAB": "",
    # ST Building Ground Floor placard labels
    "STG_CLINIC": "ST CLINIC",
    "STG_106": "ST - 106",
    "STG_105": "ST - 105",
    "STG_CLAB5": "COMPUTER\nLAB. 5",
    "STG_CLAB6": "COMPUTER\nLAB. 6",
    "STG_TESTING": "TESTING\nCENTER",
    "STG_104": "ST - 104",
    "STG_103": "ST - 103",
    "STG_102": "ST - 102",
    "STG_101": "ST - 101",
    "STG_CANTEEN": "ST CANTEEN",
    "STG_ITC_OFFICE": "ITC\nOFF.",
    "STG_ITC_DIRECTOR": "ITC\nDIR.",
    "STG_CLAB3": "COMPUTER\nLAB. 3",
    "STG_CLAB2": "COMPUTER\nLAB. 2",
    "STG_CLAB1": "COMPUTER\nLAB. 1",
    "STG_ELEC": "ELECTRICAL\nROOM",
    "STG_GUIDANCE_TI": "GUIDANCE\nTESTING &\nINVENTORY",
    "STG_SECURITY": "SECURITY\nOFFICE",
    "STG_INFORMATION": "INFO",
    "STG_POSTAL": "POSTAL\nOFFICE",
    "STG_PLACEMENT": "PLACEMENT\nOFFICE",
    "STG_FESLA": "FESLA\nOFFICE",
    "STG_EXIT_NW": "EXIT",
    "STG_EXIT_N": "EXIT",
    "STG_EXIT_NE": "STAIR\nEXIT",
    "STG_EXIT_E": "EXIT",
    "STG_EXIT_SW": "EXIT",
}


def _corridor_distance(a: Node, b: Node) -> float:
    """Round up Euclidean meter distance to 0.1m so heuristic h <= edge weight holds strictly."""
    raw = math.hypot(a.x - b.x, a.y - b.y)
    return math.ceil(raw * 10.0) / 10.0


def _connect(
    graph: CampusGraph,
    pairs: List[Tuple[str, str, bool]],
    stair_weight: float = 8.5,
) -> None:
    for u, v, is_stairs in pairs:
        node_u = graph.nodes[u]
        node_v = graph.nodes[v]
        dist = _corridor_distance(node_u, node_v)
        if is_stairs and node_u.floor != node_v.floor:
            dist = max(stair_weight, dist)
        graph.add_edge(u, v, distance=dist, is_stairs=is_stairs, bidirectional=True)


def build_oz_floor1_graph() -> CampusGraph:
    """Construct the standalone OZ Main Floor 1 graph (preserves original 28-node contract)."""
    graph = CampusGraph()
    nodes = [
        # South Wing, south side of the corridor (placard bottom row)
        Node("O101", "OZ-101-B (Lecture Room)", 6.9, 46.0, 1, "room", False),
        Node("O101B", "OZ-101-A (Lecture Room)", 15.1, 46.0, 1, "room", False),
        Node("OFFME", "ME DEPT. (ME Dept Office)", 23.1, 46.0, 1, "office", False),
        Node("SQLME", "Soil Mechanics & Materials Testing Lab", 39.7, 46.0, 1, "lab", False),
        # South Wing, north side of the corridor (Faculty/CR block is non-routing)
        Node("ECE_DEPT", "ECE DEPT. / ECE Faculty Room", 13.75, 38.6, 1, "office", False),
        Node("ME_DEPT", "Microscopy Laboratory", 19.15, 38.6, 1, "lab", False),
        Node("MDR", "Mining, Geology & Ceramics Eng'g Dept.", 24.3, 38.6, 1, "office", False),
        # East Wing, west column (north -> south)
        Node("MACSHP", "Machine Shop Laboratory", 39.3, 19.1, 1, "lab", False),
        Node("WSPLAB", "OZ-109 (Lecture Room)", 39.3, 25.1, 1, "room", False),
        Node("OZ108", "OZ-108 (Lecture Room)", 39.3, 28.55, 1, "room", False),
        Node("OZ107", "OZ-107 (Lecture Room)", 39.3, 31.65, 1, "room", False),
        # East Wing, east column (north -> south)
        Node("LABOP", "Boiler Room", 53.5, 8.25, 1, "lab", False),
        Node("MELAB", "ME Eng'g Laboratory", 53.5, 21.1, 1, "lab", False),
        Node("LABOF", "Eng'g Lab Office", 53.5, 25.4, 1, "office", False),
        Node("O110", "Lab 1 / Instrumentation & Process Control", 53.5, 29.45, 1, "lab", False),
        Node("CHERM", "Lab 2", 53.5, 33.1, 1, "lab", False),
        Node("HYLAB", "CE Faculty Lab / Hydraulics Lab (OZ-105)", 53.5, 41.55, 1, "lab", False),
        # Hallway Waypoints (corridor centrelines)
        Node("HW_SOUTH_WEST", "South-West Hallway", 13.0, 42.6, 1, "hallway", False),
        Node("HW_SOUTH_MID", "Main Lobby", 27.5, 42.6, 1, "hallway", False),
        Node("HW_SOUTH_EAST", "South-East Hallway", 38.0, 42.6, 1, "hallway", False),
        Node("HW_SPINE_LOWER", "Lower Spine Junction", 46.1, 37.3, 1, "hallway", False),
        Node("HW_SPINE_MID", "Mid Spine Junction", 46.1, 25.4, 1, "hallway", False),
        Node("HW_SPINE_UPPER", "Upper Spine Junction", 46.1, 13.8, 1, "hallway", False),
        # Exits & Central Stairwell
        Node("EXIT_1_SOUTH", "EXIT 1: South-West", 3.4, 42.6, 1, "exit", True),
        Node("EXIT_2_SOUTH", "EXIT 2: Main Lobby", 31.0, 47.4, 1, "exit", True),
        Node("EXIT_4_NORTH", "EXIT 4: North Passage", 35.4, 13.95, 1, "exit", True),
        Node("STAIR_MAIN_UP", "STAIR: Central to Floor 2", 32.7, 37.45, 1, "stairs", False),
    ]
    for node in nodes:
        graph.add_node(node)

    _connect(
        graph,
        [
            ("HW_SOUTH_WEST", "HW_SOUTH_MID", False),
            ("HW_SOUTH_MID", "HW_SOUTH_EAST", False),
            ("HW_SOUTH_EAST", "HW_SPINE_LOWER", False),
            ("HW_SPINE_LOWER", "HW_SPINE_MID", False),
            ("HW_SPINE_MID", "HW_SPINE_UPPER", False),
            ("HW_SOUTH_WEST", "EXIT_1_SOUTH", False),
            ("HW_SOUTH_MID", "EXIT_2_SOUTH", False),
            ("HW_SPINE_UPPER", "EXIT_4_NORTH", False),
            ("HW_SOUTH_MID", "STAIR_MAIN_UP", True),
            ("HW_SOUTH_EAST", "STAIR_MAIN_UP", True),
            ("O101", "HW_SOUTH_WEST", False),
            ("O101B", "HW_SOUTH_WEST", False),
            ("ECE_DEPT", "HW_SOUTH_WEST", False),
            ("OFFME", "HW_SOUTH_MID", False),
            ("ME_DEPT", "HW_SOUTH_MID", False),
            ("SQLME", "HW_SOUTH_EAST", False),
            ("MDR", "HW_SOUTH_EAST", False),
            ("OZ107", "HW_SPINE_LOWER", False),
            ("HYLAB", "HW_SPINE_LOWER", False),
            ("CHERM", "HW_SPINE_LOWER", False),
            ("WSPLAB", "HW_SPINE_MID", False),
            ("OZ108", "HW_SPINE_MID", False),
            ("LABOF", "HW_SPINE_MID", False),
            ("O110", "HW_SPINE_MID", False),
            ("MACSHP", "HW_SPINE_UPPER", False),
            ("MELAB", "HW_SPINE_UPPER", False),
            ("LABOP", "HW_SPINE_UPPER", False),
        ],
    )
    return graph


def build_oz_main_multifloor_graph() -> CampusGraph:
    """Construct the full 4-floor OZ Main Building graph connected by stairwells."""
    graph = build_oz_floor1_graph()

    # Add MECLAB (OZ-106 / ME Lab 1), Unit Operation Lab and North Stairwell on Floor 1
    f1_extra = [
        Node("MECLAB", "OZ-106 / ME Lab 1", 39.3, 37.3, 1, "lab", False),
        Node("CHE_UOLAB", "Chemical Eng'g Dept. Unit Operation Lab", 53.5, 14.6, 1, "lab", False),
        # North stair foot: the flight from 2F lands here and turns west, down to EXIT 4
        Node("STAIR_NORTH_F1", "STAIR: North (to 2F)", 37.2, 12.65, 1, "stairs", False),
        # On 1F the bay west of the elevator leads to a door in its north wall (out to the walkway)
        Node("EXIT_3_LOBBY", "EXIT 3: North door (west of elevator)", 27.6, 36.4, 1, "exit", True),
    ]
    for node in f1_extra:
        graph.add_node(node)
    _connect(
        graph,
        [
            ("MECLAB", "HW_SOUTH_EAST", False),
            ("MECLAB", "HW_SPINE_LOWER", False),
            ("CHE_UOLAB", "HW_SPINE_UPPER", False),
            ("STAIR_NORTH_F1", "HW_SPINE_UPPER", True),
            ("STAIR_NORTH_F1", "EXIT_4_NORTH", False),
            ("EXIT_3_LOBBY", "HW_SOUTH_MID", False),
        ],
    )

    # --- Floor 2 (OZMain2) --- same footprint/grid as 1F
    f2_nodes = [
        # South row (west -> east)
        Node("F2_GARC", "GARC (2F South-West)", 5.1, 46.0, 2, "room", False),
        Node("F2_SDLAB", "SDLAB O-201 (2F Lab)", 11.0, 46.0, 2, "lab", False),
        Node("F2_CE_FACRM", "CE FACRM (2F Faculty)", 18.0, 46.0, 2, "office", False),
        Node("F2_COE_CLNRM", "Civil Engineering Faculty Room (2F)", 25.0, 46.0, 2, "office", False),
        Node("F2_CALAB", "Perigrine Hall (2F)", 32.0, 46.0, 2, "room", False),
        # CL 14 runs east under the end of the spine corridor
        Node("F2_CL14", "CL 14 (2F Computer Lab)", 41.85, 46.0, 2, "lab", False),
        # North row (CR block at the west end, central stair at the east end)
        Node("F2_CELRM", "CELRM O-202 (2F Room)", 15.5, 38.6, 2, "room", False),
        Node("F2_BDLAB", "BDLAB O-203 (2F Lab)", 23.45, 38.6, 2, "lab", False),
        Node("F2_STAIR_MAIN", "STAIR: Central Core up flight (2F)", 32.7, 37.45, 2, "stairs", False),
        # East wing, west column (north -> south)
        Node("F2_CPEFRM", "CPEFRM (2F Faculty)", 39.3, 16.7, 2, "office", False),
        Node("F2_CPEDPT", "CPEDPT (2F CpE Dept)", 39.3, 20.4, 2, "office", False),
        Node("F2_EE_FRM", "EE FRM (2F Faculty)", 39.3, 24.1, 2, "office", False),
        Node("F2_EE_DPT", "EE DPT (2F EE Dept)", 39.3, 27.8, 2, "office", False),
        Node("F2_OZ_CONF", "OZ Conference Room (2F)", 39.3, 31.8, 2, "room", False),
        Node("F2_DEAN_OFFICE", "Engr Dean's Office (2F)", 39.3, 37.8, 2, "office", False),
        Node("F2_STAIR_NORTH", "STAIR: North down flight (2F)", 37.2, 13.95, 2, "stairs", False),
        # East wing, east column (north -> south)
        Node("F2_COEAR", "COEAR (2F Archive)", 53.5, 8.7, 2, "room", False),
        Node("F2_CDLAB", "CDLAB (2F Lab)", 53.5, 13.1, 2, "lab", False),
        Node("F2_COE_CNLAB", "COE CNLAB (2F Lab)", 53.5, 18.0, 2, "lab", False),
        Node("F2_PRDEA", "PRDEA (2F Room)", 53.5, 22.2, 2, "room", False),
        Node("F2_ACDC_MCLAB", "AC/DC MCLAB (2F Lab)", 53.5, 26.75, 2, "lab", False),
        Node("F2_EEDPR", "EEDPR (2F EE Lab)", 53.5, 32.8, 2, "lab", False),
        Node("F2_ELECL", "ELECL (2F Electrical Lab)", 53.5, 38.45, 2, "lab", False),
        Node("F2_CL15", "CL 15 (2F Computer Lab)", 53.5, 44.75, 2, "lab", False),
        # 2F Hallways
        Node("F2_HW_SW", "2F South-West Hallway", 13.2, 42.6, 2, "hallway", False),
        Node("F2_HW_SM", "2F South-Mid Hallway", 27.2, 42.6, 2, "hallway", False),
        Node("F2_HW_SE", "2F South-East Hallway", 38.0, 42.6, 2, "hallway", False),
        Node("F2_HW_SP_LOW", "2F Lower Spine", 46.1, 38.0, 2, "hallway", False),
        Node("F2_HW_SP_MID", "2F Mid Spine", 46.1, 26.0, 2, "hallway", False),
        Node("F2_HW_SP_TOP", "2F Upper Spine", 46.1, 13.8, 2, "hallway", False),
        # CL 15 entrance at the south end of the spine
        Node("F2_HW_EAST_END", "2F Spine End (CL 15 Entrance)", 47.0, 43.7, 2, "hallway", False),
    ]
    for node in f2_nodes:
        graph.add_node(node)
    _connect(
        graph,
        [
            ("F2_HW_SW", "F2_HW_SM", False),
            ("F2_HW_SM", "F2_HW_SE", False),
            ("F2_HW_SE", "F2_HW_SP_LOW", False),
            ("F2_HW_SP_LOW", "F2_HW_SP_MID", False),
            ("F2_HW_SP_MID", "F2_HW_SP_TOP", False),
            ("F2_HW_SP_TOP", "F2_STAIR_NORTH", True),
            ("F2_GARC", "F2_HW_SW", False),
            ("F2_SDLAB", "F2_HW_SW", False),
            ("F2_CELRM", "F2_HW_SW", False),
            ("F2_CE_FACRM", "F2_HW_SM", False),
            ("F2_BDLAB", "F2_HW_SM", False),
            ("F2_COE_CLNRM", "F2_HW_SE", False),
            ("F2_CALAB", "F2_HW_SE", False),
            ("F2_CL14", "F2_HW_SE", False),
            ("F2_HW_SP_LOW", "F2_HW_EAST_END", False),
            ("F2_CL15", "F2_HW_EAST_END", False),
            ("F2_ELECL", "F2_HW_SP_LOW", False),
            ("F2_EEDPR", "F2_HW_SP_LOW", False),
            ("F2_DEAN_OFFICE", "F2_HW_SE", False),  # door on the south side, onto the corridor
            ("F2_EE_DPT", "F2_HW_SP_MID", False),
            ("F2_OZ_CONF", "F2_HW_SP_MID", False),
            ("F2_EE_FRM", "F2_HW_SP_MID", False),
            ("F2_ACDC_MCLAB", "F2_HW_SP_MID", False),
            ("F2_PRDEA", "F2_HW_SP_MID", False),
            ("F2_COE_CNLAB", "F2_HW_SP_MID", False),
            ("F2_CPEDPT", "F2_HW_SP_TOP", False),
            ("F2_CPEFRM", "F2_HW_SP_TOP", False),
            ("F2_CDLAB", "F2_HW_SP_TOP", False),
            ("F2_COEAR", "F2_HW_SP_TOP", False),
        ],
    )

    # --- Floor 3 (OZMain3) ---
    f3_nodes = [
        # South row (west -> east); the AVR is the large hall at the east end
        Node("F3_MPDC", "MPDC (3F Room)", 6.2, 46.0, 3, "room", False),
        Node("F3_MSLAB", "MSLAB O-301 (3F Lab)", 13.2, 46.0, 3, "lab", False),
        Node("F3_IE_FACRM", "IE FACRM (3F Faculty)", 20.2, 46.0, 3, "office", False),
        Node("F3_OZ_AVR", "OZ AVR (3F Audio-Visual Hall)", 35.95, 46.0, 3, "room", False),
        # North row
        Node("F3_O302", "O-302 (3F Lecture Room)", 14.95, 38.6, 3, "room", False),
        Node("F3_CHE_FACRM", "CHE FACRM (3F Faculty)", 22.95, 38.6, 3, "office", False),
        Node("F3_STAIR_MAIN", "STAIR: Central Core up flight (3F)", 32.7, 37.45, 3, "stairs", False),
        # East wing, west column (north -> south)
        Node("F3_PYDRK", "PYDRK (3F Darkroom)", 39.3, 16.5, 3, "lab", False),
        Node("F3_PYHLL_309", "PYHLL O-309 (3F Physics)", 39.3, 21.3, 3, "room", False),
        Node("F3_PYHLL_308", "PYHLL O-308 (3F Physics)", 39.3, 27.1, 3, "room", False),
        Node("F3_PYHLL_307", "PYHLL O-307 (3F Physics)", 39.3, 33.4, 3, "room", False),
        Node("F3_PYHLL_306", "PYHLL O-306 (3F Physics)", 39.3, 39.25, 3, "room", False),
        Node("F3_STAIR_NORTH", "STAIR: North down flight (3F)", 37.2, 13.95, 3, "stairs", False),
        # East wing, east column (north -> south)
        Node("F3_ERLAB", "ERLAB (3F Research Lab)", 53.5, 8.93, 3, "lab", False),
        Node("F3_PYMSM", "PYMSM (3F Physics Museum)", 53.5, 14.18, 3, "room", False),
        Node("F3_MLSWL", "MLSWL (3F Lab)", 53.5, 19.43, 3, "lab", False),
        Node("F3_PYDPR", "PYDPR (3F Prep Room)", 53.5, 24.68, 3, "lab", False),
        Node("F3_PCLAB", "PCLAB (3F PC Lab)", 53.5, 29.93, 3, "lab", False),
        Node("F3_CPAID_PYLAB", "CPAID / PYLAB (3F Lab)", 53.5, 35.18, 3, "lab", False),
        Node("F3_PYFRM", "PYFRM (3F Faculty)", 53.5, 40.43, 3, "office", False),
        Node("F3_PYDPT", "PYDPT (3F Physics Dept)", 53.5, 45.68, 3, "office", False),
        # 3F Hallways
        Node("F3_HW_SW", "3F South-West Hallway", 13.2, 42.6, 3, "hallway", False),
        Node("F3_HW_SM", "3F South-Mid Hallway", 27.2, 42.6, 3, "hallway", False),
        # OZ AVR's only entrance is at its west end, straight below the South-Mid Hallway
        Node("F3_HW_AVR_DOOR", "OZ AVR Entrance", 27.2, 44.4, 3, "hallway", False),
        Node("F3_HW_SE", "3F South-East Hallway", 38.0, 42.6, 3, "hallway", False),
        Node("F3_HW_SP_LOW", "3F Lower Spine", 46.1, 38.0, 3, "hallway", False),
        Node("F3_HW_SP_MID", "3F Mid Spine", 46.1, 26.0, 3, "hallway", False),
        Node("F3_HW_SP_TOP", "3F Upper Spine", 46.1, 13.8, 3, "hallway", False),
        # Physics Department entrance at the south end of the spine
        Node("F3_HW_EAST_END", "3F Spine End (Physics Dept. Entrance)", 47.0, 43.4, 3, "hallway", False),
    ]
    for node in f3_nodes:
        graph.add_node(node)
    _connect(
        graph,
        [
            ("F3_HW_SW", "F3_HW_SM", False),
            ("F3_HW_SM", "F3_HW_SE", False),
            ("F3_HW_SE", "F3_HW_SP_LOW", False),
            ("F3_HW_SP_LOW", "F3_HW_SP_MID", False),
            ("F3_HW_SP_MID", "F3_HW_SP_TOP", False),
            ("F3_HW_SP_TOP", "F3_STAIR_NORTH", True),
            ("F3_MPDC", "F3_HW_SW", False),
            ("F3_MSLAB", "F3_HW_SW", False),
            ("F3_O302", "F3_HW_SW", False),
            ("F3_IE_FACRM", "F3_HW_SM", False),
            ("F3_CHE_FACRM", "F3_HW_SM", False),
            ("F3_OZ_AVR", "F3_HW_AVR_DOOR", False),
            ("F3_HW_AVR_DOOR", "F3_HW_SM", False),
            ("F3_PYHLL_306", "F3_HW_SP_LOW", False),  # physics halls open east onto the spine
            ("F3_PYHLL_307", "F3_HW_SP_LOW", False),
            ("F3_HW_SP_LOW", "F3_HW_EAST_END", False),
            ("F3_PYDPT", "F3_HW_EAST_END", False),
            ("F3_PYFRM", "F3_HW_SP_LOW", False),
            ("F3_PYHLL_308", "F3_HW_SP_MID", False),
            ("F3_CPAID_PYLAB", "F3_HW_SP_MID", False),
            ("F3_PCLAB", "F3_HW_SP_MID", False),
            ("F3_PYHLL_309", "F3_HW_SP_TOP", False),
            ("F3_PYDRK", "F3_HW_SP_TOP", False),
            ("F3_PYDPR", "F3_HW_SP_TOP", False),
            ("F3_MLSWL", "F3_HW_SP_TOP", False),
            ("F3_PYMSM", "F3_HW_SP_TOP", False),
            ("F3_ERLAB", "F3_HW_SP_TOP", False),
        ],
    )

    # --- Floor 4 (OZMain4) ---
    f4_nodes = [
        # South wing (faculty room at the west end, library stacks elsewhere)
        Node("F4_FCLTY", "FACULTY ROOM (4F Chem Dept)", 6.0, 46.0, 4, "office", False),
        Node("F4_SOUTH_HALL", "CHEMISTRY LAB STATIONS (4F South)", 27.05, 46.0, 4, "room", False),
        # East wing, west column (north -> south)
        Node("F4_INTRTR", "INSTRUMENTATION ROOM (4F)", 39.3, 16.1, 4, "room", False),
        Node("F4_LCTRRM", "LECTURE ROOM (4F)", 39.3, 19.65, 4, "room", False),
        Node("F4_BLNCRM", "BALANCE ROOM (4F)", 39.3, 23.55, 4, "room", False),
        Node("F4_STCKRC", "STOCK ROOM C (4F)", 39.3, 26.25, 4, "room", False),
        Node("F4_STCKRA", "STOCK ROOM A & B (4F)", 39.3, 29.45, 4, "room", False),
        Node("F4_CHDSPR", "COORDINATOR / DISPENSING (4F)", 39.3, 37.8, 4, "room", False),
        Node("F4_STAIR_NORTH", "STAIR: North down flight (4F)", 37.2, 13.95, 4, "stairs", False),
        # East wing, east column (research rooms at the north end, stacks below)
        Node("F4_STACK_NORTH", "FACULTY & STUDENT RESEARCH (4F)", 53.5, 9.0, 4, "room", False),
        Node("F4_READING_EAST", "CHROMATOGRAPHY & AAS (4F)", 53.5, 14.25, 4, "room", False),
        # 4F Hallways
        Node("F4_HW_SW", "4F South-West Hallway", 13.2, 42.6, 4, "hallway", False),
        Node("F4_HW_SM", "4F South-Mid Hallway", 27.2, 42.6, 4, "hallway", False),
        Node("F4_HW_SE", "4F South-East Hallway", 38.0, 42.6, 4, "hallway", False),
        Node("F4_HW_SP_LOW", "4F Lower Spine", 46.1, 38.0, 4, "hallway", False),
        Node("F4_HW_SP_MID", "4F Mid Spine", 46.1, 26.0, 4, "hallway", False),
        Node("F4_HW_SP_TOP", "4F Upper Spine", 46.1, 13.8, 4, "hallway", False),
    ]
    for node in f4_nodes:
        graph.add_node(node)
    _connect(
        graph,
        [
            ("F4_HW_SW", "F4_HW_SM", False),
            ("F4_HW_SM", "F4_HW_SE", False),
            ("F4_HW_SE", "F4_HW_SP_LOW", False),
            ("F4_HW_SP_LOW", "F4_HW_SP_MID", False),
            ("F4_HW_SP_MID", "F4_HW_SP_TOP", False),
            ("F4_HW_SP_TOP", "F4_STAIR_NORTH", True),
            ("F4_FCLTY", "F4_HW_SW", False),
            ("F4_SOUTH_HALL", "F4_HW_SW", False),
            ("F4_SOUTH_HALL", "F4_HW_SM", False),
            ("F4_CHDSPR", "F4_HW_SE", False),
            ("F4_STCKRA", "F4_HW_SP_LOW", False),
            ("F4_READING_EAST", "F4_HW_SP_TOP", False),
            ("F4_STCKRC", "F4_HW_SP_MID", False),
            ("F4_BLNCRM", "F4_HW_SP_MID", False),
            ("F4_LCTRRM", "F4_HW_SP_TOP", False),
            ("F4_INTRTR", "F4_HW_SP_TOP", False),
            ("F4_STACK_NORTH", "F4_HW_SP_TOP", False),
        ],
    )

    # North stairwell (2F-4F): upper half = flight going up, lower half = flight going
    # down (entered from the corridor). The up flight has no corridor door, and there is
    # none on 4F, the top floor.
    for fl in (2, 3):
        graph.add_node(
            Node(f"F{fl}_STAIR_NORTH_UP", f"STAIR: North up flight ({fl}F)", 37.2, 12.65, fl, "stairs", False)
        )
    _connect(
        graph,
        [
            # Down flight of each floor lands on the up flight of the floor below;
            # from 2F it comes down to the 1F stair, which leads to EXIT 4.
            ("F2_STAIR_NORTH", "STAIR_NORTH_F1", True),
            ("F3_STAIR_NORTH", "F2_STAIR_NORTH_UP", True),
            ("F4_STAIR_NORTH", "F3_STAIR_NORTH_UP", True),
            # Across the landing from the up flight to the down flight
            ("F2_STAIR_NORTH_UP", "F2_STAIR_NORTH", True),
            ("F3_STAIR_NORTH_UP", "F3_STAIR_NORTH", True),
        ],
    )

    # Central core (2F-4F): left bay = stair going down, right bay = stair going up
    # (none on 4F, the top floor); elevator at the top of the middle column, with a
    # passage below all three. From the corridor you take the left stair down; it
    # lands at the right stair of the floor below, you cross under the elevator and
    # take the left stair down again. From 2F it comes down to the 1F stair, which
    # leads under the elevator to the EXIT 3 door. On 2F/3F the right (up) stair has no
    # door onto the corridor, so a route can't cut through it to reach the left stair.
    for fl in (2, 3, 4):
        graph.add_node(
            Node(f"F{fl}_STAIR_WEST", f"STAIR: Central Core down flight ({fl}F)", 28.0, 37.45, fl, "stairs", False)
        )
        graph.add_node(
            Node(f"F{fl}_HW_CORE_TOP", f"{fl}F Passage below Elevator", 30.3, 39.8, fl, "hallway", False)
        )
    graph.add_node(Node("HW_CORE_F1", "1F Passage below Elevator", 30.3, 39.8, 1, "hallway", False))
    _connect(
        graph,
        [
            ("F2_HW_SM", "F2_STAIR_WEST", True),
            ("F3_HW_SM", "F3_STAIR_WEST", True),
            ("F4_HW_SM", "F4_STAIR_WEST", True),
            ("F2_STAIR_WEST", "F2_HW_CORE_TOP", True),
            ("F3_STAIR_WEST", "F3_HW_CORE_TOP", True),
            ("F4_STAIR_WEST", "F4_HW_CORE_TOP", True),
            ("F2_HW_CORE_TOP", "F2_STAIR_MAIN", True),
            ("F3_HW_CORE_TOP", "F3_STAIR_MAIN", True),
            # Down flights: the left stair lands at the right stair of the floor below
            ("F4_STAIR_WEST", "F3_STAIR_MAIN", True),
            ("F3_STAIR_WEST", "F2_STAIR_MAIN", True),
            ("F2_STAIR_WEST", "STAIR_MAIN_UP", True),
            # 1F: from the foot of the stair, under the elevator to the EXIT 3 door
            ("STAIR_MAIN_UP", "HW_CORE_F1", True),
            ("HW_CORE_F1", "EXIT_3_LOBBY", False),
        ],
    )

    # Merge OZ Laboratories (Annex) into upper-left quadrant of 1F and 2F
    annex_graph = build_oz_labs_annex_graph()
    for node in annex_graph.nodes.values():
        graph.add_node(node)
    for u, v, edge in annex_graph.get_undirected_edges():
        graph.add_edge(u, v, distance=edge.distance, is_stairs=edge.is_stairs, bidirectional=True)

    return graph


def build_oz_labs_annex_graph() -> CampusGraph:
    """Construct the 2-floor OZ Laboratories (Annex) graph positioned upper-left of OZ Main."""
    graph = CampusGraph()
    nodes = [
        # Floor 1 (OZLabs1)
        Node("ANNEX_CPLAB", "Chemical Process Industry Lab (1F Annex)", 11.6, 29.95, 1, "lab", False),
        Node("ANNEX_CLAB", "Chem. Eng'g Lecture Room (1F Annex)", 24.1, 29.6, 1, "lab", False),
        Node("ANNEX_HW_1", "1F Annex Corridor", 26.9, 26.6, 1, "hallway", False),
        Node("ANNEX_STAIR_F1", "STAIR: Annex (1F to 2F)", 26.9, 19.4, 1, "stairs", False),
        Node("ANNEX_EXIT_SW", "EXIT: Annex SW", 11.6, 32.5, 1, "exit", True),
        Node("ANNEX_EXIT_SE", "EXIT: Annex SE", 24.1, 32.5, 1, "exit", True),
        # Floor 2 (OZLabs2)
        Node("ANNEX_F2_ECE_W", "ECE-L West (2F Annex)", 18.6, 29.6, 2, "lab", False),
        Node("ANNEX_F2_ECE_E", "ECE-L East (2F Annex)", 21.95, 23.65, 2, "lab", False),
        Node("ANNEX_HW_2", "2F Annex Corridor", 26.9, 26.6, 2, "hallway", False),
        Node("ANNEX_STAIR_F2", "STAIR: Annex (2F to 1F)", 26.9, 19.4, 2, "stairs", False),
    ]
    for node in nodes:
        graph.add_node(node)

    _connect(
        graph,
        [
            # 1F connections
            ("ANNEX_CPLAB", "ANNEX_HW_1", False),
            ("ANNEX_CLAB", "ANNEX_HW_1", False),
            ("ANNEX_STAIR_F1", "ANNEX_HW_1", True),
            ("ANNEX_CPLAB", "ANNEX_EXIT_SW", False),
            ("ANNEX_CLAB", "ANNEX_EXIT_SE", False),
            # 2F connections
            ("ANNEX_F2_ECE_W", "ANNEX_HW_2", False),
            ("ANNEX_F2_ECE_E", "ANNEX_HW_2", False),
            ("ANNEX_STAIR_F2", "ANNEX_HW_2", True),
            # Stairwell between 1F and 2F
            ("ANNEX_STAIR_F1", "ANNEX_STAIR_F2", True),
        ],
    )
    return graph


def build_st_floor3_graph() -> CampusGraph:
    """Construct the ST Building 3rd Floor graph traced from its evacuation placard.

    Same orientation as the placard (north up): ST-309..311 block at the
    north-west, ST-312..318 along the north corridor, the guidance offices in
    the east column, and Computer Labs 10/11 at the south-west below the
    quadrangle.
    """
    graph = CampusGraph()
    nodes = [
        # North-West block
        Node("ST_309", "ST - 309", 15.16, 8.89, 3, "room", False),
        Node("ST_JANITOR", "Janitorial Office", 20.94, 7.66, 3, "office", False),
        Node("ST_FEMALE_CR", "Female CR", 21.76, 9.72, 3, "office", False),
        Node("ST_310", "ST - 310", 14.53, 12.38, 3, "room", False),
        Node("ST_311", "ST - 311", 19.31, 12.38, 3, "room", False),
        # North row (west -> east)
        Node("ST_312", "ST - 312", 27.73, 11.5, 3, "room", False),
        Node("ST_313A", "ST - 313A", 32.21, 11.5, 3, "room", False),
        Node("ST_313B", "ST - 313B", 36.8, 11.5, 3, "room", False),
        Node("ST_314", "ST - 314", 41.15, 11.5, 3, "room", False),
        Node("ST_CS_GUIDANCE", "College of Science Guidance Office", 45.38, 11.5, 3, "office", False),
        Node("ST_MALE_CR", "Male CR", 48.79, 10.54, 3, "office", False),
        Node("ST_316", "ST - 316", 54.13, 11.5, 3, "room", False),
        Node("ST_317", "ST - 317", 58.12, 11.5, 3, "room", False),
        Node("ST_318", "ST - 318", 61.79, 11.5, 3, "room", False),
        # East column (north -> south)
        Node("ST_GUIDANCE_EP", "Guidance (Education & Psychology)", 67.74, 18.65, 3, "office", False),
        Node("ST_GUIDANCE_LA", "Guidance (Liberal Arts)", 67.74, 23.74, 3, "office", False),
        Node("ST_REGIS_CLET", "Regis Clet", 67.74, 29.38, 3, "office", False),
        # South-West labs (below the quadrangle)
        Node("ST_CLAB10", "Computer Lab. 10", 13.9, 38.45, 3, "lab", False),
        Node("ST_CLAB11", "Computer Lab. 11", 13.9, 42.58, 3, "lab", False),
        Node("ST_CS_CONSULT", "College of Science Consultation Room", 18.85, 40.5, 3, "office", False),
        Node("ST_PSYCH_LAB", "College of Science Psychological Lab.", 25.12, 38.73, 3, "lab", False),
        # Exits (stairwells shown on the placard)
        Node("ST_EXIT_NW", "EXIT: NW Stairwell", 7.5, 15.0, 3, "exit", True),
        Node("ST_EXIT_E_TOP", "EXIT: Stairwell by ST-312", 24.43, 11.9, 3, "exit", True),
        Node("ST_EXIT_E_MID", "EXIT: Stairwell by Male CR", 50.97, 11.9, 3, "exit", True),
        Node("ST_EXIT_NE", "EXIT: NE Stairwell", 64.4, 6.5, 3, "exit", True),
        Node("ST_EXIT_S_LAB", "EXIT: Stairwell between CS Consultation & Psych Lab", 22.0, 38.7, 3, "exit", True),
        Node("ST_EXIT_W_MID", "EXIT: South-West Stairwell (Computer Labs)", 14.53, 33.9, 3, "exit", True),
        # Hallway waypoints on corridor centrelines
        Node("ST_HW_NW_TOP", "North-West Outer Corridor", 16.0, 5.8, 3, "hallway", False),
        Node("ST_HW_NW", "North-West Corridor", 10.35, 15.0, 3, "hallway", False),
        Node("ST_HW_NC", "North Corridor (West)", 24.4, 15.0, 3, "hallway", False),
        Node("ST_HW_N_MID", "North Corridor (Centre)", 36.8, 15.0, 3, "hallway", False),
        Node("ST_HW_NE", "North Corridor (East)", 50.97, 15.0, 3, "hallway", False),
        Node("ST_HW_E_TOP", "East Corridor (Upper)", 64.4, 15.0, 3, "hallway", False),
        Node("ST_HW_E_MID", "East Corridor (Mid)", 64.4, 23.74, 3, "hallway", False),
        Node("ST_HW_E_LOW", "East Corridor (Lower)", 64.4, 29.38, 3, "hallway", False),
        Node("ST_HW_W_LOW", "West Corridor (Labs)", 10.35, 38.5, 3, "hallway", False),
        Node("ST_HW_SW", "Computer Lab Corridor", 17.0, 35.5, 3, "hallway", False),
    ]
    for node in nodes:
        graph.add_node(node)

    _connect(
        graph,
        [
            # Corridor backbone
            ("ST_HW_NW_TOP", "ST_HW_NW", False),
            ("ST_HW_NW", "ST_HW_NC", False),
            ("ST_HW_NC", "ST_HW_N_MID", False),
            ("ST_HW_N_MID", "ST_HW_NE", False),
            ("ST_HW_NE", "ST_HW_E_TOP", False),
            ("ST_HW_E_TOP", "ST_HW_E_MID", False),
            ("ST_HW_E_MID", "ST_HW_E_LOW", False),
            ("ST_HW_NW", "ST_HW_W_LOW", False),
            ("ST_HW_SW", "ST_HW_W_LOW", False),
            # Exits
            ("ST_EXIT_NW", "ST_HW_NW", False),
            ("ST_EXIT_E_TOP", "ST_HW_NC", False),
            ("ST_EXIT_E_MID", "ST_HW_NE", False),
            ("ST_EXIT_NE", "ST_HW_E_TOP", False),
            ("ST_EXIT_S_LAB", "ST_HW_SW", False),
            ("ST_EXIT_W_MID", "ST_HW_SW", False),
            ("ST_EXIT_W_MID", "ST_HW_W_LOW", False),  # straight up the west corridor from the labs
            # Rooms -> adjacent corridor
            ("ST_309", "ST_HW_NW_TOP", False),
            ("ST_JANITOR", "ST_HW_NW_TOP", False),
            ("ST_FEMALE_CR", "ST_HW_NC", False),
            ("ST_310", "ST_HW_NW", False),
            ("ST_311", "ST_HW_NC", False),
            ("ST_312", "ST_HW_NC", False),
            ("ST_313A", "ST_HW_N_MID", False),
            ("ST_313B", "ST_HW_N_MID", False),
            ("ST_314", "ST_HW_N_MID", False),
            ("ST_CS_GUIDANCE", "ST_HW_NE", False),
            ("ST_MALE_CR", "ST_HW_NE", False),
            ("ST_316", "ST_HW_NE", False),
            ("ST_317", "ST_HW_NE", False),
            ("ST_318", "ST_HW_E_TOP", False),
            ("ST_GUIDANCE_EP", "ST_HW_E_TOP", False),
            ("ST_GUIDANCE_LA", "ST_HW_E_MID", False),
            ("ST_REGIS_CLET", "ST_HW_E_LOW", False),
            ("ST_CLAB10", "ST_HW_SW", False),
            ("ST_CLAB10", "ST_HW_W_LOW", False),
            ("ST_CLAB11", "ST_HW_W_LOW", False),
            ("ST_CS_CONSULT", "ST_HW_SW", False),
            ("ST_PSYCH_LAB", "ST_HW_SW", False),
        ],
    )
    return graph


def build_st_ground_graph() -> CampusGraph:
    """Construct the ST Building ground floor graph traced from its placard (IMG_5171).

    The quadrangle fills the west side up to the outer wall, so there is no west
    corridor: the north and south corridors are joined by the centre corridor
    (beside ST-101..104) and the east corridor (beside the lobby offices).
    """
    graph = CampusGraph()
    nodes = [
        # North row (west -> east)
        Node("STG_CLINIC", "ST Clinic", 10.79, 8.31, 1, "office", False),
        Node("STG_106", "ST - 106", 22.4, 8.96, 1, "room", False),
        Node("STG_105", "ST - 105", 28.28, 8.96, 1, "room", False),
        Node("STG_CLAB5", "Computer Lab. 5", 36.29, 9.09, 1, "lab", False),
        Node("STG_CLAB6", "Computer Lab. 6", 61.81, 9.87, 1, "lab", False),
        Node("STG_TESTING", "Testing Center", 69.77, 10.0, 1, "office", False),
        # Centre block between the quadrangle and the centre corridor
        Node("STG_104", "ST - 104", 50.72, 16.66, 1, "room", False),
        Node("STG_103", "ST - 103", 50.72, 20.97, 1, "room", False),
        Node("STG_102", "ST - 102", 50.59, 32.19, 1, "room", False),
        Node("STG_101", "ST - 101", 50.59, 36.4, 1, "room", False),
        Node("STG_CANTEEN", "ST Canteen", 60.25, 42.5, 1, "room", False),
        # South row (west -> east)
        Node("STG_ITC_OFFICE", "ITC Office", 17.84, 41.98, 1, "office", False),
        Node("STG_ITC_DIRECTOR", "ITC Director", 20.45, 41.98, 1, "office", False),
        Node("STG_CLAB3", "Computer Lab. 3", 25.54, 43.55, 1, "lab", False),
        Node("STG_CLAB2", "Computer Lab. 2", 34.41, 43.55, 1, "lab", False),
        Node("STG_CLAB1", "Computer Lab. 1", 40.15, 43.55, 1, "lab", False),
        # East column of offices (north -> south)
        Node("STG_ELEC", "Electrical Room", 71.87, 13.79, 1, "office", False),
        Node("STG_GUIDANCE_TI", "Guidance Office Testing & Inventory", 71.47, 17.7, 1, "office", False),
        Node("STG_SECURITY", "Security Office", 71.47, 22.14, 1, "office", False),
        Node("STG_INFORMATION", "Information", 65.4, 24.36, 1, "office", False),
        Node("STG_POSTAL", "Postal Office", 71.47, 31.8, 1, "office", False),
        Node("STG_PLACEMENT", "Placement Office", 71.47, 34.93, 1, "office", False),
        Node("STG_FESLA", "FESLA Office", 71.47, 37.93, 1, "office", False),
        # Exits
        Node("STG_EXIT_NW", "EXIT: North-West (via outside walk)", 3.6, 13.0, 1, "exit", True),
        Node("STG_EXIT_NE", "EXIT: Stairwell beside the CRs", 52.7, 9.5, 1, "exit", True),
        Node("STG_EXIT_E", "EXIT: ST Lobby", 73.4, 27.87, 1, "exit", True),
        Node("STG_EXIT_N", "EXIT: North Passage (by Computer Lab. 6)", 55.15, 7.4, 1, "exit", True),
        Node("STG_EXIT_SW", "EXIT: South-West (via outside walk)", 3.6, 38.2, 1, "exit", True),
        # North corridor
        Node("STG_HW_N1", "STG North Corridor (West)", 8.0, 13.0, 1, "hallway", False),
        Node("STG_HW_N2", "STG North Corridor", 25.0, 13.0, 1, "hallway", False),
        Node("STG_HW_N3", "STG North Corridor (Centre)", 37.4, 13.0, 1, "hallway", False),
        Node("STG_HW_N4", "STG North Corridor (East)", 55.15, 13.0, 1, "hallway", False),
        Node("STG_HW_N5", "STG North-East Corridor", 67.95, 13.0, 1, "hallway", False),
        # Centre corridor (beside ST-101..104) and lobby
        Node("STG_HW_C1", "STG Centre Corridor (Upper)", 54.9, 16.66, 1, "hallway", False),
        Node("STG_HW_C_103", "STG Centre Corridor (ST-103)", 54.9, 20.97, 1, "hallway", False),
        Node("STG_HW_C2", "STG Centre Corridor / Lobby", 54.9, 27.87, 1, "hallway", False),
        Node("STG_HW_C_102", "STG Centre Corridor (ST-102)", 54.9, 32.19, 1, "hallway", False),
        Node("STG_HW_C_101", "STG Centre Corridor (ST-101)", 54.9, 36.4, 1, "hallway", False),
        Node("STG_HW_C3", "STG Centre Corridor (Lower)", 54.9, 39.0, 1, "hallway", False),
        # East corridor (beside the lobby offices)
        Node("STG_HW_E_TOP", "STG East Corridor (Upper)", 67.95, 17.7, 1, "hallway", False),
        Node("STG_HW_E_MID", "STG East Corridor / Lobby", 67.95, 27.87, 1, "hallway", False),
        Node("STG_HW_E_LOW", "STG East Corridor (Lower)", 67.95, 37.93, 1, "hallway", False),
        # South corridor
        Node("STG_HW_S1", "STG South Corridor (West)", 15.2, 38.2, 1, "hallway", False),
        Node("STG_HW_S2", "STG South Corridor", 25.5, 38.2, 1, "hallway", False),
        Node("STG_HW_S3", "STG South Corridor (Centre)", 34.4, 38.2, 1, "hallway", False),
        Node("STG_HW_S4", "STG South Corridor (East)", 40.15, 38.2, 1, "hallway", False),
        # Steps south to pass beneath ST-101 on its way to the centre corridor
        Node("STG_HW_S5", "STG South-East Corridor", 47.0, 39.1, 1, "hallway", False),
    ]
    for node in nodes:
        graph.add_node(node)

    _connect(
        graph,
        [
            # North corridor
            ("STG_HW_N1", "STG_HW_N2", False),
            ("STG_HW_N2", "STG_HW_N3", False),
            ("STG_HW_N3", "STG_HW_N4", False),
            ("STG_HW_N4", "STG_HW_N5", False),
            # Centre corridor and lobby
            ("STG_HW_N4", "STG_HW_C1", False),
            ("STG_HW_C1", "STG_HW_C_103", False),
            ("STG_HW_C_103", "STG_HW_C2", False),
            ("STG_HW_C2", "STG_HW_C_102", False),
            ("STG_HW_C_102", "STG_HW_C_101", False),
            ("STG_HW_C_101", "STG_HW_C3", False),
            ("STG_HW_C2", "STG_HW_E_MID", False),
            # East corridor
            ("STG_HW_N5", "STG_HW_E_TOP", False),
            ("STG_HW_E_TOP", "STG_HW_E_MID", False),
            ("STG_HW_E_MID", "STG_HW_E_LOW", False),
            # South corridor
            ("STG_HW_S1", "STG_HW_S2", False),
            ("STG_HW_S2", "STG_HW_S3", False),
            ("STG_HW_S3", "STG_HW_S4", False),
            ("STG_HW_S4", "STG_HW_S5", False),
            ("STG_HW_S5", "STG_HW_C3", False),
            # Exits
            ("STG_EXIT_NW", "STG_HW_N1", False),
            ("STG_EXIT_NE", "STG_HW_N4", False),
            ("STG_EXIT_E", "STG_HW_E_MID", False),
            ("STG_EXIT_N", "STG_HW_N4", False),
            ("STG_EXIT_SW", "STG_HW_S1", False),
            # North row
            ("STG_CLINIC", "STG_HW_N1", False),
            ("STG_106", "STG_HW_N2", False),
            ("STG_105", "STG_HW_N2", False),
            ("STG_CLAB5", "STG_HW_N3", False),
            ("STG_CLAB6", "STG_HW_N5", False),
            ("STG_TESTING", "STG_HW_N5", False),
            # Centre block
            ("STG_104", "STG_HW_C1", False),
            ("STG_103", "STG_HW_C_103", False),
            ("STG_102", "STG_HW_C_102", False),
            ("STG_101", "STG_HW_C_101", False),
            ("STG_CANTEEN", "STG_HW_C3", False),
            ("STG_CANTEEN", "STG_HW_E_LOW", False),
            # South row
            ("STG_ITC_OFFICE", "STG_HW_S1", False),
            ("STG_ITC_DIRECTOR", "STG_HW_S2", False),
            ("STG_CLAB3", "STG_HW_S2", False),
            ("STG_CLAB2", "STG_HW_S3", False),
            ("STG_CLAB1", "STG_HW_S4", False),
            # East column offices
            ("STG_ELEC", "STG_HW_E_TOP", False),
            ("STG_GUIDANCE_TI", "STG_HW_E_TOP", False),
            ("STG_SECURITY", "STG_HW_E_MID", False),
            ("STG_INFORMATION", "STG_HW_E_MID", False),
            ("STG_POSTAL", "STG_HW_E_MID", False),
            ("STG_PLACEMENT", "STG_HW_E_LOW", False),
            ("STG_FESLA", "STG_HW_E_LOW", False),
        ],
    )
    return graph


def build_st_multifloor_graph() -> CampusGraph:
    """Merge ST ground floor and 3rd floor, joined by the three stairwells."""
    graph = build_st_ground_graph()
    third = build_st_floor3_graph()
    for node in third.nodes.values():
        graph.add_node(node)
    for u, v, edge in third.get_undirected_edges():
        graph.add_edge(u, v, distance=edge.distance, is_stairs=edge.is_stairs, bidirectional=True)

    # On the full building, the 3F "exits" are stairwells: each one goes down to the
    # ground floor, and the route continues to a real ground-floor exit from there.
    # (build_st_floor3_graph alone keeps them as exits so 3F can be tested on its own.)
    stairwells = {
        "ST_EXIT_NW": "STAIR: NW Stairwell (to ground floor)",
        "ST_EXIT_E_TOP": "STAIR: Stairwell by ST-312 (to ground floor)",
        "ST_EXIT_E_MID": "STAIR: Stairwell by Male CR (to ground floor)",
        "ST_EXIT_NE": "STAIR: NE Stairwell (to ground floor)",
        "ST_EXIT_W_MID": "STAIR: SW Stairwell by Computer Labs (to ground floor)",
        "ST_EXIT_S_LAB": "STAIR: Stairwell between CS rooms (to ground floor)",
    }
    for node_id, label in stairwells.items():
        node = graph.nodes[node_id]
        node.node_type = "stairs"
        node.is_exit = False
        node.label = label

    _connect(
        graph,
        [
            ("ST_EXIT_NW", "STG_EXIT_NW", True),
            ("ST_EXIT_E_TOP", "STG_HW_N2", True),
            ("ST_EXIT_E_MID", "STG_EXIT_NE", True),
            ("ST_EXIT_NE", "STG_HW_N5", True),
            ("ST_EXIT_W_MID", "STG_EXIT_SW", True),  # lands at the quadrangle's SW-corner stair
            ("ST_EXIT_S_LAB", "STG_HW_S2", True),
        ],
    )
    return graph


def get_st_floor3_visuals() -> Dict[int, FloorPlanVisuals]:
    """Return architectural layout visuals for ST Building 3rd Floor matching the placard."""
    return {
        3: FloorPlanVisuals(
            floor=3,
            title="ST Building - 3rd Floor Evacuation Plan",
            shell_polygon=[
                (9.3, 4.8),
                (23.6, 4.8),
                (23.6, 9.3),
                (63.4, 9.3),
                (63.4, 5.8),
                (65.4, 5.8),
                (65.4, 15.35),
                (70.08, 15.35),
                (70.08, 32.13),
                (65.4, 32.13),
                (65.4, 36.53),
                (47.03, 36.53),
                (47.03, 42.58),
                (21.0, 42.58),
                (21.0, 44.6),
                (9.3, 44.6),
            ],
            corridor_rects=[
                (9.3, 13.8, 65.4, 16.2),   # North corridor along ST-310..318
                (9.3, 4.8, 23.6, 6.8),     # Outer corridor around ST-309 / Janitorial
                (9.3, 4.8, 11.4, 44.6),    # West corridor down to the computer labs
                (63.4, 5.8, 65.4, 36.5),   # East corridor beside the guidance offices
                (10.4, 34.6, 27.2, 36.5),  # Corridor in front of the computer labs
            ],
            extra_boxes=[
                # Central quadrangle (open court)
                ArchitecturalBox(29.13, 25.4, 35.25, 18.4, "", "courtyard"),
                # Two X-marked light wells east of the quadrangle
                ArchitecturalBox(55.07, 26.37, 16.65, 20.35, "", "courtyard"),
                ArchitecturalBox(58.63, 18.53, 9.5, 4.65, "", "shaft"),
                ArchitecturalBox(58.63, 33.64, 9.5, 5.8, "", "shaft"),
                # Unlabelled rooms east of the Psychological Lab
                ArchitecturalBox(35.18, 39.55, 15.4, 6.0, "", "room_bay"),
                ArchitecturalBox(44.97, 39.55, 4.1, 6.0, "", "room_bay"),
            ],
            fire_extinguishers=[],
            wing_labels=[
                (38.0, 5.0, "ST Building third floor"),  # sits at the bottom once rotated
            ],
            world_bounds=(3.0, 73.0, 3.0, 49.5),
            rotate_180=True,  # the placard has north at the bottom
        )
    }


def get_st_ground_visuals() -> Dict[int, FloorPlanVisuals]:
    """Return architectural layout visuals for ST Building Ground Floor matching the placard."""
    return {
        1: FloorPlanVisuals(
            floor=1,
            title="ST Building - Ground Floor Evacuation Plan",
            shell_polygon=[
                (4.3, 4.2),
                (17.1, 4.2),
                (17.1, 6.4),
                (74.0, 6.4),
                (74.0, 47.9),
                (4.3, 47.9),
            ],
            corridor_rects=[
                (4.3, 12.4, 69.0, 13.9),   # North corridor past the labs
                (53.95, 6.4, 56.35, 12.4), # Passage between the stair and Computer Lab 6, out to the north
                (53.7, 12.4, 56.0, 39.5),  # Centre corridor beside ST-101 to ST-104
                (4.3, 37.4, 47.8, 39.0),   # South corridor along the computer labs
                (46.0, 38.6, 56.0, 39.5),  # Step beneath ST-101 to the centre corridor
                (53.7, 21.5, 74.0, 31.9),  # ST Lobby
                (66.9, 12.4, 69.0, 42.5),  # East corridor beside the lobby offices
            ],
            extra_boxes=[
                ArchitecturalBox(25.4, 25.6, 42.3, 23.4, "ST QUADRANGLE", "courtyard"),
                ArchitecturalBox(61.45, 17.97, 10.9, 7.05, "", "courtyard"),
                ArchitecturalBox(61.03, 35.45, 10.7, 7.05, "", "courtyard"),
                ArchitecturalBox(42.33, 9.48, 2.6, 4.7, "MALE\nCR", "room_bay"),
                ArchitecturalBox(44.93, 9.48, 2.6, 4.7, "FAC.\nCR", "room_bay"),
                ArchitecturalBox(47.53, 9.48, 2.6, 4.7, "FEM.\nCR", "room_bay"),
                ArchitecturalBox(50.13, 9.48, 2.6, 4.7, "FAC.\nCR", "room_bay"),
                # Former Computer Lab 4 and ITC Head & Staff Office: drawn as plain rooms
                ArchitecturalBox(9.62, 41.73, 8.1, 5.4, "", "room_bay"),
                ArchitecturalBox(9.62, 46.2, 8.1, 3.2, "", "room_bay"),
                ArchitecturalBox(30.5, 43.55, 2.3, 8.1, "ITC\nSYS.", "room_bay"),
                # Stairwells (non-routing; the exits model the ones used to evacuate)
                ArchitecturalBox(7.5, 34.5, 6.4, 5.6, "STAIR", "room_bay"),  # quad SW corner up to the south corridor, below the 3F SW stair
                ArchitecturalBox(18.5, 9.4, 2.8, 5.8, "STAIR", "room_bay"),
                ArchitecturalBox(50.7, 26.45, 5.2, 6.9, "STAIR", "room_bay"),
                ArchitecturalBox(15.1, 40.6, 2.6, 2.6, "STAIR", "room_bay"),
                ArchitecturalBox(45.4, 43.7, 3.6, 8.1, "STAIR", "room_bay"),
                ArchitecturalBox(60.0, 46.7, 24.0, 2.2, "", "room_bay"),
            ],
            fire_extinguishers=[],
            wing_labels=[
                (39.0, 2.7, "ST Building ground floor"),  # sits at the bottom once rotated
                (61.0, 24.6, "ST LOBBY"),
            ],
            world_bounds=(1.0, 77.0, 1.5, 51.5),
            rotate_180=True,  # the placard has north at the bottom
        )
    }


def get_oz_main_floor_visuals() -> Dict[int, FloorPlanVisuals]:
    """Return architectural layout visuals for OZ Main Floors 1 to 4."""
    bounds = (1.0, 60.5, 0.8, 51.0)  # tight around the outline so the plan fills the canvas
    return {
        1: FloorPlanVisuals(
            floor=1,
            title="OZ Building (Main + Annex) - Ground Floor",
            shell_polygon=OZ_MAIN_SHELL_F1,
            extra_shells=(OZ_LABS_SHELL,),
            corridor_rects=OZ_MAIN_CORRIDORS + OZ_LABS_CORRIDORS,
            extra_boxes=[
                ArchitecturalBox(6.8, 38.6, 8.2, 5.6, "FACULTY / CR", "wc"),
                OZ_ELEVATOR_BOX,
                *OZ_NORTH_CR_BOXES,
                ArchitecturalBox(46.45, 46.0, 3.0, 4.6, "", "room_bay"),
                ArchitecturalBox(17.35, 29.55, 5.0, 4.0, "WATER\nQUALITY", "room_bay"),
                ArchitecturalBox(18.4, 24.1, 4.0, 2.6, "AAS RM", "room_bay"),
                ArchitecturalBox(22.85, 23.4, 4.4, 4.6, "ME LAB\nOFFICE", "room_bay"),
            ],
            fire_extinguishers=[],
            wing_labels=[
                (9.0, 21.0, "OZ Labs annex"),
                (16.0, 33.8, "South wing"),
            ],
            world_bounds=bounds,
            x_stretch=OZ_X_STRETCH,
        ),
        2: FloorPlanVisuals(
            floor=2,
            title="OZ Building (Main + Annex) - Second Floor",
            shell_polygon=OZ_UPPER_SHELL,
            extra_shells=(OZ_LABS_SHELL,),
            corridor_rects=OZ_F23_CORRIDORS + OZ_LABS_CORRIDORS,
            extra_boxes=[
                ArchitecturalBox(6.8, 38.6, 8.2, 5.6, "CR", "wc"),
                OZ_ELEVATOR_BOX,
                *OZ_NORTH_CR_BOXES,
            ],
            fire_extinguishers=[],
            wing_labels=[
                (9.0, 21.0, "OZ Labs annex (2F)"),
                (16.0, 33.8, "South wing (2F)"),
                (53.5, 50.2, "Engineering wing (2F)"),
            ],
            world_bounds=bounds,
            x_stretch=OZ_X_STRETCH,
        ),
        3: FloorPlanVisuals(
            floor=3,
            title="OZ Building - Third Floor Evacuation Plan",
            shell_polygon=OZ_UPPER_SHELL,
            corridor_rects=OZ_F23_CORRIDORS,
            extra_boxes=[
                ArchitecturalBox(6.8, 38.6, 8.2, 5.6, "CR", "wc"),
                OZ_ELEVATOR_BOX,
                *OZ_NORTH_CR_BOXES,
            ],
            fire_extinguishers=[],
            wing_labels=[
                (16.0, 33.8, "South wing (3F)"),
                (53.5, 50.2, "Physics and AVR wing (3F)"),
            ],
            world_bounds=bounds,
            x_stretch=OZ_X_STRETCH,
        ),
        4: FloorPlanVisuals(
            floor=4,
            title="OZ Building - Fourth Floor Evacuation Plan",
            shell_polygon=OZ_F4_SHELL,
            corridor_rects=OZ_UPPER_CORRIDORS,
            extra_boxes=[
                ArchitecturalBox(4.6, 38.6, 3.8, 5.6, "CR", "wc"),
                ArchitecturalBox(16.85, 38.6, 19.7, 5.6, "LIBRARY STACKS", "gallery"),
                OZ_ELEVATOR_BOX,
                ArchitecturalBox(42.0, 11.1, 3.2, 3.2, "MALE\nCR", "room_bay"),
                ArchitecturalBox(39.3, 32.8, 9.6, 2.3, "HEAD, CHEM. DEPT.", "room_bay"),
                ArchitecturalBox(53.5, 32.4, 10.6, 31.4, "CHEMISTRY LAB\nSTATIONS", "gallery"),
            ],
            fire_extinguishers=[],
            wing_labels=[
                (16.0, 33.8, "South wing (4F)"),
                (53.5, 50.2, "Chemistry & Research (4F)"),
            ],
            world_bounds=bounds,
            x_stretch=OZ_X_STRETCH,
        ),
    }



def get_oz_labs_floor_visuals() -> Dict[int, FloorPlanVisuals]:
    """Return architectural layout visuals for OZ Laboratories (Annex) Floors 1 and 2."""
    bounds = (0.0, 50.0, 2.0, 38.0)
    return {
        1: FloorPlanVisuals(
            floor=1,
            title="OZ Laboratories (Annex) - 1st Floor",
            shell_polygon=OZ_LABS_SHELL,
            corridor_rects=OZ_LABS_CORRIDORS,
            extra_boxes=[],
            fire_extinguishers=[(14.5, 32.2), (43.5, 27.0)],
            wing_labels=[(25.0, 4.2, "OZ Laboratories annex (1F)")],
            world_bounds=bounds,
            x_stretch=OZ_X_STRETCH,
        ),
        2: FloorPlanVisuals(
            floor=2,
            title="OZ Laboratories (Annex) - 2nd Floor",
            shell_polygon=OZ_LABS_SHELL,
            corridor_rects=OZ_LABS_CORRIDORS,
            extra_boxes=[],
            fire_extinguishers=[(18.5, 19.8), (25.5, 19.8)],
            wing_labels=[(25.0, 4.2, "OZ Laboratories annex (2F)")],
            world_bounds=bounds,
            x_stretch=OZ_X_STRETCH,
        ),
    }


# ---------------------------------------------------------------------------
# CT Building, 2nd-7th floors (traced from the 2F placard, CT_2F_placard.webp).
# Every floor shares the 2F layout; 2F rooms are student lounges, 3F-7F classrooms.
# Two stairwells (west, and central beside the elevators) run down to ground exits.
# ---------------------------------------------------------------------------
CT_FLOORS = range(2, 8)

# Room slot -> (centre x, centre y, width, height) in metres
CT_ROOMS: Dict[str, Tuple[float, float, float, float]] = {
    "01": (10.85, 7.25, 17.3, 10.1),   # north-west
    "02": (35.2, 7.55, 10.9, 9.5),     # north-east, west half (south wall in line with x01)
    "03": (45.8, 7.55, 10.0, 9.5),     # north-east, east half
    "04": (12.8, 21.3, 12.2, 9.4),     # south-west (slanted south wall)
    "05": (36.5, 23.2, 9.6, 13.4),     # south-east, west half
    "06": (46.0, 23.2, 9.4, 13.4),     # south-east, east half
}
CT_LOUNGES_2F = {"01", "02", "04", "05"}  # the 2F rooms labelled Student Lounge
# On 3F-7F the open lobby between x01 and x02 is enclosed as a seventh room.
CT_MIDDLE_ROOM = ("07", (24.6, 9.4, 10.2, 5.8))


def _ct_rooms(fl: int) -> Dict[str, Tuple[float, float, float, float]]:
    rooms = dict(CT_ROOMS)
    if fl >= 3:
        rooms[CT_MIDDLE_ROOM[0]] = CT_MIDDLE_ROOM[1]
    return rooms


for _fl in CT_FLOORS:
    for _slot, (_x, _y, _w, _h) in _ct_rooms(_fl).items():
        _rid = f"CT{_fl}_R{_slot}"
        NODE_DIMENSIONS[_rid] = (_w, _h)
        _code = f"CT - {_fl}{_slot}"
        if _slot == CT_MIDDLE_ROOM[0]:
            _code = "CT ROOM"  # placeholder name until the real room number is known
        ST_PLACARD_LABELS[_rid] = (
            f"STUDENT LOUNGE\n{_code}" if _fl == 2 and _slot in CT_LOUNGES_2F else _code
        )
    NODE_DIMENSIONS[f"CT{_fl}_STAIR_W"] = (4.3, 4.4)
    # Central stair is a switchback: top end on the corridor, bottom landing by the restrooms
    NODE_DIMENSIONS[f"CT{_fl}_STAIR_C"] = (2.6, 3.2)
    NODE_DIMENSIONS[f"CT{_fl}_STAIR_CB"] = (2.6, 3.2)
    NODE_DIMENSIONS[f"CT{_fl}_STAIR_CD"] = (5.1, 2.0)
    ST_PLACARD_LABELS[f"CT{_fl}_STAIR_C"] = "STAIR ↑"
    ST_PLACARD_LABELS[f"CT{_fl}_STAIR_CB"] = ""  # landing, drawn as treads
    ST_PLACARD_LABELS[f"CT{_fl}_STAIR_CD"] = "STAIR ↓"


def build_ct_graph() -> CampusGraph:
    """Construct the CT Building graph, floors 2-7, joined by its two stairwells."""
    graph = CampusGraph()
    for fl in CT_FLOORS:
        p = f"CT{fl}_"
        for slot, (x, y, _w, _h) in _ct_rooms(fl).items():
            kind = "Student Lounge" if fl == 2 and slot in CT_LOUNGES_2F else "Classroom"
            name = f"CT Room ({fl}F)" if slot == CT_MIDDLE_ROOM[0] else f"CT-{fl}{slot} {kind} ({fl}F)"
            graph.add_node(Node(f"{p}R{slot}", name, x, y, fl, "room", False))
        for node in (
            Node(f"{p}STAIR_W", f"STAIR: West Stairwell ({fl}F)", 4.45, 19.75, fl, "stairs", False),
            Node(f"{p}STAIR_C", f"STAIR: Central Stairwell up flight ({fl}F)", 20.5, 18.2, fl, "stairs", False),
            Node(f"{p}STAIR_CB", f"STAIR: Central Stairwell landing ({fl}F)", 20.5, 21.4, fl, "stairs", False),
            # Down flight runs along the passage behind the elevators, beside the landing
            Node(f"{p}STAIR_CD", f"STAIR: Central Stairwell down flight ({fl}F)", 24.35, 21.6, fl, "stairs", False),
            Node(f"{p}HW_WL", f"{fl}F West Stair Lobby", 4.45, 14.6, fl, "hallway", False),
            Node(f"{p}HW_W", f"{fl}F West Corridor", 12.8, 14.6, fl, "hallway", False),
            Node(f"{p}HW_C", f"{fl}F Centre Lobby", 25.0, 14.6, fl, "hallway", False),
            Node(f"{p}HW_E1", f"{fl}F East Corridor", 31.0, 14.6, fl, "hallway", False),
            Node(f"{p}HW_E2", f"{fl}F East Corridor (End)", 45.8, 14.6, fl, "hallway", False),
            Node(f"{p}HW_CORE", f"{fl}F Passage behind Elevators", 31.0, 21.5, fl, "hallway", False),
        ):
            graph.add_node(node)
        _connect(
            graph,
            [
                (f"{p}HW_WL", f"{p}HW_W", False),
                (f"{p}HW_W", f"{p}HW_C", False),
                (f"{p}HW_C", f"{p}HW_E1", False),
                (f"{p}HW_E1", f"{p}HW_E2", False),
                (f"{p}HW_E1", f"{p}HW_CORE", False),
                (f"{p}STAIR_W", f"{p}HW_WL", True),
                # Central stairwell, two separate flights:
                #  - STAIR down (CD) is entered from the passage behind the elevators (CORE);
                #  - it lands on the floor below at the STAIR up end (C), which opens onto the
                #    main corridor, so on every floor the route goes round by E and CORE again.
                (f"{p}STAIR_CD", f"{p}HW_CORE", True),
                (f"{p}STAIR_C", f"{p}HW_C", True),
                (f"{p}STAIR_C", f"{p}STAIR_CB", True),
                (f"{p}R01", f"{p}HW_W", False),
                (f"{p}R04", f"{p}HW_W", False),
                (f"{p}R02", f"{p}HW_E1", False),
                (f"{p}R05", f"{p}HW_E1", False),
                (f"{p}R03", f"{p}HW_E2", False),
                (f"{p}R06", f"{p}HW_E2", False),
            ],
        )
        if fl >= 3:
            _connect(graph, [(f"{p}R07", f"{p}HW_C", False)])

    # Ground-level exits at the foot of each stairwell (the ground floor is not drawn yet)
    graph.add_node(Node("CT1_EXIT_W", "EXIT: West Stairwell (ground level)", 4.45, 19.75, 1, "exit", True))
    graph.add_node(Node("CT1_EXIT_C", "EXIT: Central Stairwell (ground level)", 20.5, 19.8, 1, "exit", True))
    links = [("CT2_STAIR_W", "CT1_EXIT_W", True), ("CT2_STAIR_CD", "CT1_EXIT_C", True)]
    for fl in CT_FLOORS:
        if fl > 2:
            links += [
                # West stair: a straight run down to the ground floor
                (f"CT{fl}_STAIR_W", f"CT{fl - 1}_STAIR_W", True),
                # Central stair: the down flight arrives at the STAIR up end of the floor below.
                (f"CT{fl}_STAIR_CD", f"CT{fl - 1}_STAIR_C", True),
            ]
    _connect(graph, links)
    return graph


# Placard primary routes: rooms whose wing is assigned a particular stairwell.
# Each entry is (designated exit, nodes of the other stairwell to stay out of).
# The CT east wing (and the middle room) evacuates by the central stairwell even on
# floors where the west stair is a shorter walk; if that stairwell is blocked, the
# app falls back to the nearest reachable exit.
_CT_WEST_STAIRWELL = frozenset({f"CT{fl}_STAIR_W" for fl in CT_FLOORS} | {"CT1_EXIT_W"})
PRIMARY_EXITS: Dict[str, Tuple[str, frozenset]] = {
    f"CT{fl}_R{slot}": ("CT1_EXIT_C", _CT_WEST_STAIRWELL)
    for fl in CT_FLOORS
    for slot in ("02", "03", "05", "06", "07")
}


def get_ct_visuals() -> Dict[int, FloorPlanVisuals]:
    """Return the CT Building floor plans (2F-7F share one outline)."""
    shell = [
        (2.2, 2.2), (19.5, 2.2), (19.5, 6.5), (29.7, 6.5), (29.7, 2.8), (50.8, 2.8),
        (50.8, 30.0), (31.6, 30.0), (31.6, 30.6), (18.9, 26.9), (18.9, 30.0),
        (6.7, 26.0), (6.7, 22.0), (2.2, 22.0),
    ]
    corridors = [
        (2.2, 12.3, 50.8, 16.4),   # Main corridor, west stair lobby to the east end
        (19.5, 6.5, 29.7, 12.6),   # Open lobby between CT-x01 and CT-x02
        (29.6, 16.4, 31.6, 22.6),  # Down past the elevators
        (21.8, 20.6, 31.6, 22.6),  # Passage behind the elevators to the central stair
    ]
    boxes = [
        ArchitecturalBox(23.2, 18.5, 2.3, 3.8, "ELEV", "room_bay"),
        ArchitecturalBox(25.6, 18.5, 2.3, 3.8, "ELEV", "room_bay"),
        ArchitecturalBox(28.0, 18.5, 2.3, 3.8, "ELEV", "room_bay"),
        # Male CR is L-shaped: behind the elevators, plus the part below the central stair
        ArchitecturalBox(
            24.9, 23.7, 0.0, 0.0, "MALE CR", "room_bay",
            points=(
                (18.95, 23.1), (22.5, 23.1), (22.5, 22.6), (27.3, 22.6), (27.3, 24.8),
                (22.5, 24.8), (22.5, 27.93), (18.95, 26.9),
            ),
        ),
        # Female CR: under the Male CR, wrapping round to below the PWD CR
        ArchitecturalBox(
            26.9, 26.8, 0.0, 0.0, "FEMALE CR", "room_bay",
            points=(
                (22.5, 24.8), (28.85, 24.8), (28.85, 25.9), (31.55, 25.9),
                (31.55, 30.55), (22.5, 27.93),
            ),
        ),
        ArchitecturalBox(30.15, 24.28, 2.6, 3.25, "PWD\nCR", "room_bay"),  # up to the passage, west to Male CR
    ]
    ordinal = {2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th"}
    return {
        fl: FloorPlanVisuals(
            floor=fl,
            title=f"CT Building - {ordinal[fl]} Floor Evacuation Plan",
            shell_polygon=shell,
            corridor_rects=corridors,
            extra_boxes=boxes,
            fire_extinguishers=[],
            wing_labels=[(26.5, 32.6, f"CT Building {ordinal[fl]} floor")],
            world_bounds=(0.5, 52.5, 0.5, 34.0),
        )
        for fl in CT_FLOORS
    }


def get_selectable_start_nodes(
    graph: CampusGraph, floor: int | None = None
) -> List[Node]:
    """Return all non-exit rooms, labs, offices, and stairwells sorted by floor and ID."""
    selectable_types = {"room", "lab", "office", "stairs"}
    return sorted(
        [
            n
            for n in graph.nodes.values()
            if n.node_type in selectable_types and (floor is None or n.floor == floor)
        ],
        key=lambda n: (n.floor, n.id),
    )
