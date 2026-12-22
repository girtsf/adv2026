#!/usr/bin/env python3

from __future__ import annotations

import dataclasses
import math
import pathlib
import re
import sys

_CONDITION_RE = re.compile(r"^if acc (?P<comp>.) (?P<value>-?\d+)$")
_INSTR_RE = re.compile(
    r"^acc = (?P<a>\S+)\s+(?P<op>\S+)\s+(?P<b>\S+)(\s+(?P<cond>if .*))?$"
)


@dataclasses.dataclass(frozen=True, order=True)
class Range:
    start: int
    end: int  # non-inclusive

    def intersect(self, other: Range) -> Range | None:
        start = max(self.start, other.start)
        end = min(self.end, other.end)
        if start < end:
            result = Range(start, end)
        else:
            result = None
        return result

    @classmethod
    def inf(cls) -> Range:
        return cls(-math.inf, math.inf)

    def __str__(self) -> str:
        return f"[{self.start}..{self.end})"


def fix_ranges(ranges: list[Range]) -> list[Range]:
    ranges.sort()
    if len(ranges) <= 1:
        return ranges
    pending_start, pending_end = ranges[0].start, ranges[0].end
    out = []
    for idx in range(1, len(ranges)):
        start, end = ranges[idx].start, ranges[idx].end
        if start <= pending_end:
            pending_end = max(pending_end, end)
        else:
            out.append(Range(pending_start, pending_end))
            pending_start, pending_end = start, end
    out.append(Range(pending_start, pending_end))
    return out


def count_ranges(ranges: list[Range]) -> int:
    cnt = 0
    for r in ranges:
        cnt += r.end - r.start
    return cnt


def test_fix_ranges():
    ranges = [
        Range(x, y)
        for x, y in [(0, 10), (0, 15), (3, 15), (20, 25), (22, 27), (27, 29)]
    ]
    r = fix_ranges(ranges)
    r = [(r.start, r.end) for r in r]
    assert r == [(0, 15), (20, 29)]


@dataclasses.dataclass(frozen=True, order=True)
class RangeWithOp:
    range: Range
    op: AccAddX | XSubAcc

    def intersect_range(self, other: Range) -> RangeWithOp | None:
        new_range = self.range.intersect(other)
        if not new_range:
            return None
        return RangeWithOp(new_range, self.op)

    def __str__(self) -> str:
        return f"{self.range} {self.op}"


@dataclasses.dataclass
class Condition:
    comp: str  # "<" or ">"
    value: int

    @classmethod
    def parse(cls, s: str) -> Condition:
        m = _CONDITION_RE.match(s)
        assert m
        return cls(m["comp"], int(m["value"]))

    def eval(self, acc: int) -> int:
        if self.comp == "<":
            return acc < self.value
        elif self.comp == ">":
            return acc > self.value
        assert False

    def to_range(self) -> Range:
        if self.comp == "<":
            return Range(-math.inf, self.value)
        else:  # >
            return Range(self.value + 1, math.inf)

    def to_inv_range(self) -> Range:
        if self.comp == "<":  # >=
            return Range(self.value, math.inf)
        else:  # <=
            return Range(-math.inf, self.value + 1)

    def __str__(self) -> str:
        return f"if acc {self.comp} {self.value}"


@dataclasses.dataclass
class Instruction:
    op: AccAddX | XSubAcc
    cond: Condition | None

    @classmethod
    def parse(cls, s: str) -> Instruction:
        m = _INSTR_RE.match(s)
        assert m, f"failed to parse '{s}'"
        cond = Condition.parse(m["cond"]) if m["cond"] else None
        if m["a"] == "acc":
            assert m["op"] == "+"
            op = AccAddX(int(m["b"]))
        else:
            assert m["b"] == "acc"
            assert m["op"] == "-"
            op = XSubAcc(int(m["a"]))
        return Instruction(op, cond)

    def eval(self, acc: int) -> int:
        if self.cond and not self.cond.eval(acc):
            return acc
        return self.op.eval(acc)

    def inverse(self, goal: Range) -> list[Range]:
        new_goal = self.op.inverse(goal)
        goals = []
        if self.cond:
            if tmp := self.cond.to_range().intersect(new_goal):
                goals.append(tmp)
            if tmp := self.cond.to_inv_range().intersect(goal):
                goals.append(tmp)
        else:
            goals.append(new_goal)
        return goals

    def __str__(self) -> str:
        cond = f" {self.cond}" if self.cond else ""
        return f"acc = {self.op}{cond}"


@dataclasses.dataclass(frozen=True)
class AccAddX:
    value: int

    def eval(self, acc: int) -> int:
        return acc + self.value

    def inverse(self, goal: Range) -> Range:
        return Range(goal.start - self.value, goal.end - self.value)

    def __str__(self) -> str:
        return f"acc + {self.value}"


@dataclasses.dataclass(frozen=True)
class XSubAcc:
    value: int

    def eval(self, acc: int) -> int:
        return self.value - acc

    def inverse(self, goal: Range) -> Range:
        return Range(self.value - goal.end + 1, self.value - goal.start + 1)

    def __str__(self) -> str:
        return f"{self.value} - acc"


Op = AccAddX | XSubAcc


def part1(instructions: list[Instruction]) -> int:
    acc = 2026
    for i in instructions:
        acc = i.eval(acc)
    return acc


def part2(instructions: list[Instruction]) -> int:
    goals = [Range(2026, 2026 + 1)]
    for instr in instructions[::-1]:
        new_goals = []
        for g in goals:
            tmp = instr.inverse(g)
            new_goals.extend(tmp)
        goals = fix_ranges(new_goals)
    return count_ranges(goals)


def main(input_s: str) -> None:
    instructions = [Instruction.parse(s) for s in input_s.strip().splitlines()]
    print(part1(instructions))
    print(part2(instructions))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
