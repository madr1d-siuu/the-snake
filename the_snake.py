"""Игра «Изгиб Питона»."""

from random import choice

import pygame


SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ALL_CELLS = frozenset(
    (x, y)
    for x in range(0, SCREEN_WIDTH, GRID_SIZE)
    for y in range(0, SCREEN_HEIGHT, GRID_SIZE)
)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

DIRECTION_CHANGES = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

SPEED = 20
WINDOW_TITLE = 'Змейка'

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс объектов игрового поля."""

    def __init__(self, body_color=None):
        """Задать начальную позицию и цвет объекта."""
        self.position = CENTER_POSITION
        self.body_color = body_color

    def draw(self):
        """Нарисовать объект на игровом поле."""
        pass

    def _draw_cell(self, position):
        """Закрасить клетку цветом объекта и нарисовать рамку."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко, которое появляется в свободной клетке."""

    def __init__(self, occupied_positions=()):
        """Создать яблоко и выбрать для него начальную позицию."""
        super().__init__(APPLE_COLOR)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=()):
        """Выбрать случайную клетку вне тела змейки."""
        free_cells = ALL_CELLS.difference(occupied_positions)
        self.position = choice(tuple(free_cells)) if free_cells else None

    def draw(self):
        """Нарисовать яблоко, если для него нашлась клетка."""
        if self.position is not None:
            self._draw_cell(self.position)


class Snake(GameObject):
    """Змейка с головой в начале списка сегментов."""

    def __init__(self):
        """Создать змейку в начальном состоянии."""
        super().__init__(SNAKE_COLOR)
        self.reset()

    def reset(self):
        """Вернуть змейку в центр поля и восстановить начальные параметры."""
        self.position = CENTER_POSITION
        self.positions = [self.position]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Вернуть координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Применить поворот, выбранный игроком."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Переместить змейку на одну клетку с переходом через край поля."""
        x, y = self.get_head_position()
        dx, dy = self.direction

        self.position = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def grow(self):
        """Увеличить длину, вернув хвостовой сегмент текущего шага."""
        self.positions.append(self.last)
        self.length += 1
        self.last = None

    def draw(self):
        """Стереть прежнюю клетку хвоста и нарисовать новую голову."""
        if self.last is not None:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)

        self._draw_cell(self.get_head_position())


def handle_keys(game_object):
    """Обработать стрелки, Escape и закрытие окна."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                raise SystemExit

            direction = DIRECTION_CHANGES.get(
                (event.key, game_object.direction)
            )
            if direction is not None:
                game_object.next_direction = direction


def main():
    """Запустить игру и обновлять поле до выхода игрока."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    record = snake.length
    pygame.display.set_caption(f'{WINDOW_TITLE} | Рекорд: {record}')
    screen.fill(BOARD_BACKGROUND_COLOR)
    snake.draw()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()
        ate_apple = head == apple.position

        if ate_apple:
            snake.grow()
            if snake.length > record:
                record = snake.length
                pygame.display.set_caption(
                    f'{WINDOW_TITLE} | Рекорд: {record}'
                )

        restart = head in snake.positions[1:] or snake.length == len(ALL_CELLS)
        if restart:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        if ate_apple or restart:
            apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()