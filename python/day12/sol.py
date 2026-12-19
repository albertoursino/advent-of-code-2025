from pathlib import Path

type Game = tuple[Coo, list[int]]
type Shape = list[list[str]]
type Coo = tuple[int, int]


def compute_possible_positions(cells: list[Coo], region_size: Coo) -> list[list[Coo]]:
    """Translate a fixed orientation to every position that fits in the region.

    Args:
        cells: Occupied cells as (x, y) coordinates.
        region_size: Region width and height.

    Returns:
        All in-bounds placements, preserving cell order in each placement.
        An orientation that does not fit has no placements.

    Raises:
        ValueError: If the orientation has no occupied cells.
    """
    if not cells:
        raise ValueError("An orientation must contain at least one occupied cell.")

    width, height = region_size
    min_x = min(x for x, _ in cells)
    max_x = max(x for x, _ in cells)
    min_y = min(y for _, y in cells)
    max_y = max(y for _, y in cells)

    return [[(x + dx, y + dy) for x, y in cells] for dy in range(-min_y, height - max_y) for dx in range(-min_x, width - max_x)]


def pre_checks(shapes_to_use: dict[int, list[Shape]], region_size: tuple[int, int]) -> None:
    """Raise if the shapes contain more cells than the region can hold.

    Args:
        shapes_to_use: Shape instances that must fit in the region.
        region_size: Height and width of the region.

    Raises:
        ValueError: If the total shape area exceeds the region area.
    """
    shapes_area = sum(sum(cell == "#" for row in shape for cell in row) for shapes in shapes_to_use.values() for shape in shapes)
    region_area = region_size[0] * region_size[1]

    if shapes_area > region_area:
        raise ValueError(f"The shapes require {shapes_area} cells, but the region has only {region_area}.")


def find_solution(game: Game, shapes_dict: dict[int, Shape]):
    region_size = game[0]
    shapes_to_use: dict[int, list[Shape]] = {}

    num_shapes = 0
    for i, s in enumerate(game[1]):
        if s > 0:
            shapes_to_use[i] = [shapes_dict[i]]
            num_shapes += 1
            for _ in range(1, s):
                shapes_to_use[i].append(shapes_dict[i])
                num_shapes += 1

    pre_checks(shapes_to_use, region_size)

    if num_shapes * 9 <= region_size[0] * region_size[1]:
        return True


def algorithm():
    shapes: dict[int, Shape] = {}
    games: list[Game] = []
    with (Path(__file__).resolve().parents[2] / "inputs" / "12.txt").open() as f:
        shape_idx = 0
        for line in f:
            line = line.rstrip("\n")
            if line != "" and ("." in line or "#" in line):
                if shape_idx not in shapes:
                    shapes[shape_idx] = [list(line)]
                else:
                    shapes[shape_idx].append(list(line))
            elif line == "":
                shape_idx += 1
            elif "x" in line:
                region_text, counts_text = line.split(":", maxsplit=1)
                width, height = map(int, region_text.split("x"))
                games.append(((width, height), list(map(int, counts_text.split()))))

    too_big = 0
    trivial = 0
    unknown = 0
    for _, game in enumerate(games):
        print(f"Solving game: {game}...")
        try:
            if find_solution(game, shapes):
                trivial += 1
            else:
                unknown += 1
        except ValueError:
            too_big += 1

    print(f"{too_big=}, {trivial=}, {unknown=}")


if __name__ == "__main__":
    algorithm()
