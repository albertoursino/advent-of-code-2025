from pathlib import Path

from sol1_utils import pass_from_zero


password = 0
actual_number = 50
with (Path(__file__).resolve().parents[1] / "inputs" / "p1.txt").open() as file:
    for line in file:
        line = line.strip()
        d = line[:1]
        c = int(line[1:])

        password += pass_from_zero(actual_number, d, c)

        if d == "R":
            actual_number = (actual_number + c) % 100
        else:
            actual_number = (actual_number - c) % 100

print(f"Password: {password}")
