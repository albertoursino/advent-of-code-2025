from pathlib import Path
from tqdm import tqdm

from pt1 import calculate_area

tiles: list[str] = []
with Path("day9/input.txt").open() as f:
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


boundary = frozenset(red_tiles.union(green_tiles_edges))

# Get left most corners from the highest y to the lowest y
print("Finding left-most boundaries...")
sorted_boundary = list(sorted(boundary, key=lambda x: (x[1], x[0])))

left_boundary: dict[int, int] = {}  # row -> col
prev_cell = sorted_boundary[0]
left_boundary[prev_cell[1]] = prev_cell[0]
for i in range(1, len(sorted_boundary)):
    actual_cell = sorted_boundary[i]
    if actual_cell[1] != prev_cell[1]:
        left_boundary[actual_cell[1]] = actual_cell[0]
    prev_cell = actual_cell


def find_green_tiles(rows: list[int], cols: list[int]):
    # Filter left corners
    left_corners_to_use = {}
    for cell in left_boundary:
        if cell[1] in rows:
            left_corners_to_use[cell] = left_boundary[cell]

    # Define starting column from which to save cells
    min_x = min(cols)

    green_cells = []

    for cell in left_corners_to_use:
        # print(f"Scanning from cell: {cell}")
        initial_col = cell[0]
        initial_row = cell[1]
        inside = True
        prev_cell = cell
        max_x = max(cols)

        for i in range(initial_col + 1, max_x):
            actual_cell = (i, initial_row)
            if actual_cell in boundary:
                if prev_cell in boundary:  # we're on an edge
                    pass
                elif inside:  # we're leaving the boundaries
                    inside = False
                elif not inside:  # we're entering the boundaries
                    inside = True
            elif inside and i >= min_x:  # start to save cells when we arrive at the interesting column
                green_cells.append(actual_cell)

            prev_cell = actual_cell

    return set(green_cells)


def get_boundaries(row: int):
    result = []
    for b in boundary:
        if b[1] == row:
            result.append(b)
    return result


def check_overlap(min_x, max_x, prev_b_0, actual_b_0):
    start2 = min(prev_b_0, actual_b_0)
    end2 = max(prev_b_0, actual_b_0)
    return (min_x <= end2) and (start2 <= max_x)


def contains_invalid_cells(c1: tuple[int, int], c2: tuple[int, int]):
    """Check if the triangle contains invalid cells."""
    max_y = max(c1[1], c2[1])
    min_y = min(c1[1], c2[1])

    max_x = max(c1[0], c2[0])
    min_x = min(c1[0], c2[0])

    for row in range(min_y, max_y + 1):
        col_left_boundary = left_boundary[row]
        if min_x < col_left_boundary:  # left most boundary is at the right of the triangle
            # print("left most boundary is at the right of the triangle")
            return False
        else:
            # TODO: Get boundaries close to the triangle
            left_y, right_y = get_boundaries(row, min_x, max_x)
            # print(f"boundary points in row: {boundary_points_in_row}")
            if check_overlap(min_x, max_x, prev_b[0], actual_b[0]):
                return False

    return True


# Calculate the max area
max_area = 0
i = 0
for tile in tqdm(tiles, desc="Finding rectangle with biggest area...", disable=False):
    c1 = tuple(int(coord) for coord in tile.split(","))
    for j in tqdm(range(i + 1, len(tiles)), disable=False):
        c2 = tuple(int(coord) for coord in tiles[j].split(","))
        # print(f"Checking triangle with corners: {c1}, {c2}")

        if not contains_invalid_cells(c1, c2):
            # print("Invalid")
            continue

        area = calculate_area(c1, c2)
        if area > max_area:
            max_area = area
            # print(f"Area updated: {max_area}")

    i += 1

print(f"Max area: {max_area}")
