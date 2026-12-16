#!/usr/bin/env python3

from __future__ import annotations

import dataclasses
import math
import pathlib
import sys

PART2_OFFSET = 100000000000000


@dataclasses.dataclass
class Input:
    seed: str
    start: int
    length: int

    @classmethod
    def parse(cls, s: str) -> Input:
        lines = [x.split(":")[-1].strip() for x in s.strip().splitlines()]
        return Input(lines[0], int(lines[1]), int(lines[2]))


def get_step_and_offset(seed_len: int, pos: int) -> tuple[int, int]:
    if pos < seed_len:
        return 0, pos
    pos -= seed_len
    step = ((-1) + math.sqrt(1 + 8 * (pos + 1))) / 2
    step = math.ceil(step)
    full = (1 + (step - 1)) * (step - 1) // 2
    offset = pos - full

    return step, offset


def get_char(seed: str, pos: int) -> str:
    # print(f"get_char({seed},{pos})")
    seed_len = len(seed)
    while True:
        step, offset = get_step_and_offset(seed_len, pos)
        # print(f"  {step=} {offset=}")
        if step == 0:
            return seed[offset]
        offset_backwards = step - offset - 1
        pos = (step - 1) + offset_backwards


def solve(input: Input) -> str:
    s = ""
    for pos in range(input.start - 1, input.start - 1 + input.length):
        s += get_char(input.seed, pos)
    return s


def main(input_s: str) -> None:
    input = Input.parse(input_s)
    print(f"part 1: {solve(input)}")
    input.start += PART2_OFFSET
    print(f"part 2: {solve(input)}")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
