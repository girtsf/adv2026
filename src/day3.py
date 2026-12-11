#!/usr/bin/env python3

from __future__ import annotations

import dataclasses
import pathlib
import sys


@dataclasses.dataclass
class Grid:
    grid: list[str]

    @classmethod
    def parse(cls, input: str) -> Grid:
        return cls(input.strip().splitlines())

    def has_tree(self, y: int, x: int) -> bool:
        if 0 <= y < self.rows:
            if 0 <= x < self.cols:
                return self.grid[y][x] == "#"
        return False

    @property
    def rows(self) -> int:
        return len(self.grid)

    @property
    def cols(self) -> int:
        return len(self.grid[0])


def main(input: str) -> None:
    g = Grid.parse(input)
    print(part1(g))
    print(part2(g))


def part1(g: Grid) -> int:
    count = 0
    for y in range(g.rows):
        for x in range(g.cols):
            if not g.has_tree(y, x):
                continue
            for x2 in range(x + 1, g.cols):
                if not g.has_tree(y, x2):
                    continue
                delta = x2 - x
                if g.has_tree(y + delta, x) and g.has_tree(y + delta, x2):
                    count += 1
    return count


def part2(g: Grid) -> int:
    count = 0
    for y in range(g.rows):
        for x in range(g.cols):
            if not g.has_tree(y, x):
                continue
            for y2 in range(y, g.rows):
                x2_start = x + 1 if y2 == y else 0
                for x2 in range(x2_start, g.cols):
                    if not g.has_tree(y2, x2):
                        continue
                    delta_x = x2 - x
                    delta_y = y2 - y
                    if g.has_tree(y + delta_x, x - delta_y) and g.has_tree(
                        y2 + delta_x, x2 - delta_y
                    ):
                        # print(f"{y=},{x=}  {y2=},{x2=}")
                        count += 1
    # Due to the symmetry, we double count.
    return count // 2


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
