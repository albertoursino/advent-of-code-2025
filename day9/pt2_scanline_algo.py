from pathlib import Path
from collections import deque

from pt1 import calculate_area


tiles: list[str] = []
with Path("day9/example.txt").open() as f:
    for line in f:
        tiles.append(line.strip())

# Store all red tiles
red_tiles = set()
for tile in tiles:
    c = tuple(int(coord) for coord in tile.split(","))
    red_tiles.add(c)

print(red_tiles)

# Find green tiles
green_tiles_edges = set()

print("Finding the green cells on the edges...")
# Find green tiles on the edges
for i, tile in enumerate(tiles):
    c = tuple(int(coord) for coord in tile.split(","))
    for j in range(i + 1, len(tiles)):
        c2 = tuple(int(coord) for coord in tiles[j].split(","))

        if c[0] == c2[0]:  # they're in the same column
            for y in range(min(c[1], c2[1]) + 1, max(c[1], c2[1])):
                green_tiles_edges.add((c[0], y))
        elif c[1] == c2[1]:  # they're in the same row
            for x in range(min(c[0], c2[0]) + 1, max(c[0], c2[0])):
                green_tiles_edges.add((x, c[1]))


corners = red_tiles.union(green_tiles_edges)

max_x = max(t[0] for t in red_tiles)
min_x = min(t[0] for t in red_tiles)
max_y = max(t[1] for t in red_tiles)
min_y = min(t[1] for t in red_tiles)

if len(tiles) > 100:
    initial_green_cell = (6972, 27574)
else:
    initial_green_cell = (4, 4)

# The initial green cell should not be part of the corner
if initial_green_cell in corners:
    raise Exception("The initial cell can't be part of the corner")

inner_green_tiles = set([initial_green_cell])
queue = deque([initial_green_cell])

print("Finding all the green cells (the cells within the corners)...")
while queue:
    x, y = queue.popleft()  # actual cell

    # Evaluate neighbors
    for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
        nx, ny = x + dx, y + dy

        # Raise if out of bounds
        if nx < min_x or nx > max_x or ny < min_y or ny > max_y:
            raise Exception("The initial cell is outside of the corners")

        # Skip if already visited or it's part of the corner
        if (nx, ny) in corners or (nx, ny) in inner_green_tiles:
            continue

        inner_green_tiles.add((nx, ny))
        queue.append((nx, ny))


def check_rectangle_validity(c1, c2, valid_cells):
    max_x = max(c1[0], c2[0])
    max_y = max(c1[1], c2[1])
    min_x = min(c1[0], c2[0])
    min_y = min(c1[1], c2[1])

    for i in range(min_y, max_y + 1):
        for j in range(min_x, max_x + 1):
            cell = (j, i)
            if cell not in valid_cells:
                return False

    return True


print("Finding rectangle with biggest area...")
max_area = 0
i = 0
for tile in tiles:
    for j in range(i + 1, len(tiles)):
        c1 = tuple(int(coord) for coord in tile.split(","))
        c2 = tuple(int(coord) for coord in tiles[j].split(","))

        # Check if the rectangle doesn't contain cells that are neither green or red
        valid_rectangle = check_rectangle_validity(c1, c2, inner_green_tiles.union(corners))

        if not valid_rectangle:
            continue

        area = calculate_area(c1, c2)
        if area > max_area:
            max_area = area
    i += 1

print(max_area)
