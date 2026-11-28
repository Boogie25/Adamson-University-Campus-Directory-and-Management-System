# Adamson University - Campus Evacuation and Directory System

An interactive Python desktop application for multi-floor campus emergency evacuation routing and room lookup across Adamson University buildings, powered by a custom `MinHeap` and A* pathfinding.

## Buildings and Floors
- **OZ Building (Main + Annex):** Main Building Floors 1F to 4F connected by stairwells, merged with OZ Laboratories Annex (1F and 2F).
- **ST Building (Ground + 3rd Floor):** Ground Floor (1F) and 3rd Floor (3F) connected by stairwells.
- **CT Building (2nd-7th Floor):** Floors 2F to 7F connected by West and Central stairwells down to ground exits.

## Key Features
- **Custom Data Structures (`data_structures.py`):** Array-backed `MinHeap` (without `heapq`) and `CampusGraph` with bidirectional weighted edges and hazard blocking.
- **A* Evacuation Solver (`algorithms.py`):** Admissible Euclidean heuristic search (`astar_search`, `find_nearest_exit`) comparing all reachable exits and recording step-by-step frontier expansions.
- **Interactive Floor Plan UI (`main.py`):** Built with CustomTkinter, featuring 90-degree orthogonal corridor routing, left-click room selection, right-click hazard blocking/rerouting, step-by-step search animation, and Light/Dark themes.
- **Campus Topologies (`oz_data.py`):** Floor plan shells, corridor bands, rooms, exits, fire bells, and fire extinguishers.

## Running the App
```powershell
pip install -r requirements.txt
python main.py
```

## Running Tests
```powershell
pytest -v test_evacuation.py
```
