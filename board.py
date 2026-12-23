import random

N = 10
CELL = 30
FLEET = [4, 3, 3, 2, 2, 2, 1, 1, 1, 1]


def inside(x, y):
    return 0 <= x < N and 0 <= y < N


def ship_cells(x, y, size, horizontal):
    if horizontal:
        return [(x + i, y) for i in range(size)]
    return [(x, y + i) for i in range(size)]


def neighbors(x, y):
    result = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (dx, dy) != (0, 0) and inside(x + dx, y + dy):
                result.append((x + dx, y + dy))
    return result


class Board:
    def __init__(self):
        self.ships = []
        self.shots = set()
        self.hits = set()

    def find_ship(self, x, y):
        for ship in self.ships:
            if (x, y) in ship:
                return ship
        return None

    def has_ship(self, x, y):
        return self.find_ship(x, y) is not None

    def can_place(self, cells):
        for x, y in cells:
            if not inside(x, y):
                return False
            for nx, ny in neighbors(x, y) + [(x, y)]:
                if self.has_ship(nx, ny):
                    return False
        return True

    def random_fill(self):
        while True:
            self.ships = []
            if all(self.add_random(size) for size in FLEET):
                return

    def add_random(self, size):
        for _ in range(300):
            x, y = random.randrange(N), random.randrange(N)
            cells = ship_cells(x, y, size, random.random() < 0.5)
            if self.can_place(cells):
                self.ships.append(cells)
                return True
        return False

    def shoot(self, x, y):
        self.shots.add((x, y))
        ship = self.find_ship(x, y)
        if ship is None:
            return "miss", None
        self.hits.add((x, y))
        if all(cell in self.shots for cell in ship):
            return "sunk", ship
        return "hit", None

    def all_sunk(self):
        return len(self.hits) == sum(len(ship) for ship in self.ships)