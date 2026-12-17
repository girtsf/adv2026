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

    def deduce_step(self) -> bool:
        updated = False
        for pos in self.grid.cell_iter():
            at = self.grid.at(pos)
            # print(f"{pos=} {at=}")
            if at is not Cell.DMG:
                continue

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

            assert len(must_connect_to) <= 2
            cell = None
            if len(must_connect_to) == 2:
                cell = TYPE_BY_CONNECTIONS[frozenset(must_connect_to)]
                # print(f"{pos=} has 2 must connects, is now is {cell=}")
            elif len(can_connect_to) == 2:
                cell = TYPE_BY_CONNECTIONS[frozenset(can_connect_to)]
                # print(f"{pos=} has 2 can connects, is now is {cell=}")

            # print(f"{pos=} {can_connect_to=} {must_connect_to=}")
            if cell:
                self.grid.set(pos, cell)
                updated = True

        return updated


def main(input_s: str) -> None:
    state = State.parse(input_s)
    # print(state.grid.render(delim=""))
    # print()
    while True:
        if not state.deduce_step():
            break
    # print(state.grid.render(delim=""))
    print(state.print_time())


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
