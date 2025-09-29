"""
Noughts and Crosses with variantions using minimax algorithms for AI mode
--------------------------------------------
Author: Jaden McSkimming - c3435694
Last modified: 5/05/2025
"""

import copy
import sys
import pygame
import numpy as np
import random
import constants as const
from constants import *

pygame.init()
screen = pygame.display.set_mode((const.width, const.height))
pygame.display.set_caption('Noughts and Crosses with AI')
screen.fill(BgColour)
squareSize = 140

#makes sure screen and board size fit different game modes
def apply_scaling(board_type):
    global squareSize, width, height, screen

    # Init to get full display size
    pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    info = pygame.display.Info()
    screen_width = info.current_w
    screen_height = info.current_h
    pygame.display.quit()

    # Reset properly
    pygame.display.init()

    # Padding
    usable_width = int(screen_width * 0.8)
    usable_height = int(screen_height * 0.8)

    if board_type == "pyramid":
        rows = 3
        max_columns = 5
        squareSize = min(usable_width // max_columns, usable_height // rows)
        width = squareSize * max_columns
        height = squareSize * rows + 100

    elif board_type == "classic":
        squareSize = min(usable_width // 3, usable_height // 3)
        width = height = squareSize * 3

    elif board_type == "5x5":
        squareSize = min(usable_width // 5, usable_height // 5)
        width = height = squareSize * 5

    elif board_type == "3d":
        layers = 3
        rows = columns = 3
        padding = 10
        squareSize = min(usable_width // columns, (usable_height - padding * 3) // (layers * rows))
        width = squareSize * columns
        height = (squareSize * rows + padding) * layers

    # apply new size
    screen = pygame.display.set_mode((width, height))


class Board:
    def __init__(self,rows, columns, board_type="classic"):
        self.rows = rows
        self.columns = columns
        self.squares = np.zeros((rows, columns))
        self.MarkSquare = 0

        #how many in a row to win
        if board_type == "classic":
            self.win_length = 3
        elif board_type == "5x5":
            self.win_length = 4
        elif board_type == "pyramid":
            self.win_length = 3
        self.board_type = board_type


        if board_type == "pyramid":
            self.squares = [
                [0 for _ in range(1)],
                [0 for _ in range(3)],
                [0 for _ in range(5)],
            ]
            self.rows = 3
            self.columns = 5
        elif board_type == "3d":
            self.win_length = 3
            self.layers = 3
            self.squares = [
                np.zeros((rows, columns)).tolist()
                for _ in range(self.layers)
            ]
            self.rows = rows
            self.columns = columns

    def get_x_offset(self, row):
        # centre the row on screen
        if self.board_type == "pyramid":
            row_width = len(self.squares[row])
            return (width - row_width * squareSize) // 2
        return 0

    def final_state(self, show=False):
        #check if win
        def draw_win_line(start_pos, end_pos, colour):
            pygame.draw.line(screen, colour, start_pos, end_pos, LineWidth)

        if self.board_type == "3d":
            for player in [1, 2]:
                # Across layers
                for r in range(3):
                    for c in range(3):
                        if all(self.squares[layer][r][c] == player for layer in range(3)):
                            return player

                # Inside each 2d layer
                for layer in range(3):
                    # Horizontal
                    for r in range(3):
                        if all(self.squares[layer][r][c] == player for c in range(3)):
                            return player
                    # Vertical
                    for c in range(3):
                        if all(self.squares[layer][r][c] == player for r in range(3)):
                            return player
                    # Diagonals
                    if all(self.squares[layer][i][i] == player for i in range(3)):
                        return player
                    if all(self.squares[layer][i][2 - i] == player for i in range(3)):
                        return player

                # Diagonals through 3D layers
                if all(self.squares[i][i][i] == player for i in range(3)):
                    return player
                if all(self.squares[i][i][2 - i] == player for i in range(3)):
                    return player
                if all(self.squares[i][2 - i][i] == player for i in range(3)):
                    return player
                if all(self.squares[i][2 - i][2 - i] == player for i in range(3)):
                    return player

            return 0  # no winner :(

        #   all pyramid diagonal checks
        if self.board_type == "pyramid":
            player_wins = {1: False, 2: False}
            pyramid_diagonals = [
                # straight down
                [(0, 0), (1, 1), (2, 2)],

                # left diagonal
                [(2, 0), (1, 0), (0, 0)],

                # right diagonal
                [(2, 4), (1, 2), (0, 0)],

                # base horizontal
                [(2, 0), (2, 1), (2, 2)],
                [(2, 1), (2, 2), (2, 3)],
                [(2, 2), (2, 3), (2, 4)],
            ]

            for player in [1, 2]:
                for diag in pyramid_diagonals:
                    try:
                        values = [self.squares[r][c] for r, c in diag]

                        if all(v == player for v in values):
                            if show:
                                coords = [
                                    (self.get_x_offset(r) + c * squareSize + squareSize // 2,
                                     r * squareSize + squareSize // 2)
                                    for r, c in diag
                                ]
                                draw_win_line(coords[0], coords[-1], circleColour if player == 2 else crossColour)
                            return player
                    except IndexError:
                        continue

            if player_wins[1] and not player_wins[2]:
                return 1
            elif player_wins[2] and not player_wins[1]:
                return 2
            elif player_wins[1] and player_wins[2]:
                return 3
            return 0  # No winner :(

        #check regular board for win
        for r in range(len(self.squares)):
            for c in range(len(self.squares[r])):
                player = self.squares[r][c]
                if player == 0:
                    continue

                # Horizontal
                if c + self.win_length <= len(self.squares[r]):
                    if all(self.squares[r][c + i] == player for i in range(self.win_length)):
                        if show:

                            x_offset = self.get_x_offset(r)
                            y = r * squareSize + squareSize // 2
                            x1 = x_offset + c * squareSize + squareSize // 2
                            x2 = x_offset + (c + self.win_length - 1) * squareSize + squareSize // 2
                            draw_win_line((x1, y), (x2, y), circleColour if player == 2 else crossColour)
                        return player

                # Vertical
                if r + self.win_length <= len(self.squares):
                    try:
                        if all(len(self.squares[r + i]) > c and self.squares[r + i][c] == player for i in
                               range(self.win_length)):
                            if show:

                                y1 = r * squareSize + squareSize // 2
                                y2 = (r + self.win_length - 1) * squareSize + squareSize // 2
                                x1 = self.get_x_offset(r) + c * squareSize + squareSize // 2
                                x2 = self.get_x_offset(r + self.win_length - 1) + c * squareSize + squareSize // 2
                                draw_win_line((x1, y1), (x2, y2), circleColour if player == 2 else crossColour)
                            return player
                    except IndexError:
                        pass

                # Diagonal Down-Right
                if r + self.win_length <= len(self.squares):
                    coords = []
                    valid = True
                    for i in range(self.win_length):
                        rr = r + i
                        cc = c + i
                        if cc >= len(self.squares[rr]) or self.squares[rr][cc] != player:
                            valid = False
                            break
                        if show:
                            x = self.get_x_offset(rr) + cc * squareSize + squareSize // 2
                            y = rr * squareSize + squareSize // 2
                            coords.append((x, y))
                    if valid:
                        if show:

                            draw_win_line(coords[0], coords[-1], circleColour if player == 2 else crossColour)
                        return player

                # Diagonal Up-Right
                if r - self.win_length + 1 >= 0:
                    coords = []
                    valid = True
                    for i in range(self.win_length):
                        rr = r - i
                        cc = c + i
                        if cc >= len(self.squares[rr]) or self.squares[rr][cc] != player:
                            valid = False
                            break
                        if show:
                            x = self.get_x_offset(rr) + cc * squareSize + squareSize // 2
                            y = rr * squareSize + squareSize // 2
                            coords.append((x, y))
                    if valid:
                        if show:

                            draw_win_line(coords[0], coords[-1], circleColour if player == 2 else crossColour)
                        return player

        return 0  # No winner :(



    def mark_square(self, row, col, player, layer=None):
        #mark sqaure with symbol
        if self.board_type == "3d":
            self.squares[layer][row][col] = player
        else:
            self.squares[row][col] = player
        self.MarkSquare += 1

    #is square empty
    def is_empty_square(self, row, col, player=None, layer=0):
        if self.board_type == "3d":
            return self.squares[layer][row][col] == 0
        else:
            try:
                return self.squares[row][col] == 0
            except IndexError:
                return False

        #return empty squares
    def get_empty_squares(self):
        if self.board_type == "3d":
            return [
                (r, c, l)
                for l in range(3)
                for r in range(3)
                for c in range(3)
                if self.squares[l][r][c] == 0
            ]
        elif self.board_type == "pyramid":
            return [
                (r, c)
                for r in range(len(self.squares))
                for c in range(len(self.squares[r]))
                if self.squares[r][c] == 0
            ]
        else:
            return [
                (r, c)
                for r in range(self.rows)
                for c in range(self.columns)
                if self.squares[r][c] == 0
            ]

    #check if board full
    def is_full(self):
            if self.board_type == "pyramid":
                total = sum(len(row) for row in self.squares)
                return self.MarkSquare == total
            elif self.board_type == "3d":
                return self.MarkSquare == self.rows * self.columns * self.layers
            else:
                return self.MarkSquare == self.rows * self.columns

    #check if board empty
    def is_empty(self):
        return self.MarkSquare == 0

class AI:
    def __init__(self, level=1, player=2):
        self.level = level #random or minimax
        self.player = player

    #pcik random empty square
    def rand(self, board):
        empty_squares = board.get_empty_squares()
        return random.choice(empty_squares)

    def score_for(self, winner):
        if winner == self.player:
            return 1 #good
        elif winner == 0:
            return 0 #bad
        else:
            return -1 #draw

    def eval(self, board):
        if board.is_full():
            return None #no more moves

        if self.level == 0:
            return self.rand(board) #pcik random if being dumb

        # try winning
        for move in board.get_empty_squares():
            temp = copy.deepcopy(board)
            if hasattr(board, 'board_type') and board.board_type == "3d":
                r, c, l = move
                temp.mark_square(r, c, self.player, layer=l)
            else:
                r, c = move
                temp.mark_square(r, c, self.player)
            if temp.final_state() == self.player:
                return move

        # try blocking
        opponent = 1 if self.player == 2 else 2
        for move in board.get_empty_squares():
            temp = copy.deepcopy(board)
            if hasattr(board, 'board_type') and board.board_type == "3d":
                r, c, l = move
                temp.mark_square(r, c, opponent, layer=l)
            else:
                r, c = move
                temp.mark_square(r, c, opponent)
            if temp.final_state() == opponent:
                return move

        maximizing = True  # try minmax
        depth = self.get_dynamic_depth(board)
        _, move = self.minmax(board, depth, float('-inf'), float('inf'), maximizing)
        return move

    def minmax(self, board, depth, alpha, beta, maximizing):
        #search for best move
        winner = board.final_state()
        if winner != 0 or board.is_full() or depth == 0:
            return self.score_for(winner), None #stop if too deep or game over

        best_move = None

        if maximizing:
            max_eval = float('-inf')
            for move in board.get_empty_squares():
                temp = copy.deepcopy(board)
                if hasattr(board, 'board_type') and board.board_type == "3d":
                    r, c, l = move
                    temp.mark_square(r, c, self.player, layer=l)
                else:
                    r, c = move
                    temp.mark_square(r, c, self.player)
                eval, _ = self.minmax(temp, depth - 1, alpha, beta, False)
                if eval > max_eval:
                    max_eval = eval
                    best_move = move
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break #stop if not worth checking
            return max_eval, best_move

        else:
            min_eval = float('inf')
            opponent = 1 if self.player == 2 else 2
            for move in board.get_empty_squares():
                temp = copy.deepcopy(board)
                if hasattr(board, 'board_type') and board.board_type == "3d":
                    r, c, l = move
                    temp.mark_square(r, c, opponent, layer=l)
                else:
                    r, c = move
                    temp.mark_square(r, c, opponent)
                eval, _ = self.minmax(temp, depth - 1, alpha, beta, True)
                if eval < min_eval:
                    min_eval = eval
                    best_move = move
                beta = min(beta, eval)
                if beta <= alpha:
                    break #stop if not worth checking
            return min_eval, best_move

    def get_dynamic_depth(self, board):
        #start shallow get deeper the more gets full
        total_cells = board.rows * board.columns
        empty = len(board.get_empty_squares())

        if total_cells <= 9:  # 3x3 Classic
            return 4 if empty > 4 else 6
        elif total_cells <= 25:  # 5x5
            if empty > 20:
                return 1
            elif empty > 12:
                return 2
            else:
                return 3
        else:  # 3D or anything larger
            return 1 # think small or it gets too slow


class Game:
    def __init__(self, rows, columns, board_type="classic"):
        self.rows = rows
        self.columns = columns
        self.board_type = board_type
        self.ai = AI()
        self.player = 1
        self.running = True
        self.mode = 'ai'
        if board_type != "pyramid":
            self.show_lines()
        self.board = Board(rows, columns, board_type)
        self.game_over = False

    def show_lines(self):
        if self.board_type == "3d":
            self.draw_3d_layout()
            return

        #vertical
        screen.fill(BgColour)
        for i in range(1, self.columns):
            pygame.draw.line(screen, LineColour, (i * squareSize, 0), (i * squareSize, height), LineWidth)
            #horizontal
        for i in range(1, self.rows):
            pygame.draw.line(screen, LineColour, (0, i * squareSize), (width, i * squareSize), LineWidth)

    def draw_pyramid_layout(self):
        screen.fill(BgColour)
        row_count = len(self.board.squares)

        #draw each row of pyramid
        for r in range(row_count):
            row_width = len(self.board.squares[r])
            x_offset = (width - row_width * squareSize) // 2

            for c in range(row_width):
                rect = pygame.Rect(
                    x_offset + c * squareSize,
                    r * squareSize,
                    squareSize,
                    squareSize
                )
                pygame.draw.rect(screen, LineColour, rect, LineWidth)

    def draw_3d_layout(self):
        screen.fill(BgColour)
        padding = 10

        #draw each layer of 3D
        for layer in range(3):
            offset_y = layer * (squareSize * 3 + padding)

            # Draw horizontal lines
            for i in range(1, 3):
                pygame.draw.line(screen, LineColour,
                                 (0, offset_y + i * squareSize),
                                 (width, offset_y + i * squareSize),
                                 LineWidth)

            # Draw vertical lines
            for i in range(1, 3):
                pygame.draw.line(screen, LineColour,
                                 (i * squareSize, offset_y),
                                 (i * squareSize, offset_y + 3 * squareSize),
                                 LineWidth)

            # Label boards
            font = pygame.font.SysFont(None, 30)
            text = font.render(f"board {layer}", True, (255, 255, 255))
            screen.blit(text, (10, offset_y + 5))

    def draw_fig(self, row, col, layer=None):
        if self.board_type == "3d" and layer is not None:
            padding = 10
            offset_y = layer * (squareSize * 3 + padding)
            center = (
                col * squareSize + squareSize // 2,
                offset_y + row * squareSize + squareSize // 2
            )
        elif self.board_type == "pyramid":
            row_width = len(self.board.squares[row])
            x_offset = (width - row_width * squareSize) // 2
            center = (x_offset + col * squareSize + squareSize // 2,
                      row * squareSize + squareSize // 2)
        else:
            center = (col * squareSize + squareSize // 2,
                      row * squareSize + squareSize // 2)

        #ddraw noughts and crosses
        if self.player == 1:
            pygame.draw.circle(screen, circleColour, center, radius, circleWidth)
        elif self.player == 2:
            pygame.draw.line(screen, crossColour,
                             (center[0] - radius, center[1] - radius),
                             (center[0] + radius, center[1] + radius),
                             crossWidth)
            pygame.draw.line(screen, crossColour,
                             (center[0] - radius, center[1] + radius),
                             (center[0] + radius, center[1] - radius),
                             crossWidth)

    def make_move(self, row, col, layer):
        if self.board_type == "3d":
            if self.board.squares[layer][row][col] != 0 or self.game_over:
                return # dont move if already taken or game over
            self.board.mark_square(row, col, self.player, layer)
            self.draw_fig(row, col, layer)

            for l in range(3):
                print(f"Layer {l}: {self.board.squares[l]}")
        else:
            if self.board.squares[row][col] != 0 or self.game_over:
                return
            self.board.mark_square(row, col, self.player)
            self.draw_fig(row, col)

            for row in self.board.squares:
                print(row)

        # switch players
        self.player = self.player % 2 + 1


    def is_over(self):
        # check if game finished
        winner = self.board.final_state(show=True)
        if winner != 0:
            self.game_over = True
            self.running = False
            return winner
        elif self.board.is_full():
            self.game_over = True
            self.running = False
            return -1  # draw
        return 0

    def reset(self):
        #restart game
        self.__init__(self.rows, self.columns, self.board_type)

    def change_mode(self):
        #switch between ai and pvp
        self.mode = 'pvp' if self.mode == 'ai' else 'ai'

    def get_center_offset(self):
        return (width - 3 * squareSize) // 2

    def draw_main_menu(self):
        screen.fill(BgColour)
        font = pygame.font.SysFont(None, 60)
        title = font.render("Noughts & Crosses", True, (255, 255, 255))
        screen.blit(title, (width // 2 - title.get_width() // 2, 80))

        button_font = pygame.font.SysFont(None, 40)

        buttons = [
            ("Classic 3x3", (width // 2 - 100, 180)),
            ("Pyramid", (width // 2 - 100, 250)),
            ("5x5", (width // 2 - 100, 320)),
            ("3D", (width // 2 - 100, 390)),
            ("Controls", (width // 2 - 100, 460)),
            ("Exit", (width // 2 - 100, 530))
        ]

        for i, (text, pos) in enumerate(buttons):
            color = (100, 100, 255) if text != "Exit" else (255, 100, 100)
            pygame.draw.rect(screen, color, (*pos, 200, 50))
            btn_text = button_font.render(text, True, (255, 255, 255) if text != "Exit" else (0, 0, 0))
            text_x = pos[0] + (200 - btn_text.get_width()) // 2
            text_y = pos[1] + (50 - btn_text.get_height()) // 2
            screen.blit(btn_text, (text_x, text_y))

        pygame.display.update()
        return buttons

    # game over screen with fancy translucent overlay that really was not needed
    def draw_gameOver_screen(self, result_text):
        overlay = pygame.Surface((width, height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        # Title
        font = pygame.font.SysFont("arial", 80, bold=True)
        shadow = font.render(result_text, True, (0, 0, 0))
        result = font.render(result_text, True, (255, 255, 255))

        center_x = width // 2
        title_y = 150
        screen.blit(shadow, (center_x - shadow.get_width() // 2 + 2, title_y + 2))
        screen.blit(result, (center_x - result.get_width() // 2, title_y))

        # Buttons
        button_font = pygame.font.SysFont(None, 40)
        button_texts = ["Return to Menu", "Exit"]
        buttons = []

        for i, text in enumerate(button_texts):
            btn_w, btn_h = 250, 60
            btn_x = center_x - btn_w // 2
            btn_y = title_y + 120 + i * 80

            # Draw button
            button_rect = pygame.Rect(btn_x, btn_y, btn_w, btn_h)
            pygame.draw.rect(screen, (255, 100, 100), button_rect)

            # centre text
            btn_text = button_font.render(text, True, (0, 0, 0))
            text_x = btn_x + (btn_w - btn_text.get_width()) // 2
            text_y = btn_y + (btn_h - btn_text.get_height()) // 2
            screen.blit(btn_text, (text_x, text_y))

            buttons.append((text, (btn_x, btn_y)))

        pygame.display.update()
        return buttons

    def draw_instructions_screen(self):
        screen.fill(BgColour)
        title_font = pygame.font.SysFont(None, 60)
        text_font = pygame.font.SysFont(None, 36)

        # Title
        title = title_font.render("Controls", True, (255, 255, 255))
        screen.blit(title, (width // 2 - title.get_width() // 2, 50))

        # Instructions
        instructions = [
            "LMB = Make move",
            "TAB = Toggle PvP / AI Mode",
            "0 = Set AI to Random",
            "1 = Set AI to Minimax",
            "R = Restart Game"
        ]

        for i, line in enumerate(instructions):
            txt = text_font.render(line, True, (200, 200, 200))
            screen.blit(txt, (width // 2 - txt.get_width() // 2, 140 + i * 40))

        # Return Button
        button_rect = pygame.Rect(width // 2 - 100, 450, 200, 50)
        pygame.draw.rect(screen, (100, 100, 255), button_rect)
        button_text = text_font.render("Back to Menu", True, (255, 255, 255))
        screen.blit(button_text, (
            button_rect.x + (200 - button_text.get_width()) // 2,
            button_rect.y + (50 - button_text.get_height()) // 2
        ))

        pygame.display.update()
        return button_rect





def main():
    import time
    game_state = "menu"
    board_type = "classic" #default board type
    grid_rows, grid_columns = 3, 3  # default dimensions
    current_ai_level = 1
    first_ai_move = True #flag for AI

    infoObject = pygame.display.Info()
    screen_width = infoObject.current_w
    screen_height = infoObject.current_h

    # Scale down to 80% of actual screen size
    global width, height
    width = int(screen_width * 0.8)
    height = int(screen_height * 0.8)


    pygame.display.set_mode((width, height))

    apply_scaling(board_type)
    game = Game(grid_rows, grid_columns, board_type)

        #set win condtions
    if board_type == "classic":
        game.board.win_length = 3
    elif board_type == "5x5":
        game.board.win_length = 4

    if board_type == "pyramid":
        game.draw_pyramid_layout()
    else:
        game.show_lines()

    board = game.board
    ai = game.ai
    result_text = ""
    buttons = []
    instruction_button = None

    while True:
        #bring up main menu
        if game_state == "menu":
            buttons = game.draw_main_menu()
            game_state = "menu_waiting"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            #for closing instructions page
            if game_state == "instructions" and event.type == pygame.MOUSEBUTTONDOWN:
                if instruction_button and instruction_button.collidepoint(event.pos):
                    game_state = "menu"

            if game_state == "game_over" and event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                for i, (_, (bx, by)) in enumerate(buttons):
                    if bx <= x <= bx + 200 and by <= y <= by + 50:
                        if i == 0:  # Return to menu
                            game_state = "menu"
                            board_type = "classic"
                            apply_scaling(board_type)
                            game = Game(grid_rows, grid_columns, board_type)
                            game.ai.level = current_ai_level
                            first_ai_move = True

                            if board_type == "classic":
                                game.board.win_length = 3
                            elif board_type == "5x5":
                                game.board.win_length = 4

                            elif board_type == "pyramid":
                                game.board.win_length = 3
                                game.draw_pyramid_layout()
                            else:
                                game.show_lines()


                            board = game.board
                            ai = game.ai
                            buttons = game.draw_main_menu()
                        elif i == 1: #exit
                            pygame.quit()
                            sys.exit()

            elif game_state == "awaiting_click" and event.type == pygame.MOUSEBUTTONDOWN:
                #wait for any click to go to game over page
                game_state = "game_over"
                buttons = game.draw_gameOver_screen(result_text)

            #key settings
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    game.change_mode()
                elif event.key == pygame.K_r:
                    game.reset()
                    board = game.board
                    ai = game.ai
                    first_ai_move = True
                    if game.board_type == "pyramid":
                        game.draw_pyramid_layout()
                    else:
                        game.show_lines()
                    game_state = "game"
                elif event.key == pygame.K_0:
                    ai.level = 0
                    print("✅ AI level set to 0 (random)")
                elif event.key == pygame.K_1:
                    ai.level = 1
                    print("✅ AI level set to 1 (minimax)")

            #buttons actually do something when you click them
            if game_state == "menu_waiting" and event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                for i, (_, (bx, by)) in enumerate(buttons):
                    if bx <= x <= bx + 200 and by <= y <= by + 50:
                        if i == 0:
                            board_type = "classic"
                            grid_rows, grid_columns = 3, 3
                        elif i == 1:
                            board_type = "pyramid"
                            grid_rows, grid_columns = 3, 5
                        elif i == 2:
                            board_type = "5x5"
                            grid_rows, grid_columns = 5, 5
                        elif i == 3:
                            board_type = "3d"
                            grid_rows, grid_columns = 3, 3
                        elif i == 4:
                            game_state = "instructions"
                            instruction_button = game.draw_instructions_screen()
                            continue
                        elif i == 5:
                            pygame.quit()
                            sys.exit()

                        #reset board
                        apply_scaling(board_type)
                        game = Game(grid_rows, grid_columns, board_type)

                        if board_type == "classic":
                            game.board.win_length = 3
                        elif board_type == "5x5":
                            game.board.win_length = 4

                        if board_type == "pyramid":
                            game.draw_pyramid_layout()
                        else:
                            game.show_lines()

                        board = game.board
                        ai = game.ai
                        game_state = "game"

           #player moves
            elif game_state == "game" and event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos

                if board_type == "3d":
                    for layer in range(3):
                        offset_y = layer * (height // 3) + 20
                        for r in range(3):
                            for c in range(3):
                                rect = pygame.Rect(c * squareSize, offset_y + r * squareSize, squareSize, squareSize)
                                if rect.collidepoint(x, y):
                                    if board.is_empty_square(r, c, layer=layer):
                                        game.make_move(r, c, layer)
                                        winner = game.is_over()
                                        if winner != 0:
                                            result_text = "Draw!" if winner == -1 else (
                                                "O Wins!" if winner == 1 else "X Wins!")
                                            game_state = "awaiting_click"
                                        pygame.display.update()
                                        break
                    continue

                if board_type == "pyramid":
                    for r in range(len(board.squares)):
                        row_width = len(board.squares[r])
                        x_offset = (width - row_width * squareSize) // 2
                        for c in range(row_width):
                            rect = pygame.Rect(x_offset + c * squareSize, r * squareSize, squareSize, squareSize)
                            if rect.collidepoint(x, y):
                                print(f"Clicked on row {r}, col {c}")
                                if board_type == "3d" and layer is not None:
                                    game.make_move(r, c, layer)
                                else:
                                    game.make_move(r, c, None)
                                winner = game.is_over()  # handles draw properly too
                                if winner != 0:
                                    result_text = "Draw!" if winner == -1 else ("O Wins!" if winner == 1 else "X Wins!")
                                    game_state = "awaiting_click"
                                pygame.display.update()
                                winner = game.is_over()
                                if winner != 0:
                                    result_text = "Draw!" if winner == -1 else ("O Wins!" if winner == 1 else "X Wins!")
                                    game_state = "awaiting_click"
                else:
                    row = y // squareSize
                    col = x // squareSize
                    if board.is_empty_square(row, col, player=2):
                        game.make_move(row, col, game)
                        winner = game.is_over()
                        if winner != 0:
                            result_text = "Draw!" if winner == -1 else ("O Wins!" if winner == 1 else "X Wins!")
                            game_state = "awaiting_click"
        #AI turn
        if game_state == "game" and game.running:
            if game.mode == 'ai' and game.player == ai.player:
                if first_ai_move:
                    start = time.time()
                    move = ai.eval(board)
                    end = time.time()
                    print(f"⏱ First AI move time for {board.board_type} mode: {end - start:.4f} seconds")
                    first_ai_move = False
                else:
                    move = ai.eval(board)

                if move is not None:
                    if board.board_type == "3d":
                        row, column, layer = move
                        game.make_move(row, column, layer)
                    else:
                        row, column = move
                        game.make_move(row, column, None)


                    #check for win or draw
                    winner = game.board.final_state(show=True)
                    if winner == 1:
                        result_text = "O Wins!"
                        game_state = "awaiting_click"
                    elif winner == 2:
                        result_text = "X Wins!"
                        game_state = "awaiting_click"
                    elif board.is_full():
                        result_text = "Draw!"
                        game_state = "awaiting_click"
                    pygame.display.update()



        pygame.display.update()

main()
