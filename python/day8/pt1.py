import math
from pathlib import Path


def compute_euclidean_distance(x1, y1, z1, x2, y2, z2) -> float:
    return math.dist((x1, y1, z1), (x2, y2, z2))


def merge_circuits(box1_idx: int, box2_idx: int, circuits: list[set[int]]) -> bool:
    """Merge the circuits containing box1_idx and box2_idx.

    Returns True if a merge was performed, False otherwise."""
    circuit1 = None
    circuit2 = None

    for circuit in circuits:
        if box1_idx in circuit:
            circuit1 = circuit
        if box2_idx in circuit:
            circuit2 = circuit

    if circuit1 == circuit2:
        return False
    if circuit1 is None or circuit2 is None:
        raise ValueError("Both boxes must belong to a circuit before merging.")
    circuit1.update(circuit2)
    circuits.remove(circuit2)
    return True


def check_if_in_circuits(box_index: int, circuits: list[set[int]]) -> bool:
    for circuit in circuits:
        if box_index in circuit:
            return True
    return False


def main():
    boxes: list[str] = []
    with (Path(__file__).resolve().parents[2] / "inputs" / "p8.txt").open() as f:
        for line in f:
            boxes.append(line.strip())

    # Compute all pairwise distances between boxes
    distances = {}

    for i, b in enumerate(boxes):
        cb = b.split(",")

        for j, next_b in enumerate(boxes):
            if i == j:
                continue

            cnext_b = next_b.split(",")
            distance = compute_euclidean_distance(
                float(cb[0]), float(cb[1]), float(cb[2]), float(cnext_b[0]), float(cnext_b[1]), float(cnext_b[2])
            )

            if (i, j) not in distances and (j, i) not in distances:
                distances[(i, j)] = distance

    distance_values_sorted = list(dict(sorted(distances.items(), key=lambda item: item[1])).keys())
    circuits: list[set[int]] = []
    stop_at = 999
    i = 1
    while i <= stop_at:
        next_pair = distance_values_sorted[i]

        if check_if_in_circuits(next_pair[0], circuits) and check_if_in_circuits(next_pair[1], circuits):
            merge_circuits(next_pair[0], next_pair[1], circuits)

        elif check_if_in_circuits(next_pair[0], circuits):
            for circuit in circuits:
                if next_pair[0] in circuit:
                    circuit.add(next_pair[1])
                    break

        elif check_if_in_circuits(next_pair[1], circuits):
            for circuit in circuits:
                if next_pair[1] in circuit:
                    circuit.add(next_pair[0])
                    break

        else:
            circuits.append({next_pair[0], next_pair[1]})

        i += 1

    circuits_lenghts = [len(circuit) for circuit in circuits]

    result = 1
    for circuit in sorted(circuits_lenghts, reverse=True)[:3]:
        result *= circuit

    print(result)


if __name__ == "__main__":
    main()
