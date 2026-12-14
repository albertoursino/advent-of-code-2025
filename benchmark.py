"""Print end-to-end Python solution runtimes as a Markdown table."""

import subprocess
import sys
from pathlib import Path
from time import perf_counter


def main() -> int:
    """Time each available part and return nonzero if any solution fails."""
    root = Path(__file__).resolve().parent
    solution_dir = root / "python"
    days = sorted(
        int(day.name[3:])
        for day in solution_dir.glob("day*")
        if day.is_dir() and day.name[3:].isdigit()
    )
    print("| Day | Part 1 | Part 2 |")
    print("| --- | ---: | ---: |")

    failed = False
    for day in days:
        timings: list[str] = []
        for part in (1, 2):
            script = solution_dir / f"day{day}" / f"pt{part}.py"
            if not script.is_file():
                timings.append("-")
                continue

            start = perf_counter()
            result = subprocess.run(
                [sys.executable, str(script)],
                cwd=root,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )
            elapsed = perf_counter() - start
            if result.returncode != 0:
                failed = True
                timings.append("Failed")
                print(
                    f"{script.relative_to(root)} exited with status "
                    f"{result.returncode}:\n{result.stderr.rstrip()}",
                    file=sys.stderr,
                )
            elif elapsed < 0.1:
                timings.append(f"{elapsed * 1000:.3f} ms")
            else:
                timings.append(f"{elapsed:.3f} s")
        print(
            f"| [{day}](https://adventofcode.com/2025/day/{day}) | "
            f"{timings[0]} | {timings[1]} |"
        )

    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
