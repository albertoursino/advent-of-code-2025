from pathlib import Path

rows: list[str] = []
input_path = Path(__file__).resolve().parents[1] / "inputs" / "p7_example.txt"
with input_path.open() as f:
    for line in f:
        rows.append(line.strip())

latest_beans = set([rows[0].index("S")])

splits = 0
i = 1
while i < len(rows):
    new_beans = latest_beans.copy()
    for idx in list(latest_beans):
        if rows[i][idx] == "^":
            new_beans.remove(idx)
            new_beans.add(idx - 1)
            new_beans.add(idx + 1)
            splits += 1
    latest_beans = new_beans
    i += 1

print(f"Total splits: {splits}")
