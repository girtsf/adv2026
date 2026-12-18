from __future__ import annotations

import copy
import dataclasses
from typing import ClassVar, Generator


@dataclasses.dataclass
class Grid[T]:
    cells: list[list[T]]

    @classmethod
    def make(cls, rows: int, cols: int, value: T) -> Grid:
        return Grid([[value for _ in range(cols)] for _ in range(rows)])

    def copy(self) -> Grid:
        return Grid(copy.deepcopy(self.cells))

    def render(self, *, delim: str = " ", sub_fun=str) -> str:
        out = []
        for row in self.cells:
            out.append(delim.join(sub_fun(x) for x in row))

        return "\n".join(out)

    def rows(self) -> int:
        return len(self.cells)

    def cols(self) -> int:
        return len(self.cells[0])

    def in_bounds(self, pos: Pos) -> bool:
        if pos.y < 0 or pos.y >= self.rows():
            return False
        if pos.x < 0 or pos.x >= self.cols():
            return False
        return True

    def at(self, pos: Pos, *, delta: Pos | None = None) -> T | None:
        if delta:
            pos += delta
        if not self.in_bounds(pos):
            return None
        return self.cells[pos.y][pos.x]

    def set(self, pos: Pos, value: T) -> None:
        self.cells[pos.y][pos.x] = value

    def cell_iter(self) -> Generator[Pos]:
        for row in range(self.rows()):
            for col in range(self.cols()):
                yield Pos(row, col)


@dataclasses.dataclass(frozen=True)
class Pos:
    y: int
    x: int

    def coord(self, c: int) -> int:
        if c == 0:
            return self.y
        else:
            assert c == 1
            return self.x

    def __add__(self, other: Pos) -> Pos:
        return Pos(self.y + other.y, self.x + other.x)

    def __sub__(self, other: Pos) -> Pos:
        return Pos(self.y - other.y, self.x - other.x)

    def __neg__(self) -> Pos:
        return Pos(-self.y, -self.x)

    def __str__(self) -> str:
        py = "+" if self.y >= 0 else ""
        px = "+" if self.x >= 0 else ""
        return f"{py}{self.y},{px}{self.x}"

    N: ClassVar[Pos]
    E: ClassVar[Pos]
    S: ClassVar[Pos]
    W: ClassVar[Pos]
    ORTHOGONAL: ClassVar[set[Pos]]


Pos.N = Pos(-1, 0)
Pos.E = Pos(0, 1)
Pos.S = Pos(1, 0)
Pos.W = Pos(0, -1)
Pos.ORTHOGONAL = {Pos.N, Pos.E, Pos.S, Pos.W}
