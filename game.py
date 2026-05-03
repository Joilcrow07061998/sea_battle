import random

class BoardOutException(Exception):
    pass

class BoardUsedException(Exception):
    pass

class Dot:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

class Ship:
    def __init__(self, length, bow, direction):
        self.length = length
        self.bow = bow
        self.direction = direction
        self.lives = length

    def dots(self):
        dots_list = []
        x = self.bow.x
        y = self.bow.y
        for i in range(self.length):
            if self.direction == "horizontal":
                dots_list.append(Dot(x + i, y))
            else:
                dots_list.append(Dot(x, y + i))
        return dots_list

class Board:
    def __init__(self, size=6, hid=False):
        self.size = size
        self.hid = hid
        self.field = [['O'] * size for _ in range(size)]
        self.ships = []
        self.live_ships = 0

    def add_ship(self, ship):
        for dot in ship.dots():
            if not (0 <= dot.x < self.size and 0 <= dot.y < self.size):
                raise BoardOutException("Корабль выходит за пределы поля")

        for dot in ship.dots():
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    nx = dot.x + dx
                    ny = dot.y + dy
                    if 0 <= nx < self.size and 0 <= ny < self.size:
                        if self.field[ny][nx] == '■':
                            raise BoardUsedException("Корабли слишком близко")

        for dot in ship.dots():
            self.field[dot.y][dot.x] = '■'
        self.ships.append(ship)
        self.live_ships += 1

    def shot(self, x, y):
        if not (0 <= x < self.size and 0 <= y < self.size):
            raise BoardOutException("Выстрел за пределы поля")

        if self.field[y][x] in ('X', 'T'):
            raise BoardUsedException("Сюда уже стреляли")

        if self.field[y][x] == '■':
            self.field[y][x] = 'X'
            for ship in self.ships:
                for dot in ship.dots():
                    if dot.x == x and dot.y == y:
                        ship.lives -= 1
                        if ship.lives == 0:
                            self.live_ships -= 1
                            self.contour(ship)
                        return True
        else:
            self.field[y][x] = 'T'
            return False

    def contour(self, ship):
        for dot in ship.dots():
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    nx = dot.x + dx
                    ny = dot.y + dy
                    if 0 <= nx < self.size and 0 <= ny < self.size:
                        if self.field[ny][nx] == 'O':
                            self.field[ny][nx] = 'T'

    def print_board(self):
        print("   | " + " | ".join(str(i + 1) for i in range(self.size)) + " |")
        for i, row in enumerate(self.field):
            line = f"{i+1} | " + " | ".join(row) + " |"
            if self.hid:
                line = line.replace('■', 'O')
            print(line)

class Player:
    def __init__(self, board, enemy_board):
        self.board = board
        self.enemy_board = enemy_board

    def ask(self):
        raise NotImplementedError

    def move(self):
        while True:
            try:
                target = self.ask()
                result = self.enemy_board.shot(target.x, target.y)
                self.enemy_board.print_board()
                if result:
                    print("Попадание! Ещё ход.")
                    return True
                else:
                    print("Промах.")
                    return False
            except (BoardOutException, BoardUsedException) as e:
                print("Ошибка:", e)
                print("Повторите ввод.")

class User(Player):
    def ask(self):
        while True:
            try:
                x = int(input("Введите X (1-6): ")) - 1
                y = int(input("Введите Y (1-6): ")) - 1
                return Dot(x, y)
            except ValueError:
                print("Введите целые числа!")

class AI(Player):
    def __init__(self, board, enemy_board):
        super().__init__(board, enemy_board)
        self.used = set()  # чтобы AI не стрелял дважды в одну клетку

    def ask(self):
        while True:
            x = random.randint(0, self.enemy_board.size - 1)
            y = random.randint(0, self.enemy_board.size - 1)
            if (x, y) not in self.used:
                self.used.add((x, y))
                print(f"Компьютер стреляет в {x+1} {y+1}")
                return Dot(x, y)

class Game:
    def __init__(self, size=6):
        self.size = size
        self.user_board = self.random_board()
        self.ai_board = self.random_board()
        self.ai_board.hid = True
        self.user = User(self.user_board, self.ai_board)
        self.ai = AI(self.ai_board, self.user_board)

    def random_board(self):
        while True:
            board = Board(self.size)
            ship_lengths = [3, 2, 2, 1, 1, 1, 1]
            ok = True
            for length in ship_lengths:
                placed = False
                for _ in range(2000):
                    x = random.randint(0, self.size - 1)
                    y = random.randint(0, self.size - 1)
                    direction = random.choice(["horizontal", "vertical"])
                    ship = Ship(length, Dot(x, y), direction)
                    try:
                        board.add_ship(ship)
                        placed = True
                        break
                    except:
                        continue
                if not placed:
                    ok = False
                    break
            if ok:
                return board

    def greet(self):
        print("=" * 40)
        print("        МОРСКОЙ БОЙ")
        print("=" * 40)
        print("Правила:")
        print(" - Вводите координаты X и Y от 1 до 6")
        print(" - X - столбец, Y - строка")
        print(" - Попадание даёт дополнительный ход")
        print("=" * 40)

    def loop(self):
        turn = 0
        while True:
            if turn == 0:
                print("\nВаша доска:")
                self.user_board.print_board()
                print("\nДоска противника:")
                self.ai_board.print_board()
                print("\nВаш ход:")
                if self.user.move():
                    continue
                else:
                    turn = 1
            else:
                print("\nХод компьютера:")
                if self.ai.move():
                    print("\nВаша доска после хода компьютера:")
                    self.user_board.print_board()
                    continue
                else:
                    print("\nВаша доска после хода компьютера:")
                    self.user_board.print_board()
                    turn = 0

            if self.ai_board.live_ships == 0:
                print("\nПОЗДРАВЛЯЕМ! ВЫ ПОБЕДИЛИ!")
                break
            if self.user_board.live_ships == 0:
                print("\nКОМПЬЮТЕР ПОБЕДИЛ...")
                break

    def start(self):
        self.greet()
        self.loop()

if __name__ == "__main__":
    game = Game()
    game.start()