from pathlib import Path

from tqdm import tqdm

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

# Find green tiles
green_cell_bounds = set()

print("Finding the green cells on the edges...")
# Find green tiles on the edges
for i in range(len(tiles)):
    actualc = tuple(int(coord) for coord in tiles[i].split(","))
    if i == len(tiles) - 1:
        nextc = tuple(int(coord) for coord in tiles[0].split(","))
    else:
        nextc = tuple(int(coord) for coord in tiles[i + 1].split(","))

    if actualc[0] == nextc[0]:  # same col
        for y in range(min(actualc[1], nextc[1]) + 1, max(actualc[1], nextc[1])):
            green_cell_bounds.add((actualc[0], y))
    elif actualc[1] == nextc[1]:  # same row
        for x in range(min(actualc[0], nextc[0]) + 1, max(actualc[0], nextc[0])):
            green_cell_bounds.add((x, actualc[1]))

# print(green_tiles_edges)
# print(len(green_tiles_edges))

all_bounds = sorted(red_tiles.union(green_cell_bounds))

# TODO: find the outer layer right outside the boundary
actual_cell = (all_bounds[0][0] - 1, all_bounds[0][1])
associated_cell = all_bounds[0]
outer_layer = [(actual_cell, associated_cell)]

for i in range(1, len(all_bounds)):
    # TODO: the next outer cell is the one (or two) adjacent to `actual_cell` and to `associated_cell`
    pass


def check_rectangle_validity(c1, c2):
    """Checks if the triangle contains at least 1 cell of `outer_layer`. If yes, it's not valid."""
    # TODO
    pass


print("Finding rectangle with biggest area...")
max_area = 0
i = 0
for tile in tqdm(tiles):
    c1 = tuple(int(coord) for coord in tile.split(","))
    for j in range(i + 1, len(tiles)):
        c2 = tuple(int(coord) for coord in tiles[j].split(","))

        if check_rectangle_validity(c1, c2):
            continue

        area = calculate_area(c1, c2)
        if area > max_area:
            max_area = area
    i += 1

print(max_area)
