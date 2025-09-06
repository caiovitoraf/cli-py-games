import curses
import time
import sys
import random


BOARD_ROWS = 6
BOARD_COLS = 7
INFO_WIDTH = 25



GAME_WIN_HEIGHT = BOARD_ROWS + 3

GAME_WIN_WIDTH = BOARD_COLS * 4 + 2



REQUIRED_HEIGHT = 14
REQUIRED_WIDTH = GAME_WIN_WIDTH + INFO_WIDTH


PLAYER = 1
COMPUTER = 2
PLAYER_CHAR = '●'
COMPUTER_CHAR = '●'

def setup_colors():
    
    curses.start_color()
    curses.init_pair(1, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_WHITE, curses.COLOR_BLACK)

def draw_board_window(win, board, selector_col, current_player, game_over):
    
    win.attron(curses.color_pair(4))
    win.border()

    
    selector_line_y = 1
    win.addstr(selector_line_y, 1, ' ' * (GAME_WIN_WIDTH - 2))

    
    if not game_over and current_player == PLAYER:
        selector_char = PLAYER_CHAR
        selector_attr = curses.color_pair(PLAYER) | curses.A_BOLD
        win.addstr(selector_line_y, selector_col * 4 + 3, selector_char, selector_attr)

    
    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            piece = board[r][c]
            win.addstr(r + 2, c * 4 + 2, "[", curses.color_pair(4))
            
            if piece == 0:
                win.addstr(" ")
            else:
                char = PLAYER_CHAR if piece == PLAYER else COMPUTER_CHAR
                attr = curses.color_pair(piece) | curses.A_BOLD
                win.addstr(char, attr)

            win.addstr("]", curses.color_pair(4))

    win.attroff(curses.color_pair(4))
    win.noutrefresh()


def draw_info_windows(status_win, controls_win, turn, message=""):
    
    info_width = INFO_WIDTH - 2

    
    status_win.border()
    status_win.attron(curses.color_pair(3) | curses.A_BOLD)
    status_win.addstr(0, 2, " STATUS ")
    status_win.attroff(curses.color_pair(3) | curses.A_BOLD)

    
    if message:
        padded_message = message.ljust(info_width)
        status_win.addstr(2, 2, padded_message)
        
        status_win.addstr(3, 2, ' ' * info_width)
    else:
        turn_text = "Your Turn" if turn == PLAYER else "Computer's Turn"
        padded_turn_text = turn_text.ljust(info_width)
        status_win.addstr(2, 2, padded_turn_text)
        
        piece_text = "Piece: "
        status_win.addstr(3, 2, piece_text.ljust(info_width))
        status_win.addstr(3, 2, piece_text)
        status_win.addstr(PLAYER_CHAR, curses.color_pair(turn) | curses.A_BOLD)

    status_win.noutrefresh()

    
    controls_win.border()
    controls_win.attron(curses.color_pair(3) | curses.A_BOLD)
    controls_win.addstr(0, 2, " CONTROLS ")
    controls_win.attroff(curses.color_pair(3) | curses.A_BOLD)
    instructions = ["←/→ : Move", " ↓/Spc: Drop", "   q   : Quit"]
    for i, instruction in enumerate(instructions):
        controls_win.addstr(i + 2, 2, instruction)
    controls_win.noutrefresh()


def drop_piece_animation(win, board, col, player):
    
    char = PLAYER_CHAR
    attr = curses.color_pair(player) | curses.A_BOLD

    target_row = -1
    for r in range(BOARD_ROWS - 1, -1, -1):
        if board[r][col] == 0:
            target_row = r
            break

    if target_row == -1:
        return -1

    
    for r in range(target_row):
        win.addstr(r + 2, col * 4 + 3, char, attr)
        curses.doupdate()
        time.sleep(0.05)
        win.addstr(r + 2, col * 4 + 3, ' ')

    
    board[target_row][col] = player
    return target_row


def check_win(board, player):
    
    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            if c + 3 < BOARD_COLS and all(board[r][c + i] == player for i in range(4)):
                return True
            if r + 3 < BOARD_ROWS and all(board[r + i][c] == player for i in range(4)):
                return True
            if c + 3 < BOARD_COLS and r + 3 < BOARD_ROWS and all(board[r + i][c + i] == player for i in range(4)):
                return True
            if c - 3 >= 0 and r + 3 < BOARD_ROWS and all(board[r + i][c - i] == player for i in range(4)):
                return True
    return False


