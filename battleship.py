import pygame
from board import N, CELL, FLEET, Board, inside, ship_cells
from ai import AI_BY_LEVEL

FPS = 60
AI_DELAY = 700
WIDTH, HEIGHT = 820, 560
LEFT = (70, 90)
RIGHT = (450, 90)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)

LETTERS = "АБВГДЕЖЗИК"
LEVELS = {1: "Лёгкий", 2: "Средний", 3: "Сложный"}
LEVEL_KEYS = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3}


def cell_rect(origin, x, y):
    return pygame.Rect(origin[0] + x * CELL, origin[1] + y * CELL, CELL, CELL)


def cell_at(origin, pos):
    x = (pos[0] - origin[0]) // CELL
    y = (pos[1] - origin[1]) // CELL
    if inside(x, y):
        return x, y
    return None


def draw_cross(screen, rect, color):
    pygame.draw.line(screen, color, rect.topleft, rect.bottomright, 3)
    pygame.draw.line(screen, color, rect.topright, rect.bottomleft, 3)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Морской бой")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 30)
        self.small = pygame.font.Font(None, 24)
        self.big = pygame.font.Font(None, 44)

        self.running = True
        self.level = 1
        self.player = Board()
        self.enemy = Board()
        self.horizontal = True
        self.hover = None
        self.turn = "player"
        self.shots = 0
        self.ai_time = 0
        self.last_fleet = None
        self.message = ""
        self.go_menu()


    def go_menu(self):
        self.state = "menu"
        self.message = ""

    def start_placing(self, level):
        self.level = level
        self.player = Board()
        self.enemy = Board()
        self.state = "placing"
        self.horizontal = True
        self.message = ""

    def start_battle(self):
        self.enemy = Board()
        self.enemy.random_fill()
        self.ai = AI_BY_LEVEL[self.level]()
        self.last_fleet = [list(ship) for ship in self.player.ships]
        self.state = "playing"
        self.turn = "player"
        self.shots = 0
        self.message = "Ваш ход: стреляйте по полю противника"

    def replay(self):
        fleet = self.last_fleet
        self.start_placing(self.level)
        self.player.ships = fleet
        self.start_battle()

    def finish(self, text):
        self.state = "over"
        self.message = text

    def fleet_ready(self):
        return len(self.player.ships) == len(FLEET)


    def buttons(self):
        if self.state == "menu":
            return [
                (pygame.Rect(300, 170, 220, 50), "1. Лёгкий", "lvl1"),
                (pygame.Rect(300, 250, 220, 50), "2. Средний", "lvl2"),
                (pygame.Rect(300, 330, 220, 50), "3. Сложный", "lvl3"),
            ]
        if self.state == "placing":
            items = [("Случайно", "random"), ("Очистить", "clear"),
                     ("Начать", "start"), ("В меню", "menu")]
        elif self.state == "playing":
            items = [("В меню", "menu")]
        else:
            items = [("Заново", "again"), ("Играть снова", "replay"),
                     ("В меню", "menu")]
        return [(pygame.Rect(70 + 180 * i, 440, 160, 44), text, action)
                for i, (text, action) in enumerate(items)]

    def enabled(self, action):
        return action != "start" or self.fleet_ready()

    def do_action(self, action):
        self.message = ""
        if action.startswith("lvl"):
            self.start_placing(int(action[3:]))
        elif action == "random":
            self.player.random_fill()
        elif action == "clear":
            self.player.ships = []
        elif action == "start":
            self.start_battle()
        elif action == "again":
            self.start_placing(self.level)
        elif action == "replay":
            self.replay()
        elif action == "menu":
            self.go_menu()


    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.MOUSEMOTION:
            self.hover = cell_at(LEFT, event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.click(event.button, event.pos)
        elif event.type == pygame.KEYDOWN:
            self.key(event.key)

    def key(self, key):
        if key == pygame.K_ESCAPE:
            if self.state == "menu":
                self.running = False
            else:
                self.go_menu()
        elif self.state == "menu" and key in LEVEL_KEYS:
            self.start_placing(LEVEL_KEYS[key])
        elif self.state == "placing" and key == pygame.K_r:
            self.horizontal = not self.horizontal

    def click(self, button, pos):
        if self.state == "playing" and self.turn == "ai":
            return

        for rect, _, action in self.buttons():
            if rect.collidepoint(pos):
                if self.enabled(action):
                    self.do_action(action)
                return

        if self.state == "placing" and button == 1:
            self.place_ship(pos)
        elif self.state == "placing" and button == 3:
            if self.player.ships:
                self.player.ships.pop()
        elif self.state == "playing" and button == 1:
            self.shoot(pos)


    def place_ship(self, pos):
        cell = cell_at(LEFT, pos)
        if cell is None or self.fleet_ready():
            return
        size = FLEET[len(self.player.ships)]
        cells = ship_cells(cell[0], cell[1], size, self.horizontal)
        if self.player.can_place(cells):
            self.player.ships.append(cells)
            self.message = ""
        else:
            self.message = "Сюда нельзя поставить корабль"

    def shoot(self, pos):
        cell = cell_at(RIGHT, pos)
        if cell is None or cell in self.enemy.shots:
            return

        kind, ship = self.enemy.shoot(*cell)
        self.shots += 1
        if kind == "miss":
            self.message = "Промах. Ходит компьютер"
            self.turn = "ai"
            self.ai_time = pygame.time.get_ticks() + AI_DELAY
        elif kind == "hit":
            self.message = "Попадание! Ходите ещё раз"
        else:
            self.message = f"Корабль из {len(ship)} палуб потоплен!"

        if self.enemy.all_sunk():
            self.finish("Вы победили!")

    def ai_move(self):
        x, y = self.ai.fire()
        kind, ship = self.player.shoot(x, y)
        self.ai.report(x, y, kind, ship)

        if kind == "miss":
            self.turn = "player"
            self.message = "Компьютер промахнулся. Ваш ход"
            return

        self.ai_time = pygame.time.get_ticks() + AI_DELAY
        if kind == "hit":
            self.message = "Компьютер попал и стреляет ещё раз"
        else:
            self.message = f"Компьютер потопил ваш корабль ({len(ship)} палуб)"

        if self.player.all_sunk():
            self.finish("Компьютер победил")

    def update(self):
        if (self.state == "playing" and self.turn == "ai"
                and pygame.time.get_ticks() >= self.ai_time):
            self.ai_move()


    def text(self, s, font, x, y, color=BLACK):
        image = font.render(s, True, color)
        self.screen.blit(image, image.get_rect(center=(x, y)))

    def draw_board(self, origin, title, board, show_ships):
        ox, oy = origin
        self.text(title, self.font, ox + N * CELL // 2, oy - 40)
        for i in range(N):
            self.text(LETTERS[i], self.small, ox + i * CELL + CELL // 2, oy - 12)
            self.text(str(i + 1), self.small, ox - 14, oy + i * CELL + CELL // 2)

        for y in range(N):
            for x in range(N):
                rect = cell_rect(origin, x, y)
                pygame.draw.rect(self.screen, WHITE, rect)
                pygame.draw.rect(self.screen, BLACK, rect, 1)
                if (show_ships and board.has_ship(x, y)) or (x, y) in board.hits:
                    pygame.draw.rect(self.screen, BLACK, rect)
                if (x, y) in board.hits:
                    draw_cross(self.screen, rect.inflate(-10, -10), WHITE)
                elif (x, y) in board.shots:
                    pygame.draw.rect(self.screen, BLACK, rect.inflate(-22, -22))

    def draw_preview(self):
        if self.hover is None or self.fleet_ready():
            return
        size = FLEET[len(self.player.ships)]
        cells = ship_cells(self.hover[0], self.hover[1], size, self.horizontal)
        ok = self.player.can_place(cells)
        for x, y in cells:
            if not inside(x, y):
                continue
            rect = cell_rect(LEFT, x, y)
            if ok:
                pygame.draw.rect(self.screen, BLACK, rect, 3)
            else:
                draw_cross(self.screen, rect.inflate(-10, -10), BLACK)

    def draw_game(self):
        if self.state == "placing":
            self.draw_board(LEFT, "Ваш флот", self.player, True)
            self.draw_board(RIGHT, "Поле противника", self.enemy, False)
            self.draw_preview()
            if self.fleet_ready():
                info = "Флот готов. Нажмите «Начать»"
            else:
                size = FLEET[len(self.player.ships)]
                info = f"Ставим корабль на {size} палуб. R — повернуть, ПКМ — убрать последний"
        else:
            self.draw_board(LEFT, "Ваше поле", self.player, True)
            self.draw_board(RIGHT, "Поле противника", self.enemy, self.state == "over")
            if self.state == "playing":
                whose = "ваш" if self.turn == "player" else "компьютера"
                info = f"Ход: {whose}. Выстрелов: {self.shots}"
            else:
                info = f"Игра окончена. Выстрелов: {self.shots}"

        if self.message:
            self.text(self.message, self.font, WIDTH // 2, 415)
        self.text(info, self.small, WIDTH // 2, 505)

    def draw_buttons(self):
        mouse = pygame.mouse.get_pos()
        for rect, label, action in self.buttons():
            on = self.enabled(action)
            hot = on and rect.collidepoint(mouse)
            background = BLACK if hot else WHITE
            color = WHITE if hot else (BLACK if on else GRAY)
            pygame.draw.rect(self.screen, background, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 2)
            self.text(label, self.font, rect.centerx, rect.centery, color)

    def draw(self):
        self.screen.fill(WHITE)
        if self.state == "menu":
            self.text("Морской бой", self.big, WIDTH // 2, 90)
            self.text("Выберите уровень сложности", self.font, WIDTH // 2, 130)
            self.text("Клавиши 1, 2, 3 или мышь. Esc — выход", self.small, WIDTH // 2, 420)
        else:
            self.text(f"Морской бой. Уровень: {LEVELS[self.level]}", self.big, WIDTH // 2, 25)
            self.draw_game()
        self.draw_buttons()
        pygame.display.flip()


    def run(self):
        while self.running:
            for event in pygame.event.get():
                self.handle_event(event)
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    Game().run()