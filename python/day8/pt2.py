from pathlib import Path

from pt1 import check_if_in_circuits, compute_euclidean_distance, merge_circuits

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
last_significant_pair: tuple[int, int] | None = None

while distance_values_sorted:
    next_pair = distance_values_sorted.pop(0)
    merged_circuits = False

    if check_if_in_circuits(next_pair[0], circuits) and check_if_in_circuits(next_pair[1], circuits):  # both boxes are already in circuits
        merged_circuits = merge_circuits(next_pair[0], next_pair[1], circuits)

    elif check_if_in_circuits(next_pair[0], circuits):  # box1 is already in a circuit
        for circuit in circuits:
            if next_pair[0] in circuit:
                circuit.add(next_pair[1])
                merged_circuits = True
                break

    elif check_if_in_circuits(next_pair[1], circuits):  # box2 is already in a circuit
        for circuit in circuits:
            if next_pair[1] in circuit:
                circuit.add(next_pair[0])
                merged_circuits = True
                break

    else:  # neither box is in a circuit, create a new one
        circuits.append({next_pair[0], next_pair[1]})
        merged_circuits = True

    if len(circuits[0]) == len(boxes) and merged_circuits:  # all boxes are now connected
        last_significant_pair = next_pair
        break


if last_significant_pair is None:
    raise ValueError("No pair connects all boxes into a single circuit.")

print(int(boxes[last_significant_pair[0]].split(",")[0]) * int(boxes[last_significant_pair[1]].split(",")[0]))
