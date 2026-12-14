from pathlib import Path


def calculate_area(c1: tuple[int, ...], c2: tuple[int, ...]) -> int:
    """Givens the coordinates of two corners of a rectangle, calculates its area."""
    width = abs(c2[0] - c1[0]) + 1
    height = abs(c2[1] - c1[1]) + 1
    return width * height


def main():
    tiles: list[str] = []
    with (Path(__file__).resolve().parents[2] / "inputs" / "p9.txt").open() as f:
        for line in f:
            tiles.append(line.strip())

    # print(tiles)

    max_area = 0
    for i, tile in enumerate(tiles):
        for j in range(i + 1, len(tiles)):
            c1 = tuple(int(coord) for coord in tile.split(","))
            c2 = tuple(int(coord) for coord in tiles[j].split(","))
            area = calculate_area(c1, c2)
            max_area = max(max_area, area)

    print(max_area)


if __name__ == "__main__":
    main()


def test_calculate_area():
    assert calculate_area((1, 1), (4, 5)) == 20
    assert calculate_area((0, 0), (3, 3)) == 16
    assert calculate_area((-1, -1), (1, 1)) == 9
    assert calculate_area((1, 7), (1, 1)) == 7


test_calculate_area()
