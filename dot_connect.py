import pygame
import random
import time

pygame.init()

backgorund_color = (255, 255, 255)
dot_color = (0, 18, 25)
player_one_color = (10, 147, 150) # human 
player_two_color = (174, 32, 18) # ai

spacing = 25


class GameGrid:
    def __init__(self, size):
        self.size = size
        self.grid = [[-1 for i in range(size)] for j in range(size)]

        self.player_one_score = 0
        self.player_two_score = 0

    def draw(self, screen):
        for i in range(self.size):
            for j in range(self.size):
                if self.grid[i][j] == -1:
                    pygame.draw.circle(
                        screen, (0, 0, 0), (i * 50 + spacing, j * 50 + spacing), 5
                    )
                elif self.grid[i][j] == -2:
                    # dead cell
                    pygame.draw.circle(
                        screen, (255, 0, 0), (i * 50 + spacing, j * 50 + spacing), 5
                    )

                else:
                    pygame.draw.circle(
                        screen,
                        (
                            player_one_color
                            if self.grid[i][j] == 1
                            else player_two_color
                        ),
                        (i * 50 + spacing, j * 50 + spacing),
                        5,
                    )

                cell = self.grid[i][j]
                next_cell = self.grid[i + 1][j] if i + 1 < self.size else -1
                next_row_cell = self.grid[i][j + 1] if j + 1 < self.size else -1

                prev_cell = self.grid[i - 1][j] if i - 1 >= 0 else -1
                prev_row_cell = self.grid[i][j - 1] if j - 1 >= 0 else -1

                if next_cell != -1:
                    if cell != -1 and next_cell != -1 and cell == next_cell:
                        pygame.draw.line(
                            screen,
                            (player_one_color if cell == 1 else player_two_color),
                            (i * 50 + spacing, j * 50 + spacing),
                            ((i + 1) * 50 + spacing, j * 50 + spacing),
                            2,
                        )

                if prev_cell != -1:
                    if cell != -1 and prev_cell != -1 and cell == prev_cell:
                        pygame.draw.line(
                            screen,
                            (player_one_color if cell == 1 else player_two_color),
                            (i * 50 + spacing, j * 50 + spacing),
                            ((i - 1) * 50 + spacing, j * 50 + spacing),
                            2,
                        )

                if next_row_cell != -1:
                    if cell != -1 and next_row_cell != -1 and cell == next_row_cell:
                        pygame.draw.line(
                            screen,
                            (player_one_color if cell == 1 else player_two_color),
                            (i * 50 + spacing, j * 50 + spacing),
                            (i * 50 + spacing, (j + 1) * 50 + spacing),
                            2,
                        )

                if prev_row_cell != -1:
                    if cell != -1 and prev_row_cell != -1 and cell == prev_row_cell:
                        pygame.draw.line(
                            screen,
                            (player_one_color if cell == 1 else player_two_color),
                            (i * 50 + spacing, j * 50 + spacing),
                            (i * 50 + spacing, (j - 1) * 50 + spacing),
                            2,
                        )

        # fill the boxes
        sc1 = 0
        sc2 = 0
        for i in range(self.size - 1):
            for j in range(self.size - 1):
                if (
                    self.grid[i][j] != -1
                    and self.grid[i + 1][j] != -1
                    and self.grid[i][j + 1] != -1
                    and self.grid[i + 1][j + 1] != -1
                ):
                    offset = 6
                    is_box_filled = (
                        self.grid[i][j]
                        == self.grid[i + 1][j]
                        == self.grid[i][j + 1]
                        == self.grid[i + 1][j + 1]
                    )
                    if is_box_filled:
                        pygame.draw.rect(
                            screen,
                            (
                                player_one_color
                                if self.grid[i][j] == 1
                                else player_two_color
                            ),
                            (
                                i * 50 + spacing + offset,
                                j * 50 + spacing + offset,
                                50 - offset * 2,
                                50 - offset * 2,
                            ),
                        )

                        if self.grid[i][j] == 0:
                            sc1 += 1
                        else:
                            sc2 += 1

        self.player_one_score = sc1
        self.player_two_score = sc2

    def get_screen_size(self):
        return self.size * 50 + spacing * 2


def is_neighbour_same(x, y, grid):
    next_cell = grid[x + 1][y] if x + 1 < len(grid) else -1
    next_row_cell = grid[x][y + 1] if y + 1 < len(grid) else -1
    prev_cell = grid[x - 1][y] if x - 1 >= 0 else -1
    prev_row_cell = grid[x][y - 1] if y - 1 >= 0 else -1

    return (
        (next_cell != -1 and grid[x][y] == next_cell)
        or (prev_cell != -1 and grid[x][y] == prev_cell)
        or (next_row_cell != -1 and grid[x][y] == next_row_cell)
        or (prev_row_cell != -1 and grid[x][y] == prev_row_cell)
    )


def copy_grid(grid_obj):
    new_grid = GameGrid(grid_obj.size)
    for i in range(grid_obj.size):
        for j in range(grid_obj.size):
            new_grid.grid[i][j] = grid_obj.grid[i][j]
    new_grid.player_one_score = grid_obj.player_one_score
    new_grid.player_two_score = grid_obj.player_two_score
    return new_grid


def get_valid_moves(grid_obj):
    valid_moves = []
    for i in range(grid_obj.size):
        for j in range(grid_obj.size):
            if grid_obj.grid[i][j] == -1:
                valid_moves.append((i, j))
    return valid_moves


