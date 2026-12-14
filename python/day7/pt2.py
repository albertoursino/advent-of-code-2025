from pathlib import Path

rows: list[str] = []
with (Path(__file__).resolve().parents[2] / "inputs" / "p7.txt").open() as f:
    for line in f:
        rows.append(line.strip())

initial_splitter = rows[0].index("S")

visited: dict[tuple[int, int], int] = {}  # (splitter_col, idx_rows_below) -> paths_count


def count_paths(splitter_col: int, idx_rows_below: int) -> int:
    """Counts how many paths can be created from the given splitter.

    Args:
        - splitter_col: An integer representing the column position of the splitter.
        - idx_rows_below: Index of the row in `rows` below the current splitter."""

    if (splitter_col, idx_rows_below - 1) in visited:
        return visited[(splitter_col, idx_rows_below - 1)]

    if idx_rows_below == len(rows) - 1:  # base case
        return 2

    next_row_with_splitters = rows[idx_rows_below + 1]
    paths_left, paths_right = 0, 0

    if next_row_with_splitters[splitter_col - 1] == "^":  # we go left and there's a splitter
        paths_left = count_paths(splitter_col - 1, idx_rows_below + 2)
    else:  # we go left and there's no splitter, continue down
        found = False
        for i, row in enumerate(rows[idx_rows_below + 1 :]):
            if row[splitter_col - 1] == "^":
                found = True
                paths_left = count_paths(splitter_col - 1, idx_rows_below + i + 2)
                break
        if not found:
            paths_left = 1

    if next_row_with_splitters[splitter_col + 1] == "^":  # we go right and there's a splitter
        paths_right = count_paths(splitter_col + 1, idx_rows_below + 2)
    else:  # we go right and there's no splitter, continue down
        found = False
        for i, row in enumerate(rows[idx_rows_below + 1 :]):
            if row[splitter_col + 1] == "^":
                found = True
                paths_right = count_paths(splitter_col + 1, idx_rows_below + i + 2)
                break
        if not found:
            paths_right = 1

    visited[(splitter_col, idx_rows_below - 1)] = paths_left + paths_right
    return paths_left + paths_right


print(count_paths(initial_splitter, 3))
