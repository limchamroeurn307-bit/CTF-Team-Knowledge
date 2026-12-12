# Flag checker distributed as bytecode only (checker.pyc).
TARGET = @TARGET@
KEY = @KEY@


def check(s):
    if len(s) != len(TARGET):
        return False
    return all((ord(c) ^ KEY[i % len(KEY)] ^ (i * 11 % 256)) == TARGET[i] for i, c in enumerate(s))


if __name__ == "__main__":
    print("Correct!" if check(input("Flag: ")) else "Nope.")