def check_box_completion(grid_obj, x, y, player):
    boxes_completed = 0
    grid = grid_obj.grid
    size = grid_obj.size

    # Check all potential boxes that could be formed with this dot
    # A dot can be part of up to 4 boxes (if it's in the middle of the grid)

    # Check if this dot completes a box to the upper left
    if x > 0 and y > 0:
        if (
            grid[x - 1][y] == player
            and grid[x][y - 1] == player
            and grid[x - 1][y - 1] == player
        ):
            boxes_completed += 1

    # Check if this dot completes a box to the upper right
    if x < size - 1 and y > 0:
        if (
            grid[x + 1][y] == player
            and grid[x][y - 1] == player
            and grid[x + 1][y - 1] == player
        ):
            boxes_completed += 1

    # Check if this dot completes a box to the lower left
    if x > 0 and y < size - 1:
        if (
            grid[x - 1][y] == player
            and grid[x][y + 1] == player
            and grid[x - 1][y + 1] == player
        ):
            boxes_completed += 1

    # Check if this dot completes a box to the lower right
    if x < size - 1 and y < size - 1:
        if (
            grid[x + 1][y] == player
            and grid[x][y + 1] == player
            and grid[x + 1][y + 1] == player
        ):
            boxes_completed += 1

    return boxes_completed


def evaluate_board(grid_obj):
    # Score difference (AI - human)
    score_diff = grid_obj.player_two_score - grid_obj.player_one_score

    # Add evaluation for potential boxes
    potential_value = 0
    for i in range(grid_obj.size - 1):
        for j in range(grid_obj.size - 1):
            corners = [(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)]

            # Count filled corners for AI and human
            ai_corners = sum(1 for x, y in corners if grid_obj.grid[x][y] == 1)
            human_corners = sum(1 for x, y in corners if grid_obj.grid[x][y] == 0)
            empty_corners = sum(1 for x, y in corners if grid_obj.grid[x][y] == -1)

            # Potential boxes for AI
            if human_corners == 0:
                if ai_corners == 3 and empty_corners == 1:
                    potential_value += 0.75  # Almost a box
                elif ai_corners == 2 and empty_corners == 2:
                    potential_value += 0.3  # Developing box

            # Potential boxes for human (negative value)
            if ai_corners == 0:
                if human_corners == 3 and empty_corners == 1:
                    potential_value -= 0.75  # Almost a human box
                elif human_corners == 2 and empty_corners == 2:
                    potential_value -= 0.3  # Developing human box

    return score_diff * 10 + potential_value  # Weight score difference higher


def make_move(grid_obj, x, y, player):
    grid_copy = copy_grid(grid_obj)
    grid_copy.grid[x][y] = player

    # Check if this move completes any boxes
    boxes_completed = check_box_completion(grid_copy, x, y, player)

    # Update scores based on boxes completed
    if player == 0:  # Human
        grid_copy.player_one_score += boxes_completed
    else:  # AI
        grid_copy.player_two_score += boxes_completed

    return grid_copy, boxes_completed > 0


def minimax(grid_obj, depth, alpha, beta, maximizing_player, current_player):
    if depth == 0 or check_game_over(grid_obj):
        return evaluate_board(grid_obj), None

    valid_moves = get_valid_moves(grid_obj)
    if not valid_moves:
        return evaluate_board(grid_obj), None

    best_move = None

    if maximizing_player:  # AI's turn (player 1)
        max_eval = float("-inf")
        for move in valid_moves:
            x, y = move

            # Make move and check if it completes a box
            new_grid, made_box = make_move(grid_obj, x, y, current_player)

            # If a box was made, same player goes again (with maximizing still true)
            if made_box:
                eval_score, _ = minimax(
                    new_grid, depth - 1, alpha, beta, maximizing_player, current_player
                )
            else:
                # Switch players
                eval_score, _ = minimax(
                    new_grid,
                    depth - 1,
                    alpha,
                    beta,
                    not maximizing_player,
                    1 - current_player,
                )

            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move

            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break  # Beta cutoff

        return max_eval, best_move

    else:  # Human's turn (player 0)
        min_eval = float("inf")
        for move in valid_moves:
            x, y = move

            # Make move and check if it completes a box
            new_grid, made_box = make_move(grid_obj, x, y, current_player)

            # If a box was made, same player goes again (with maximizing still false)
            if made_box:
                eval_score, _ = minimax(
                    new_grid, depth - 1, alpha, beta, maximizing_player, current_player
                )
            else:
                # Switch players
                eval_score, _ = minimax(
                    new_grid,
                    depth - 1,
                    alpha,
                    beta,
                    not maximizing_player,
                    1 - current_player,
                )

            if eval_score < min_eval:
                min_eval = eval_score
                best_move = move

            beta = min(beta, eval_score)
            if beta <= alpha:
                break  # Alpha cutoff

        return min_eval, best_move


def find_ai_move(grid_obj):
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
    neighbors = get_neighbours(x, y, grid_obj)

    # Check if any neighbor is an AI dot
    for nx, ny in neighbors:
        if grid_obj.grid[nx][ny] == 1:  # AI is player 1
            return True
    return False


def count_ai_connections(x, y, grid_obj):
    neighbors = get_neighbours(x, y, grid_obj)

    # Count AI neighboring dots
    return sum(1 for nx, ny in neighbors if grid_obj.grid[nx][ny] == 1)


def is_valid_connection(x, y, grid_obj):
    neighbors = get_neighbours(x, y, grid_obj)

    # Check if any neighbor is filled
    for nx, ny in neighbors:
        if grid_obj.grid[nx][ny] != -1:
            return True
    return False


def check_game_over(grid_obj):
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
