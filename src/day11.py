#!/usr/bin/env python3

from __future__ import annotations

import dataclasses
import pathlib
import re
import sys

_CONDITION_RE = re.compile(r"^if acc (?P<comp>.) (?P<value>-?\d+)$")
_INSTR_RE = re.compile(
    r"^acc = (?P<a>\S+)\s+(?P<op>\S+)\s+(?P<b>\S+)(\s+(?P<cond>if .*))?$"
)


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


@dataclasses.dataclass
class AccAddX:
    value: int

    def eval(self, acc: int) -> int:
        return acc + self.value


@dataclasses.dataclass
class XSubAcc:
    value: int

    def eval(self, acc: int) -> int:
        return self.value - acc


def part1(instructions: list[Instruction]) -> int:
    acc = 2026
    for i in instructions:
        acc = i.eval(acc)
    return acc


def main(input_s: str) -> None:
    instructions = [Instruction.parse(s) for s in input_s.strip().splitlines()]
    print(part1(instructions))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
