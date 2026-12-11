#!/usr/bin/env python3

from __future__ import annotations

from abc import abstractmethod
import pathlib
import sys


class Button:
    @classmethod
    def parse(cls, s: str) -> Button:
        assert s.startswith("[") and s.endswith("]")
        s = s[1:-1]
        if s.isdigit():
            return Digit(int(s))
        if s[0] == "*":
            return Mult(int(s[1:]))
        if s[0] == "/":
            return Div(int(s[1:]))
        if "->" in s:
            [a, b] = s.split("->")
            return Replace(int(a), int(b))
        if s == "oct":
            return Oct()
        if s == "bksp":
            return Bksp()
        raise ValueError(f"invalid button: {s}")

    @abstractmethod
    def press(self, v: int) -> int: ...


class Digit(Button):
    def __init__(self, a):
        self._a = a

    def press(self, v: int) -> int:
        return v * 10 + self._a


class Mult(Button):
    def __init__(self, a):
        self._a = a

    def press(self, v: int) -> int:
        return v * self._a


class Div(Button):
    def __init__(self, a):
        self._a = a

    def press(self, v: int) -> int:
        return v // self._a


class Replace(Button):
    def __init__(self, a: int, b: int):
        self._a = str(a)
        self._b = str(b)

    def press(self, v: int) -> int:
        return int(str(v).replace(self._a, self._b))


class Oct(Button):
    def press(self, v: int) -> int:
        return int(oct(v)[2:])


class Bksp(Button):
    def press(self, v: int) -> int:
        s = str(v)[:-1]
        if not s:
            return 0
        return int(s)


def main(input: str) -> None:
    buttons = [Button.parse(x) for x in input.strip().split(" ")]

    print(mash_buttons(buttons, 3))
    print(mash_buttons(buttons))


def mash_buttons(buttons: list[Button], max_presses: int | None = None) -> int:
    numbers = {0}
    presses = 0
    while True:
        if max_presses and presses >= max_presses:
            break
        presses += 1

        added = False
        for n in numbers.copy():
            for b in buttons:
                new_value = b.press(n)
                if new_value <= 9999 and new_value not in numbers:
                    numbers.add(new_value)
                    added = True
        if not added:
            break
    return sum(numbers)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).read_text())
