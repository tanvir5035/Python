import pygame
import heapq
import random

# Constants
WIDTH, HEIGHT = 800, 600
GRID_SIZE = 20
CELL_SIZE = WIDTH // GRID_SIZE

# Colors
SKY_BLUE = (135, 206, 235)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)
BUTTON_COLOR = (50, 150, 50)
BUTTON_HOVER_COLOR = (100, 200, 100)

# Directions
DIRECTIONS = [(0, -1), (0, 1), (-1, 0), (1, 0)]

# Initialize pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("A* Snake Game")
clock = pygame.time.Clock()

class SnakeGame:
    def __init__(self):
        #self.grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.snake = [(5, 5)]  # Starting position
        self.direction = (0, 1)
        self.apple = self.generate_apple()
        self.running = True

    def generate_apple(self):
        while True:
            x, y = random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1)
            if (x, y) not in self.snake:
                return x, y

    def draw_snake(self):
        for x, y in self.snake:
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, GREEN, rect)

    def draw_apple(self):
        x, y = self.apple
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, RED, rect)
    def move_snake(self, path):
        if path:
            next_pos = path.pop(0)
            self.snake.insert(0, next_pos)
            if self.snake[0] == self.apple:
                self.apple = self.generate_apple()
            else:
                self.snake.pop()

    def astar(self, start, goal):
        open_set = []
        heapq.heappush(open_set, (0, start))
        came_from = {}
        g_score = {start: 0}
        f_score = {start: self.heuristic(start, goal)}

        while open_set:
            _, current = heapq.heappop(open_set)

            if current == goal:
                return self.reconstruct_path(came_from, current)

            for dx, dy in DIRECTIONS:
                neighbor = (current[0] + dx, current[1] + dy)
                if 0 <= neighbor[0] < GRID_SIZE and 0 <= neighbor[1] < GRID_SIZE and neighbor not in self.snake:
                    tentative_g_score = g_score[current] + 1
                    if tentative_g_score < g_score.get(neighbor, float('inf')):
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g_score
                        f_score[neighbor] = tentative_g_score + self.heuristic(neighbor, goal)
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
        return []

    def heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def reconstruct_path(self, came_from, current):
        path = []
        while current in came_from:
            path.append(current)
            current = came_from[current]
        path.reverse()
        return path

    def start_screen(self):
        screen.fill(SKY_BLUE)
        font = pygame.font.SysFont(None, 80)
        text = font.render("A* Snake Game", True, BLACK)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 4))

        # Button
        button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2, 200, 60)
        mouse_pos = pygame.mouse.get_pos()

        # Button hover effect
        if button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(screen, BUTTON_HOVER_COLOR, button_rect)
        else:
            pygame.draw.rect(screen, BUTTON_COLOR, button_rect)

        button_text = pygame.font.SysFont(None, 45).render("Start Game", True, WHITE)
        screen.blit(button_text, (button_rect.x + 20, button_rect.y + 10))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(event.pos):
                    self.running = True  # Start the game when clicked

        pygame.display.flip()
        clock.tick(30)

    def run(self):
        self.running = False
        while True:
            if self.running:
                screen.fill(SKY_BLUE)
                self.draw_snake()
                self.draw_apple()

                path = self.astar(self.snake[0], self.apple)
                self.move_snake(path)

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        return

                pygame.display.flip()
                clock.tick(10)
            else:
                self.start_screen()


# Run the game
game = SnakeGame()
game.run()
pygame.quit()