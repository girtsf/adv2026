#!/usr/bin/env python3

from __future__ import annotations

import pathlib
import sys


def main(input: str) -> None:
    ins = [count(line) for line in input.strip().splitlines()]
    # part 1:
    print(sum(ins))
    # part 2:
    print(count("".join(input.strip().splitlines())))


def count(s: str) -> int:
    for seq_len in range(1, len(s) + 1):
        if check(s, seq_len):
            return seq_len
    raise Exception("shouldn't get here")


def check(s: str, seq_len: int) -> bool:
    # print(f"checking {s=} {seq_len=}")
    pat = ["?"] * seq_len
    for i in range(len(s)):
        pat_pos = i % seq_len
        if pat[pat_pos] == "?":
            pat[pat_pos] = s[i]
        elif s[i] != "?" and s[i] != pat[pat_pos]:
            # print(f"nope {i=} {pat_pos=} {pat=}")
            return False
    # print("yup")
    return True


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
