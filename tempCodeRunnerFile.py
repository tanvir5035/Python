

import random
import pygame
import time
from dot_connect import GameGrid, backgorund_color, player_one_color, player_two_color

# Placeholder for get_valid_moves
def get_valid_moves(grid_obj):
    moves = []
    for i in range(grid_obj.size):
        for j in range(grid_obj.size):
            if grid_obj.grid[i][j] == -1:
                moves.append((i, j))
    return moves

# Placeholder for minimax
def minimax(grid_obj, depth, alpha, beta, maximizing, player):
    # Dummy implementation: just return None and a random valid move
    valid_moves = get_valid_moves(grid_obj)
    if valid_moves:
        return 0, random.choice(valid_moves)
    return 0, None

# Placeholder for is_neighbour_same
def is_neighbour_same(x, y, grid):
    # Checks if any neighbor has the same value as grid[x][y]
    val = grid[x][y]
    size = len(grid)
    for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
        nx, ny = x+dx, y+dy
        if 0 <= nx < size and 0 <= ny < size:
            if grid[nx][ny] == val:
                return True
    return False

def find_ai_move(grid_obj):
    """Find the best move for the AI player using minimax with alpha-beta pruning"""
    # Get all valid moves
    valid_moves = get_valid_moves(grid_obj)
    if not valid_moves:
        return None

    # Determine search depth based on number of remaining moves
    # Use variable depth to balance performance and AI strength
    filled_dots = sum(
        1
        for i in range(grid_obj.size)
        for j in range(grid_obj.size)
        if grid_obj.grid[i][j] != -1
    )
    total_dots = grid_obj.size * grid_obj.size
    remaining_moves = total_dots - filled_dots

    # Adjust depth based on game progress
    if remaining_moves > 40:
        depth = 2  # Early game - shallow search
    elif remaining_moves > 20:
        depth = 3  # Mid game - medium search
    else:
        depth = 4  # End game - deeper search

    # For the first few moves or if there are too many possibilities,
    # use the heuristic approach for faster response
    if filled_dots < 8:
        # Use the existing heuristic approach for early game
        # First priority: Complete own boxes
        for i in range(grid_obj.size - 1):
            for j in range(grid_obj.size - 1):
                # Get the corners of a potential box
                corners = [(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)]

                # Count filled corners for AI (player 1)
                ai_corners = sum(1 for x, y in corners if grid_obj.grid[x][y] == 1)
                empty_corners = sum(1 for x, y in corners if grid_obj.grid[x][y] == -1)

                # If 3 corners are AI's and 1 is empty, complete the box
                if ai_corners == 3 and empty_corners == 1:
                    for x, y in corners:
                        if grid_obj.grid[x][y] == -1:
                            return (x, y)

        # Fall back to random valid move
        return random.choice(valid_moves)

    # Use minimax for more strategic play
    try:
        _, best_move = minimax(grid_obj, depth, float("-inf"), float("inf"), True, 1)

        if best_move:
            return best_move
        else:
            # If minimax fails to find a move, fall back to a random valid move
            return random.choice(valid_moves)
    except Exception as e:
        # If any error occurs during minimax, fall back to random move
        print(f"Minimax error: {e}")
        return random.choice(valid_moves)

def get_neighbours(x, y, grid_obj):
    """Get all neighboring positions to (x,y)"""
    neighbors = []
    if x > 0:
        neighbors.append((x - 1, y))
    if y > 0:
        neighbors.append((x, y - 1))
    if x < grid_obj.size - 1:
        neighbors.append((x + 1, y))
    if y < grid_obj.size - 1:
        neighbors.append((x, y + 1))
    return neighbors

def can_connect_to_ai_points(x, y, grid_obj):
    """Check if placing at (x,y) connects to AI dots"""
    neighbors = get_neighbours(x, y, grid_obj)

    # Check if any neighbor is an AI dot
    for nx, ny in neighbors:
        if grid_obj.grid[nx][ny] == 1:  # AI is player 1
            return True
    return False


def count_ai_connections(x, y, grid_obj):
    """Count how many AI dots this position would connect to"""
    neighbors = get_neighbours(x, y, grid_obj)

    # Count AI neighboring dots
    return sum(1 for nx, ny in neighbors if grid_obj.grid[nx][ny] == 1)


def is_valid_connection(x, y, grid_obj):
    """Check if placing at (x,y) creates a valid connection to any existing dot"""
    neighbors = get_neighbours(x, y, grid_obj)

    # Check if any neighbor is filled
    for nx, ny in neighbors:
        if grid_obj.grid[nx][ny] != -1:
            return True
    return False


def check_game_over(grid_obj):
    """Check if all dots have been filled"""
    for i in range(grid_obj.size):
        for j in range(grid_obj.size):
            if grid_obj.grid[i][j] == -1:
                return False
    return True


def is_dead_cell(x, y, player, grid_obj: GameGrid):
    # check if the cell is dead for the player as there is no nearby player cell or no empty cell
    neighbors = get_neighbours(x, y, grid_obj)
    vals = [grid_obj.grid[nx][ny] for nx, ny in neighbors]

    if any([v == player or v == -1 for v in vals]):
        return False
    
    return True
    


n = 10
grid = GameGrid(n)
screen_size = grid.get_screen_size()
screen = pygame.display.set_mode((screen_size - 30, screen_size + 50))
pygame.display.set_caption("Dot Connect")

