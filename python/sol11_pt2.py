from pathlib import Path

from sol11_pt1 import count_paths, build_oriented_graph

# Process input
devices: dict[str, list[str]] = {}
with (Path(__file__).resolve().parents[1] / "inputs" / "p11.txt").open() as f:
    for line in f:
        line = line.strip()
        devices[line.split(":")[0]] = [
            e for e in line.split(":")[1].split(" ") if e not in [" ", ""]
        ]


print("Building oriented graph...")
nodes = build_oriented_graph(devices)


print("Counting paths...")
order = ["svr", "fft", "dac", "out"]
result = 1
for i in range(len(order) - 1):
    result *= count_paths(
        starting_node=nodes[order[i]], target_node=nodes[order[i + 1]]
    )

print(f"Final result: {result}")
