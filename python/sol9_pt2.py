from pathlib import Path
import bisect

from tqdm import tqdm

from sol9_pt1 import calculate_area

tiles: list[str] = []
with (Path(__file__).resolve().parents[1] / "inputs" / "p9.txt").open() as f:
    for line in f:
        tiles.append(line.strip())

# Store all red tiles
red_tiles = set()
for tile in tiles:
    c = tuple(int(coord) for coord in tile.split(","))
    red_tiles.add(c)

# Find green tiles on the edges
green_tiles_edges = set()
print("Finding the green cells on the edges...")
for i in range(len(tiles)):
    actualc = tuple(int(coord) for coord in tiles[i].split(","))
    if i == len(tiles) - 1:
        nextc = tuple(int(coord) for coord in tiles[0].split(","))  # link the last to the first
    else:
        nextc = tuple(int(coord) for coord in tiles[i + 1].split(","))

    if actualc[0] == nextc[0]:  # same col
        for y in range(min(actualc[1], nextc[1]) + 1, max(actualc[1], nextc[1])):
            green_tiles_edges.add((actualc[0], y))
    elif actualc[1] == nextc[1]:  # same row
        for x in range(min(actualc[0], nextc[0]) + 1, max(actualc[0], nextc[0])):
            green_tiles_edges.add((x, actualc[1]))

boundary_cells = red_tiles.union(green_tiles_edges)

print("Creating boundary cell dictionary...")
boundary_cells_dict: dict[int, list[int]] = {}  # row -> list of cols
for b in boundary_cells:
    row = b[1]
    col = b[0]
    if row not in boundary_cells_dict:
        boundary_cells_dict[row] = [col]
    else:
        boundary_cells_dict[row].append(col)


# Get left most corners from the highest y to the lowest y
print("Finding left-most boundaries...")
left_boundary: dict[int, int] = {}  # row -> col

sorted_boundary = list(sorted(boundary_cells, key=lambda x: (x[1], x[0])))
prev_cell = sorted_boundary[0]
left_boundary[prev_cell[1]] = prev_cell[0]
for i in range(1, len(sorted_boundary)):
    actual_cell = sorted_boundary[i]
    if actual_cell[1] != prev_cell[1]:
        left_boundary[actual_cell[1]] = actual_cell[0]
    prev_cell = actual_cell

# Get right most corners from the highest y to the lowest y
print("Finding right-most boundaries...")
right_boundary: dict[int, int] = {}  # row -> col

sorted_boundary_right = list(sorted(boundary_cells, key=lambda x: (x[1], -x[0])))
prev_cell = sorted_boundary_right[0]
right_boundary[prev_cell[1]] = prev_cell[0]
for i in range(1, len(sorted_boundary_right)):
    actual_cell = sorted_boundary_right[i]
    if actual_cell[1] != prev_cell[1]:
        right_boundary[actual_cell[1]] = actual_cell[0]
    prev_cell = actual_cell


print("Finding walls in each row...")
max_x = max([x[0] for x in red_tiles])
walls_in_row: dict[int, list[int]] = {}  # row -> list of cols
for row in left_boundary:
    all_cols = sorted(boundary_cells_dict[row])
    for col in all_cols:
        if (col, row - 1) in boundary_cells or (col, row + 1) in boundary_cells:
            if row not in walls_in_row:
                walls_in_row[row] = [col]
            else:
                walls_in_row[row].append(col)

for row in walls_in_row:
    walls_in_row[row] = sorted(walls_in_row[row])


print("Analyzing pair of walls cells...")
# Analyse pair of wall cells
wall_cell_pairs: dict[tuple[int, int], int] = {}
for row in walls_in_row:
    inside = True
    walls_in_this_row = walls_in_row[row]

    prev_wall_col = walls_in_this_row[0]
    for i in range(1, len(walls_in_this_row)):
        actual_wall_col = walls_in_this_row[i]

        # Check if it's an edge
        if (prev_wall_col + 1, row) in boundary_cells:
            wall_cell_pairs[((prev_wall_col, row), (actual_wall_col, row))] = 2  # edge
            inside = not inside
        elif inside:
            wall_cell_pairs[((prev_wall_col, row), (actual_wall_col, row))] = 1  # inside
        else:
            wall_cell_pairs[((prev_wall_col, row), (actual_wall_col, row))] = 0  # outside

        inside = not inside
        prev_wall_col = actual_wall_col


def get_inside_pairs(row: int, min_col: int, max_col: int) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    """Get pairs of consecutive wall cells between and including the boundaries of min_col and max_col."""
    all_walls_cols = walls_in_row[row]

    # Use binary search to find the rightmost wall <= min_col
    left_idx = bisect.bisect_right(all_walls_cols, min_col) - 1

    # Use binary search to find the leftmost wall >= max_col
    right_idx = bisect.bisect_left(all_walls_cols, max_col)
    if right_idx >= len(all_walls_cols):
        return []

    # Create pairs from the relevant range in a single pass
    pairs = []
    for i in range(left_idx, right_idx):
        left_wall = all_walls_cols[i]
        right_wall = all_walls_cols[i + 1]
        pairs.append(((left_wall, row), (right_wall, row)))

    return pairs


def check_validity(min_x: int, max_x: int, min_y: int, max_y: int) -> bool:
    """Check if the cells within the rectangle are all valid.

    Returns `True` is the cells are all valid, `False` otherwise.
    """
    # Check if the left and right sides of triangle are inside the most external boundaries
    for row in range(min_y, max_y + 1):
        if min_x < left_boundary[row] or max_x > right_boundary[row]:
            return False

    # Scan all the rows of the triangle
    for row in range(min_y, max_y + 1):
        walls = get_inside_pairs(row, min_x, max_x)

        for w in walls:
            if wall_cell_pairs[(w[0][0], row), (w[1][0], row)] not in [2, 1]:
                return False

    return True


# Calculate the max area
visited: set[frozenset] = set()
max_area = 0
i = 0
for tile in tqdm(tiles, desc="Finding rectangle with biggest area...", disable=False):
    c1 = tuple(int(coord) for coord in tile.split(","))
    for j in range(i + 1, len(tiles)):
        c2 = tuple(int(coord) for coord in tiles[j].split(","))

        # Is this rectangle worth visit?
        area = calculate_area(c1, c2)
        if area < max_area:
            continue

        # Check if the triangle is already visited
        corners = frozenset([c1, c2])
        if corners in visited:
            continue
        visited.add(corners)

        if not check_validity(min(c1[0], c2[0]), max(c1[0], c2[0]), min(c1[1], c2[1]), max(c1[1], c2[1])):
            continue

        max_area = area

    i += 1

print(f"Max area: {max_area}")
