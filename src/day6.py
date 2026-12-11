#!/usr/bin/env python3

from __future__ import annotations

import dataclasses
import math
import pathlib
import sys


@dataclasses.dataclass
class Graph:
    nodes: dict[int, set[int]]

    @classmethod
    def parse(cls, s: str) -> Graph:
        nodes: dict[int, set[int]] = {}
        for l in s.strip().splitlines():
            lhs, rhs = l.split("-")
            lhs_i = int(lhs)
            for rhs_one in rhs.split(","):
                rhs_i = int(rhs_one)
                nodes.setdefault(lhs_i, set()).add(rhs_i)
                nodes.setdefault(rhs_i, set()).add(lhs_i)
        return Graph(nodes)

    def neighbors(self, light: int) -> set[int]:
        return self.nodes[light].copy()

    def find_a_corner(self) -> int:
        for i, nodes in self.nodes.items():
            if len(nodes) == 2:
                return i
        assert False

    def size(self) -> int:
        count = len(self.nodes)
        size = int(math.sqrt(count))
        assert size * size == count
        return size


@dataclasses.dataclass
class Remapper:
    t: bool
    v: bool
    h: bool
    offset_row: int = 0
    offset_col: int = 0

    def map(self, pos: tuple[int, int], size: int) -> tuple[int, int]:
        if self.t:
            col, row = pos
        else:
            row, col = pos
        if self.h:
            col = size - col - 1
        if self.v:
            row = size - row - 1
        return (row + self.offset_row, col + self.offset_col)


@dataclasses.dataclass
class State:
    g: Graph

    # For part 2, requested light -> (row, col) mapping.
    lineup: dict[int, tuple[int, int]]

    # Mapping from light IDs to (row, col).
    l2pos: dict[int, tuple[int, int]] = dataclasses.field(default_factory=dict)
    # Mapping from (row, col) to light IDs.
    pos2l: dict[tuple[int, int], int] = dataclasses.field(default_factory=dict)

    @classmethod
    def parse(cls, s: str) -> State:
        g_lines, lineup_lines = s.split("---")
        return State(Graph.parse(g_lines), cls.parse_lineup(lineup_lines))

    @staticmethod
    def parse_lineup(s: str) -> dict[int, tuple[int, int]]:
        out = {}
        for line in s.strip().splitlines():
            lhs, rhs = line.split(" ")
            row_s, col_s = rhs.split(",")
            out[int(lhs)] = (int(row_s), int(col_s))
        return out

    def part2(self) -> None:
        size = self.g.size()

        for tr in [True, False]:
            for v in [True, False]:
                for h in [True, False]:
                    r = Remapper(tr, v, h)
                    l1_mapped = r.map(self.l2pos[1], size)
                    r.offset_row = self.lineup[1][0] - l1_mapped[0]
                    r.offset_col = self.lineup[1][1] - l1_mapped[1]
                    assert self.lineup[1] == r.map(self.l2pos[1], size)
                    if r.map(self.l2pos[2], size) != self.lineup[2]:
                        continue
                    if r.map(self.l2pos[3], size) != self.lineup[3]:
                        continue
                    # print(f"{tr=} {v=} {h=} works")

                    target_light = 2026 if 2026 in self.l2pos else 7
                    target_pos = r.map(self.l2pos[target_light], size)
                    print(f"{target_pos[0]},{target_pos[1]}")

    def add_mapping(self, light: int, row: int, col: int) -> None:
        self.l2pos[light] = (row, col)
        self.pos2l[(row, col)] = light

    def middle_light(self) -> int:
        mid = self.g.size() // 2
        return self.pos2l[(mid, mid)]

    def assign_coordinates(self) -> None:
        self.assign_edges()
        for row in range(1, self.g.size() - 1):
            self.assign_row(row)
        # print(f"{self.pos2l=}")

    def assign_row(self, row: int) -> None:
        # print(f"assign_row({row=})")
        for col in range(0, self.g.size() - 2):
            # print(f"{col=}")
            cur_node = self.pos2l[(row, col)]
            next_node = self.find_next_row_node(cur_node, row)
            # print(f"{next_node=} {row=} {(col+1)=}")
            self.add_mapping(next_node, row, col + 1)

    def find_next_row_node(self, cur_node: int, row: int) -> int:
        # print(f"find_next_row_node({cur_node=} {row=})")
        # Find node that we haven't seen yet. To differentiate between node
        # with col+1 vs row+1, we check that it has a neighbor at row - 1.
        out = set()
        for n in self.g.neighbors(cur_node):
            # Seen.
            if n in self.l2pos:
                continue
            for n2 in self.g.neighbors(n):
                if pos2 := self.l2pos.get(n2):
                    if pos2[0] == (row - 1):
                        out.add(n)
                        break
        assert len(out) == 1
        return out.pop()

    def assign_edges(self) -> None:
        # Find a corner, then walk down one edge.
        corner = self.g.find_a_corner()
        corner_nodes = self.g.nodes[corner].copy()
        self.l2pos[corner] = (0, 0)
        # print(f"{corner=} {self.l2pos=}")
        # Arbitrarily assign one edge.
        cur_node = corner_nodes.pop()
        row = 0
        col = 1
        drow = 0
        dcol = 1
        while True:
            self.add_mapping(cur_node, row, col)
            cur_node = self.find_next_edge_node(cur_node)
            if not cur_node:
                # print("done walking edges")
                break
            row += drow
            col += dcol
            if col >= self.g.size():
                # -->
                assert drow == 0
                assert dcol == 1
                col -= 1
                row += 1
                drow = 1
                dcol = 0
            elif row >= self.g.size():
                # v
                assert drow == 1
                assert dcol == 0
                row -= 1
                col -= 1
                drow = 0
                dcol = -1
            elif col < 0:
                assert drow == 0
                assert dcol == -1
                col += 1
                row -= 1
                drow = -1
                dcol = 0

        # print(f"{self.l2pos=}")

    def find_next_edge_node(self, cur_node: int) -> int | None:
        # Find node that we haven't seen yet and that doesn't have 4 neighbors.
        out = set()
        for n in self.g.neighbors(cur_node):
            # Seen.
            if n in self.l2pos:
                continue
            if len(self.g.neighbors(n)) >= 4:
                continue
            out.add(n)
        assert len(out) < 2
        if out:
            return out.pop()
        return None


def main(input: str) -> None:
    state = State.parse(input)
    state.assign_coordinates()
    # Part 1:
    print(state.middle_light())
    state.part2()


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
