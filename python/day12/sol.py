from pathlib import Path
from uuid import UUID, uuid4

from z3 import And, ArithRef, Implies, Int, ModelRef, Or, Solver, Sum, sat

type Game = tuple[Coo, list[int]]
type Shape = list[list[str]]
type Coo = tuple[int, int]
# [(a, [(x0, y0), (x1, y1), ...])] -> a + b + c + ... = 1 to select only 1 config
type Configurations = list[tuple[ArithRef, list[tuple[ArithRef, ArithRef]]]]


def remove_duplicates(abs_coo: dict[str, list[Coo]]) -> None:
    """Remove duplicate point layouts, ignoring translation.

    The dictionary is updated in place and keeps the first key for each layout.
    """
    seen: set[tuple[Coo, ...]] = set()

    for config_id, points in list(abs_coo.items()):
        if points:
            min_x = min(x for x, _ in points)
            min_y = min(y for _, y in points)
            signature = tuple(sorted((x - min_x, y - min_y) for x, y in points))
        else:
            signature = ()

        if signature in seen:
            del abs_coo[config_id]
        else:
            seen.add(signature)


def compute_possible_positions():
    pass


def build_variables(shape_idx: int, shape: Shape, region_size: Coo, prob: Solver) -> tuple[Solver, Configurations]:
    """Build the variables that describe the shape."""
    # [(a, [(x0, y0), (x1, y1), ...])] -> a + b + c + ... = 1 to select only 1 config
    configs: Configurations = []

    abs_coo: dict[str, list[Coo]] = {}
    shape_id = str(uuid4())
    for i, line in enumerate(shape):
        for j, e in enumerate(line):
            if e == "#":
                abs_coo.setdefault("nr" + shape_id, []).append((i, j))
                abs_coo.setdefault("nl" + shape_id, []).append((i, -j))
                abs_coo.setdefault("rr" + shape_id, []).append((j, i))
                abs_coo.setdefault("rl" + shape_id, []).append((j, -i))

    remove_duplicates(abs_coo)

    for config_id, abs in abs_coo.items():
        vars: list[tuple[ArithRef, ArithRef]] = []
        selected = Int(f"a_{shape_idx}_{config_id}")
        prob.add(Or(selected == 0, selected == 1))

        possible_pos = compute_possible_positions(abs, region_size)

        for pos in possible_pos:
            

        # Pinned variable
        x0 = Int(f"x_0_{shape_idx}_{config_id}")
        y0 = Int(f"y_0_{shape_idx}_{config_id}")
        vars.append((x0, y0))
        prob.add(
            Implies(
                selected == 1,
                And(x0 >= 0, x0 < region_size[0], y0 >= 0, y0 < region_size[1]),
            )
        )
        # Every other point is relative to the pinned var
        for i in range(1, len(abs)):
            coo = abs[i]
            x = Int(f"x_{i}_{shape_idx}_{config_id}")
            y = Int(f"y_{i}_{shape_idx}_{config_id}")
            prob.add(
                Implies(
                    selected == 1,
                    And(
                        x == x0 + coo[0],
                        x >= 0,
                        x < region_size[0],
                        y == y0 + coo[1],
                        y >= 0,
                        y < region_size[1],
                    ),
                )
            )
            vars.append((x, y))

        configs.append((selected, vars))

    prob.add(Sum([c[0] for c in configs]) == 1)

    return prob, configs


def constrain_overlaps(prob: Solver, all_configs: dict[UUID, Configurations]) -> Solver:
    """Add to the problem the constraints that shapes can't overlap.

    Return:
        The updated problem.
    """
    all_configs_copy = all_configs.copy()
    while all_configs_copy:
        _, configs_base = all_configs_copy.popitem()
        for selected_base, points_base in configs_base:
            for configs in all_configs_copy.values():
                for selected, points in configs:
                    for e_base in points_base:
                        for e in points:
                            prob.add(
                                Implies(
                                    And(selected_base == 1, selected == 1),
                                    Or(e_base[0] != e[0], e_base[1] != e[1]),
                                )
                            )
    return prob


def print_solution(region_size: Coo, all_configs: dict[UUID, Configurations], model: ModelRef) -> None:
    """Print the selected shape configurations as a labeled grid."""
    width, height = region_size
    grid = [["." for _ in range(width)] for _ in range(height)]

    for shape_idx, configs in enumerate(all_configs.values()):
        label = chr(ord("A") + shape_idx)
        selected_points = next(
            (points for selected, points in configs if model.eval(selected, model_completion=True).as_long() == 1),
            None,
        )
        if selected_points is None:
            raise ValueError(f"No configuration selected for shape {shape_idx}.")

        for x, y in selected_points:
            x_value = model.eval(x, model_completion=True).as_long()
            y_value = model.eval(y, model_completion=True).as_long()
            grid[y_value][x_value] = label

    print("\n".join("".join(row) for row in grid))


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
    prob = Solver()

    region_size = game[0]
    shapes_to_use: dict[int, list[Shape]] = {}

    for i, s in enumerate(game[1]):
        if s > 0:
            shapes_to_use[i] = [shapes_dict[i]]
            for _ in range(1, s):
                shapes_to_use[i].append(shapes_dict[i])

    pre_checks(shapes_to_use, region_size)

    all_configs: dict[UUID, Configurations] = {}

    # Build vars for each shape
    for idx, shapes in shapes_to_use.items():
        for s in shapes:
            shape_id = uuid4()
            prob, configs = build_variables(idx, s, region_size, prob)
            all_configs[shape_id] = configs

    # Add constraints for the overlaps
    prob = constrain_overlaps(prob, all_configs)

    status = prob.check()

    if status == sat:
        print_solution(region_size, all_configs, prob.model())
    else:
        print(f"Solver returned {status}; no solution was printed.")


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

    for game in games:
        print(f"Solving game: {game}...")
        find_solution(game, shapes)


if __name__ == "__main__":
    algorithm()