def check_draw(board):
    
    return all(board[0][c] != 0 for c in range(BOARD_COLS))


def computer_move(board):
    
    
    for c in range(BOARD_COLS):
        if is_valid_location(board, c):
            temp_board = [row[:] for row in board]
            drop_piece(temp_board, c, COMPUTER)
            if check_win(temp_board, COMPUTER):
                return c

    
    for c in range(BOARD_COLS):
        if is_valid_location(board, c):
            temp_board = [row[:] for row in board]
            drop_piece(temp_board, c, PLAYER)
            if check_win(temp_board, PLAYER):
                return c

    
    valid_cols = [c for c in range(BOARD_COLS) if is_valid_location(board, c)]
    return random.choice(valid_cols) if valid_cols else -1


def is_valid_location(board, col):
    
    return board[0][col] == 0


def drop_piece(board, col, piece):
    
    for r in range(BOARD_ROWS - 1, -1, -1):
        if board[r][col] == 0:
            board[r][col] = piece
            return


def main(stdscr):
    
    actual_height, actual_width = stdscr.getmaxyx()
    if actual_height < REQUIRED_HEIGHT or actual_width < REQUIRED_WIDTH:
        return "Terminal too small"

    curses.curs_set(0)
    setup_colors()
    stdscr.timeout(100)

    game_win = curses.newwin(GAME_WIN_HEIGHT, GAME_WIN_WIDTH, 1, 1)
    status_win = curses.newwin(6, INFO_WIDTH, 1, GAME_WIN_WIDTH + 2)
    controls_win = curses.newwin(6, INFO_WIDTH, 7, GAME_WIN_WIDTH + 2)

    board = [[0] * BOARD_COLS for _ in range(BOARD_ROWS)]
    current_player = PLAYER
    current_col = BOARD_COLS // 2
    game_over = False
    message = ""

    
    draw_info_windows(status_win, controls_win, current_player, message)
    draw_board_window(game_win, board, current_col, current_player, game_over)
    
    curses.doupdate()

    while True:
        
        
        draw_board_window(game_win, board, current_col, current_player, game_over)
        curses.doupdate()

        
        if game_over:
            key = stdscr.getch()
            if key in [ord('q'), ord('Q')]:
                break
            continue

        if current_player == COMPUTER:
            draw_info_windows(status_win, controls_win, current_player, message)
            curses.doupdate()
            time.sleep(0.5)
            col = computer_move(board)
            if col != -1:
                drop_piece_animation(game_win, board, col, current_player)
                if check_win(board, current_player):
                    message = "COMPUTER WINS!"
                    game_over = True
                elif check_draw(board):
                    message = "IT'S A DRAW!"
                    game_over = True
                else:
                    current_player = PLAYER
            draw_info_windows(status_win, controls_win, current_player, message)
            continue

        
        key = stdscr.getch()
        if key in [ord('q'), ord('Q')]:
            break

        action_taken = False
        if key == curses.KEY_LEFT:
            current_col = max(0, current_col - 1)
        elif key == curses.KEY_RIGHT:
            current_col = min(BOARD_COLS - 1, current_col + 1)
        elif key in [curses.KEY_DOWN, ord(' ')]:
            if is_valid_location(board, current_col):
                if message == "Column is full!": message = ""
                drop_piece_animation(game_win, board, current_col, current_player)
                if check_win(board, current_player):
                    message = "YOU WIN!"
                    game_over = True
                elif check_draw(board):
                    message = "IT'S A DRAW!"
                    game_over = True
                else:
                    current_player = COMPUTER
                action_taken = True
            else:
                message = "Column is full!"
                action_taken = True
        
        if action_taken:
            draw_info_windows(status_win, controls_win, current_player, message)


    return "Thanks for playing!"


if __name__ == "__main__":
    try:
        
        sys.stdout.write(f"\x1b[8;{REQUIRED_HEIGHT};{REQUIRED_WIDTH}t")
        sys.stdout.flush()
        time.sleep(0.1)
        
        message = curses.wrapper(main)
        print(message)

    except curses.error as e:
        print(f"Error: Could not run the game. Please ensure your terminal supports color and is large enough.")
        print(f"Curses error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

