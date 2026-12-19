from pathlib import Path

from z3 import ArithRef, Int, Optimize, Or, sat

type Game = tuple[Coo, list[int]]
type Shape = list[list[str]]
type Coo = tuple[int, int]


def build_variables(shape_idx: int, shape: Shape, region_size: Coo, prob: Optimize) -> tuple[Optimize, list[tuple[ArithRef, ArithRef]]]:
    """Build the variables that describe the shape.

    No rotations and flips for now.

    If a shape is a triangle: (x0, y0), (x1, y1+1), (x2+1, y2) How do I represent them??
    """
    vars: list[tuple[ArithRef, ArithRef]] = []
    abs_coo: list[Coo] = []
    for i, line in enumerate(shape):
        for j, e in enumerate(line):
            if e == "#":
                abs_coo.append((i, j))

    pin = abs_coo[0]
    x0 = Int(f"x_{shape_idx}_0")
    y0 = Int(f"y_{shape_idx}_0")
    vars.append((x0, y0))
    prob.add(x0 >= 0, x0 <= region_size[0])
    prob.add(y0 >= 0, y0 <= region_size[0])

    for i in range(1, len(abs_coo)):
        coo = abs_coo[i]
        x = Int(f"x_{shape_idx}_{i}")
        y = Int(f"y_{shape_idx}_{i}")
        prob.add(x == x0 + coo[0] - pin[0], x >= 0, x <= region_size[0])
        prob.add(y == y0 + coo[1] - pin[1], y >= 0, y <= region_size[1])
        vars.append((x, y))

    return prob, vars


def constrain_overlaps(
    prob: Optimize,
    shapes_var: list[list[tuple[ArithRef, ArithRef]]],
) -> Optimize:
    """Add to the problem the constraints that shapes can't overlap.

    Return:
        The updated problem.
    """
    for idx_base, vars_base in enumerate(shapes_var):
        for idx, vars in enumerate(shapes_var):
            if idx == idx_base:
                continue
            for v_base in vars_base:
                for v in vars:
                    prob.add(Or(v_base[0] != v[0], v_base[1] != v[1]))
    return prob


def find_solution(game: Game, shapes_dict: dict[int, Shape]):
    prob = Optimize()

    region_size = game[0]
    all_shapes: dict[int, list[Shape]] = {}

    for i, s in enumerate(game[1]):
        if s > 0:
            all_shapes[i] = [shapes_dict[i]]
            for _ in range(1, s):
                all_shapes[i].append(shapes_dict[i])

    shapes_var: list[list[tuple[ArithRef, ArithRef]]] = []
    objective: ArithRef | None = None

    # Build vars for each shape
    for idx, shapes in all_shapes.items():
        for s in shapes:
            prob, vars = build_variables(len(shapes_var), s, region_size, prob)
            shapes_var.append(vars)
            objective = vars[0][0]

    if objective is not None:
        prob.minimize(objective)

    # Add constraints for the region
    prob = constrain_overlaps(prob, shapes_var)

    status = prob.check()

    if status == sat:
        model = prob.model()
        for shape_idx, points in enumerate(shapes_var):
            for point_idx, (x, y) in enumerate(points):
                x_value = model.eval(x, model_completion=True).as_long()
                y_value = model.eval(y, model_completion=True).as_long()
                print(f"shape {shape_idx}, point {point_idx}: ({x_value}, {y_value})")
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

    find_solution(games[0], shapes)


if __name__ == "__main__":
    algorithm()
