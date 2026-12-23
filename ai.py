import random
from board import N, FLEET, inside, ship_cells

STRAIGHT = [(1, 0), (-1, 0), (0, 1), (0, -1)]


class BaseAI:
    def __init__(self):
        self.tried = set()
        self.wounded = set()
        self.sunk_sizes = []

    def free_cells(self):
        return [(x, y) for y in range(N) for x in range(N) if (x, y) not in self.tried]

    def fire(self):
        x, y = self.choose()
        self.tried.add((x, y))
        return x, y

    def report(self, x, y, kind, ship):
        if kind == "hit":
            self.wounded.add((x, y))
        elif kind == "sunk":
            self.wounded -= set(ship)
            self.sunk_sizes.append(len(ship))


class EasyAI(BaseAI):
    def choose(self):
        return random.choice(self.free_cells())


class MediumAI(BaseAI):
    def choose(self):
        targets = []
        for x, y in self.wounded:
            for dx, dy in STRAIGHT:
                cell = (x + dx, y + dy)
                if inside(*cell) and cell not in self.tried:
                    targets.append(cell)
        if targets:
            return random.choice(targets)

        free = self.free_cells()
        chess = [c for c in free if (c[0] + c[1]) % 2 == 0]
        return random.choice(chess or free)


class HardAI(BaseAI):
    def choose(self):
        left = list(FLEET)
        for size in self.sunk_sizes:
            left.remove(size)

        score = {}
        for size in left:
            for y in range(N):
                for x in range(N):
                    for horizontal in (True, False):
                        cells = ship_cells(x, y, size, horizontal)
                        if not self.possible(cells):
                            continue
                        weight = 1 + 5 * sum(c in self.wounded for c in cells)
                        for c in cells:
                            if c not in self.tried:
                                score[c] = score.get(c, 0) + weight

        if not score:
            return random.choice(self.free_cells())
        best = max(score.values())
        return random.choice([c for c in score if score[c] == best])

    def possible(self, cells):
        for x, y in cells:
            if not inside(x, y):
                return False
            if (x, y) in self.tried and (x, y) not in self.wounded:
                return False
        return True


AI_BY_LEVEL = {1: EasyAI, 2: MediumAI, 3: HardAI}