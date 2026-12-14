from pathlib import Path


class Node:
    def __init__(
        self, name: str, childs: set["Node"] | None = None, parents: set["Node"] | None = None
    ) -> None:
        self.name = name
        self.childs: set[Node] = childs if childs is not None else set()
        self.parents: set[Node] = parents if parents is not None else set()


def build_oriented_graph(devices: dict) -> dict[str, Node]:
    nodes: dict[str, Node] = {}

    for device_name, child_names in devices.items():
        # Create the device node
        if device_name not in nodes:
            device_node = Node(name=device_name)
            nodes[device_name] = device_node
        else:
            device_node = nodes[device_name]

        # Create children nodes if they don't exist
        for c_name in child_names:
            if c_name not in nodes:
                child_node = Node(name=c_name, parents={device_node})
                nodes[c_name] = child_node
            else:
                nodes[c_name].parents.add(device_node)

        for c_name in child_names:
            device_node.childs.add(nodes[c_name])
    return nodes


def count_paths(starting_node: Node, target_node: Node) -> int:
    """Recursive algorithm to compute the number of paths from the starting node to the target.

    It uses the technique of memoization."""

    memo: dict[Node, int] = {}

    def execute(starting_node: Node, target_node: Node) -> int:
        """Count paths to the target, reusing cached counts for visited nodes."""
        if starting_node is target_node:
            return 1
        elif starting_node in memo:
            return memo[starting_node]

        children = starting_node.childs

        total = 0
        for c in children:
            total += execute(c, target_node)

        memo[starting_node] = total

        return total

    return execute(starting_node, target_node)


def main():
    # Process input
    devices: dict[str, list[str]] = {}
    with (Path(__file__).resolve().parents[2] / "inputs" / "p11.txt").open() as f:
        for line in f:
            line = line.strip()
            devices[line.split(":")[0]] = [
                e for e in line.split(":")[1].split(" ") if e not in [" ", ""]
            ]

    print("Building oriented graph...")
    nodes = build_oriented_graph(devices)

    print("Counting paths...")
    order = ["you", "out"]
    result = 1
    for i in range(len(order) - 1):
        result *= count_paths(
            starting_node=nodes[order[i]], target_node=nodes[order[i + 1]]
        )

    print(f"Final result: {result}")


if __name__ == "__main__":
    main()