# Run until the user asks to quit
running = True
player: int = 0  # 0 is human player, 1 is AI
ct = 0
prev_pos = None
ai_thinking = False
ai_move_time = 0
game_over = False
restart_button = pygame.Rect(screen_size // 2 - 60, screen_size - 25, 120, 30)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if (
            event.type == pygame.MOUSEBUTTONDOWN and player == 0
        ):  # Only process mouse events when it's human's turn
            x, y = pygame.mouse.get_pos()
            try:
                pos = x // 50, y // 50
                tgrid = grid.grid.copy()
                cell = grid.grid[pos[0]][pos[1]]
                d = is_dead_cell(pos[0], pos[1], player, grid)
                print(f"Cell: {cell}, Dead: {d}")
                if cell == -1 and not d:
                    if ct == 0:
                        grid.grid[pos[0]][pos[1]] = player
                        prev_pos = pos

                        if is_neighbour_same(pos[0], pos[1], grid.grid):
                            ct = 0
                            player = 1 - player
                            ai_thinking = True
                            ai_move_time = (
                                time.time() + 0.5
                            )  # Add a small delay before AI moves

                            # Check if game is over after human move
                            if check_game_over(grid):
                                game_over = True
                                ai_thinking = False
                        else:
                            ct = 1
                    else:
                        is_neighbour = (
                            abs(prev_pos[0] - pos[0]) == 1 and prev_pos[1] == pos[1]
                        ) or (abs(prev_pos[1] - pos[1]) == 1 and prev_pos[0] == pos[0])

                        if is_neighbour:
                            grid.grid[pos[0]][pos[1]] = player
                            ct = 0
                            player = 1 - player
                            ai_thinking = True
                            ai_move_time = (
                                time.time() + 0.5
                            )  # Add a small delay before AI moves

                            # Check if game is over after human move
                            if check_game_over(grid):
                                game_over = True
                                ai_thinking = False
            except IndexError:
                pass

        # Check if user clicked restart button when game is over
        if game_over and event.type == pygame.MOUSEBUTTONDOWN:
            x, y = pygame.mouse.get_pos()
            if restart_button.collidepoint(x, y):
                # Reset the game
                grid = GameGrid(n)
                player = 0
                ct = 0
                prev_pos = None
                ai_thinking = False
                game_over = False

    # AI player's turn
    if player == 1 and ai_thinking and time.time() > ai_move_time and not game_over:
        if ct == 0:
            ai_move = find_ai_move(grid)
            if ai_move:
                x, y = ai_move
                grid.grid[x][y] = player
                prev_pos = ai_move

                if is_neighbour_same(x, y, grid.grid):
                    ct = 0
                    player = 1 - player  # Switch back to human player
                    ai_thinking = False

                    # Check if game is over after AI move
                    if check_game_over(grid):
                        game_over = True
                else:
                    ct = 1
                    ai_thinking = True
                    ai_move_time = (
                        time.time() + 0.5
                    )  # Add a small delay before next AI move
        else:
            # Find a neighboring position to connect
            ai_move = None
            neighbors = []
            x, y = prev_pos

            # Check all potential neighbors
            possible_neighbors = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            for nx, ny in possible_neighbors:
                if (
                    0 <= nx < grid.size
                    and 0 <= ny < grid.size
                    and grid.grid[nx][ny] == -1
                ):
                    neighbors.append((nx, ny))

            if neighbors:
                ai_move = random.choice(neighbors)
                nx, ny = ai_move
                grid.grid[nx][ny] = player
                ct = 0
                player = 1 - player  # Switch back to human player

                # Check if game is over after AI move
                if check_game_over(grid):
                    game_over = True
            else:
                # No valid neighbors, need to switch back to human player
                ct = 0
                player = 1 - player  # Switch back to human player

            ai_thinking = False

    screen.fill(backgorund_color)
    grid.draw(screen)

    # show player turn and scores
    font = pygame.font.Font(None, 36)

    if game_over:
        # Draw game over message and winner
        if grid.player_one_score > grid.player_two_score:
            result_text = "Human Wins!"
            color = player_one_color
        elif grid.player_two_score > grid.player_one_score:
            result_text = "AI Wins!"
            color = player_two_color
        else:
            result_text = "It's a Tie!"
            color = (100, 100, 100)

        text = font.render(result_text, True, color)
        textRect = text.get_rect()
        textRect.center = (screen_size // 2, screen_size // 2)
        screen.blit(text, textRect)

        # Draw restart button
        pygame.draw.rect(screen, (200, 200, 200), restart_button)
        restart_text = font.render("Restart", True, (0, 0, 0))
        restart_rect = restart_text.get_rect()
        restart_rect.center = restart_button.center
        screen.blit(restart_text, restart_rect)
    else:
        text = font.render(
            "Human" if player == 0 else "AI Thinking...", True, (0, 0, 0)
        )
        textRect = text.get_rect()
        textRect.center = (screen_size // 2, screen_size - 20)
        screen.blit(text, textRect)

    # show score
    font = pygame.font.Font(None, 36)
    text = font.render(
        f"Human: {grid.player_one_score} | AI: {grid.player_two_score}",
        True,
        (0, 0, 0),
    )

    # show at bottom
    textRect = text.get_rect()
    textRect.center = (screen_size // 2, screen_size + 20)
    screen.blit(text, textRect)

    # Flip the display
    pygame.display.flip()