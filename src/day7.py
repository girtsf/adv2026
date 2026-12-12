#!/usr/bin/env python3

from __future__ import annotations

import dataclasses
import pathlib
import re
import sys

_AT_RE = re.compile(r"^(?P<target>\w+) is at (?P<y>\d+),(?P<x>\d+)$")
_DELTA_RE = re.compile(
    r"^(?P<target>\w+) is (?P<dy>[+-]\d+),(?P<dx>[+-]\d+) from (?P<rel>\w+)$"
)
_BETWEEN_RE = re.compile(r"^(?P<target>\w+) is between (?P<a>\w+) and (?P<b>\w+)$")


# A is at 10606,13707
@dataclasses.dataclass
class At:
    target: str
    y: int
    x: int


# B is +17,-161 from A
@dataclasses.dataclass
class Delta:
    target: str
    dy: int
    dx: int
    rel: str


# SHOVEL is between F and C
@dataclasses.dataclass
class Between:
    target: str
    a: str
    b: str


Instruction = At | Delta | Between


def parse_instruction(line: str) -> Instruction:
    if m := _AT_RE.match(line):
        return At(m["target"], int(m["y"]), int(m["x"]))
    elif m := _DELTA_RE.match(line):
        return Delta(m["target"], int(m["dy"]), int(m["dx"]), m["rel"])
    elif m := _BETWEEN_RE.match(line):
        return Between(m["target"], m["a"], m["b"])
    raise ValueError(f"failed to parse '{line}'")


def between(a: int, b: int) -> int:
    if a > b:
        return b + (a - b) // 2
    else:
        return a + (b - a) // 2


@dataclasses.dataclass
class State:
    target_instrs: dict[str, list[Instruction]]
    target_values: dict[str, tuple[int, int]] = dataclasses.field(default_factory=dict)

    @classmethod
    def parse(cls, s: str) -> State:
        out = {}
        for line in s.strip().splitlines():
            ins = parse_instruction(line)
            out.setdefault(ins.target, []).append(ins)
        return State(out)

    def compute(self, target: str) -> tuple[int, int]:
        if v := self.target_values.get(target):
            return v

        match self.target_instrs[target][0]:
            case At(_, y, x):
                v = (y, x)
            case Delta(_, dy, dx, rel):
                rel_v = self.compute(rel)
                v = (rel_v[0] + dy, rel_v[1] + dx)
            case Between(_, a, b):
                a_v = self.compute(a)
                b_v = self.compute(b)
                v = (between(a_v[0], b_v[0]), between(a_v[1], b_v[1]))
            case _ as i:
                print(i)
                assert False

        self.target_values[target] = v
        return v

    def part1(self) -> str:
        s = self.compute("SHOVEL")
        return f"{s[0]},{s[1]}"

    def part2(self) -> str:
        s = self.compute("X")
        return f"{s[0]},{s[1]}"


def main(input: str) -> None:
    state = State.parse(input)
    print(state.part1())
    # print(state.part2())


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
