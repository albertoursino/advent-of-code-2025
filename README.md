# Advent of Code 2025

## Running Python solutions

Run `uv run python python/day1/pt1.py` from the repository root, replacing the day and part numbers as needed.

Put each puzzle input in `inputs/pN.txt`, where `N` is the day number. Example files use `inputs/pN_example.txt` (and `inputs/pN_example2.txt` when there is a second example). The `inputs/` directory is local and is not tracked by Git.

Day 4 part 1 reads `inputs/p5.txt`, and day 7 part 1 reads `inputs/p7_example.txt`.

## Python runtimes

Run `uv run benchmark.py` from the repository root to generate a Markdown table with one row per day and a timing for each available part. Times are single-run wall-clock measurements, including Python startup and input loading.

| Day | Part 1 | Part 2 |
| --- | ---: | ---: |
| [1](https://adventofcode.com/2025/day/1) | 0.115 s | 0.130 s |
| [2](https://adventofcode.com/2025/day/2) | 2.126 s | 4.143 s |
| [3](https://adventofcode.com/2025/day/3) | 73.545 ms | 79.710 ms |
| [4](https://adventofcode.com/2025/day/4) | 61.769 ms | 0.485 s |
| [5](https://adventofcode.com/2025/day/5) | 0.194 s | 0.181 s |
| [6](https://adventofcode.com/2025/day/6) | - | 67.063 ms |
| [7](https://adventofcode.com/2025/day/7) | 55.361 ms | 48.584 ms |
| [8](https://adventofcode.com/2025/day/8) | 3.443 s | 6.124 s |
| [9](https://adventofcode.com/2025/day/9) | 0.161 s | 62.238 s |
| [10](https://adventofcode.com/2025/day/10) | 18.766 s | 8.624 s |
| [11](https://adventofcode.com/2025/day/11) | 32.701 ms | 34.107 ms |
