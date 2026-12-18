#!/usr/bin/env python3

from __future__ import annotations

import dataclasses
import enum
import pathlib
import sys

from utils import Grid
from utils import Pos


class Cell(enum.Enum):
    NW = "F"
    NE = "7"
    SW = "L"
    SE = "J"
    VER = "|"
    HOR = "-"
    DMG = "."
    OBSTR = "#"

    def __str__(self) -> str:
        return self.value


BOX_CHARS = {
    Cell.NW: "┌",
    Cell.NE: "┐",
    Cell.SW: "└",
    Cell.SE: "┘",
    Cell.HOR: "─",
    Cell.VER: "│",
}


CELL_CONNECTS_TO: dict[Cell, set[Pos]] = {
    Cell.NW: {Pos.E, Pos.S},
    Cell.NE: {Pos.W, Pos.S},
    Cell.SW: {Pos.N, Pos.E},
    Cell.SE: {Pos.N, Pos.W},
    Cell.VER: {Pos.N, Pos.S},
    Cell.HOR: {Pos.E, Pos.W},
}

TYPE_BY_CONNECTIONS: dict[frozenset[Pos], Cell] = {
    frozenset(v): k for k, v in CELL_CONNECTS_TO.items()
}

PRINT_TIMES = {
    Cell.VER: 2,
    Cell.HOR: 3,
    Cell.NW: 5,
    Cell.NE: 7,
    Cell.SW: 11,
    Cell.SE: 13,
}


@dataclasses.dataclass
class State:
    grid: Grid[Cell]

    @classmethod
    def parse(cls, s: str) -> State:
        grid = [[Cell(x) for x in y.strip()] for y in s.strip().splitlines()]
        return State(Grid(grid))

    def print_time(self) -> int:
        total = 0
        for pos in self.grid.cell_iter():
            at = self.grid.at(pos)
            if not at:
                continue
            pt = PRINT_TIMES.get(at, 0)
            pos_factor = 1 + pos.y + 1000 * pos.x
            total += pt * pos_factor
        return total

    def is_complete(self) -> bool:
        for pos in self.grid.cell_iter():
            at = self.grid.at(pos)
            if at is Cell.DMG:
                return False
        return True

    # (can_connect_to, must_connect_to) directions
    def get_connection_dirs(self, pos: Pos) -> tuple[set[Pos], set[Pos]]:
        can_connect_to = set()
        must_connect_to = set()
        for dir in Pos.ORTHOGONAL:
            nei = self.grid.at(pos, delta=dir)
            if not nei:
                continue
            if nei is Cell.DMG:
                can_connect_to.add(dir)
            elif nei is Cell.OBSTR:
                pass
            elif (-dir) in CELL_CONNECTS_TO[nei]:
                must_connect_to.add(dir)
                can_connect_to.add(dir)
        return can_connect_to, must_connect_to

    # True (made progress), False (no progress), None (no solution).
    def deduce_step(self) -> bool | None:
        updated = False
        for pos in self.grid.cell_iter():
            at = self.grid.at(pos)
            # print(f"{pos=} {at=}")
            if at is not Cell.DMG:
                continue

            can_connect_to, must_connect_to = self.get_connection_dirs(pos)

            if len(must_connect_to) > 2:
                return None
            elif len(must_connect_to) == 2:
                cell = TYPE_BY_CONNECTIONS[frozenset(must_connect_to)]
                # print(f"{pos=} has 2 must connects, is now is {cell=}")
            elif len(can_connect_to) == 2:
                cell = TYPE_BY_CONNECTIONS[frozenset(can_connect_to)]
                # print(f"{pos=} has 2 can connects, is now is {cell=}")
            else:
                continue

            # print(f"{pos=} {can_connect_to=} {must_connect_to=}")
            self.grid.set(pos, cell)
            updated = True

        return updated

    # True (have loop), False (no loop), None (no solution possible).
    def walk_loop(self, pos: Pos, seen: set[Pos]) -> bool | None:
        while True:
            at = self.grid.at(pos)
            assert at
            if at is Cell.DMG:
                return False
            if at is Cell.OBSTR:
                return None
            seen.add(pos)
            conns = CELL_CONNECTS_TO[at]
            nexts = [pos + c for c in conns]
            if not self.grid.in_bounds(nexts[0]) or not self.grid.in_bounds(nexts[1]):
                return None
            if nexts[0] not in seen:
                pos = nexts[0]
            elif nexts[1] not in seen:
                pos = nexts[1]
            else:
                return True

    # True (have loop), False (no loop), None (no solution possible).
    def find_closed_loop(self) -> bool | None:
        seen: set[Pos] = set()
        for pos in self.grid.cell_iter():
            if pos in seen:
                continue
            at = self.grid.at(pos)
            if at is Cell.DMG or at is Cell.OBSTR:
                continue
            result = self.walk_loop(pos, seen)
            if result or result is None:
                # print(f"find_closed_loop says: {result} at {pos}")
                return result

        return False

    # True (complete), False (incomplete), None (no solution possible).
    def iterate(self) -> bool | None:
        while True:
            result = self.deduce_step()
            if not result:
                return self.is_complete()
            if result is None:
                return None

    def part1(self) -> int:
        self.iterate()
        return self.print_time()

    # True: solution found
    def try_values_for_pos(self, pos: Pos) -> bool:
        at = self.grid.at(pos)
        if at is not Cell.DMG:
            return False
        valid = set()

        can_connect_to, must_connect_to = self.get_connection_dirs(pos)
        # XXX: only try where there is at least one connection
        if len(must_connect_to) == 0:
            return False

        for option, dir in CELL_CONNECTS_TO.items():
            # print(f"trying {option=} in {pos=} ({dir=} {can_connect_to=} {must_connect_to=})")
            if not can_connect_to.issuperset(dir):
                # print("nope, can't use due to can_connect")
                continue
            if not dir.issuperset(must_connect_to):
                # print("nope, can't use due to must_connect")
                continue

            backup = self.grid.copy()
            self.grid.set(pos, option)
            iterate_result = self.iterate()
            # print(f"{iterate_result=}")
            if iterate_result is None:
                self.grid = backup
                continue
            loop = self.find_closed_loop()
            if iterate_result:
                assert loop
                return True
            elif loop:
                self.grid = backup
                # print("mini loop")
                continue
            valid.add(option)
        # print(f"{valid=}")
        if len(valid) == 1:
            value = valid.pop()
            print(f"  === XXX placing {value} in {pos}")
            self.grid.set(pos, value)
        return False

    def print_grid(self) -> None:
        print(self.grid.render(delim="", sub_fun=lambda x: BOX_CHARS.get(x, str(x))))

    def part2(self) -> int:
        self.print_grid()
        while True:
            print("---")
            # print()
            for pos in self.grid.cell_iter():
                if self.try_values_for_pos(pos):
                    print("part2: complete")
                    print(self.grid.render(delim=""))
                    return self.print_time()
        # for pos in self.grid.cell_iter():


def main(input_s: str) -> None:
    state = State.parse(input_s)
    # print(state.grid.render(delim=""))
    # print()
    # print(state.grid.render(delim=""))
    print(f"part 1: {state.part1()}")
    print(f"part 2: {state.part2()}")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
