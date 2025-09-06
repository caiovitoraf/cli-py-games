import curses
import random
import time
import sys
import copy


BOARD_SIZE = 4
INFO_WIDTH = 25
CELL_WIDTH = 7
CELL_HEIGHT = 3

GAME_HEIGHT = BOARD_SIZE * CELL_HEIGHT + 2
GAME_WIDTH = BOARD_SIZE * CELL_WIDTH + 2

REQUIRED_HEIGHT = GAME_HEIGHT
REQUIRED_WIDTH = GAME_WIDTH + INFO_WIDTH

WIN_TILE = 2048

def setup_colors():
    
    curses.start_color()
    
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_YELLOW)
    curses.init_pair(3, curses.COLOR_BLACK, curses.COLOR_CYAN)
    curses.init_pair(4, curses.COLOR_BLACK, curses.COLOR_GREEN)
    curses.init_pair(5, curses.COLOR_BLACK, curses.COLOR_MAGENTA)
    curses.init_pair(6, curses.COLOR_BLACK, curses.COLOR_RED)
    curses.init_pair(7, curses.COLOR_WHITE, curses.COLOR_CYAN)
    curses.init_pair(8, curses.COLOR_WHITE, curses.COLOR_GREEN)
    curses.init_pair(9, curses.COLOR_WHITE, curses.COLOR_MAGENTA)
    curses.init_pair(10, curses.COLOR_WHITE, curses.COLOR_RED)
    curses.init_pair(11, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(12, curses.COLOR_YELLOW, curses.COLOR_BLACK)

def get_color_for_tile(tile_value):
    
    if tile_value == 2: return 1
    if tile_value == 4: return 2
    if tile_value == 8: return 3
    if tile_value == 16: return 4
    if tile_value == 32: return 5
    if tile_value == 64: return 6
    if tile_value == 128: return 7
    if tile_value == 256: return 8
    if tile_value == 512: return 9
    if tile_value == 1024: return 10
    return 11

def draw_board_window(win, board):
    
    win.clear()
    win.border()
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            tile = board[r][c]
            cell_y = r * CELL_HEIGHT + 1
            cell_x = c * CELL_WIDTH + 1
            
            if tile > 0:
                color_pair = get_color_for_tile(tile)
                attr = curses.color_pair(color_pair) | curses.A_BOLD
                
                
                for i in range(CELL_HEIGHT):
                    win.addstr(cell_y + i, cell_x, ' ' * CELL_WIDTH, attr)
                
                
                tile_str = str(tile)
                text_y = cell_y + CELL_HEIGHT // 2
                text_x = cell_x + (CELL_WIDTH - len(tile_str)) // 2
                win.addstr(text_y, text_x, tile_str, attr)
    win.noutrefresh()

def draw_info_windows(score_win, controls_win, score):
    
    
    score_win.clear()
    score_win.border()
    score_win.attron(curses.color_pair(12) | curses.A_BOLD)
    score_win.addstr(0, 2, " SCORE ")
    score_win.attroff(curses.color_pair(12) | curses.A_BOLD)
    score_win.addstr(2, 2, f"{score}")
    score_win.noutrefresh()

    
    controls_win.clear()
    controls_win.border()
    controls_win.attron(curses.color_pair(12) | curses.A_BOLD)
    controls_win.addstr(0, 2, " CONTROLS ")
    controls_win.attroff(curses.color_pair(12) | curses.A_BOLD)
    instructions = ["←/→/↑/↓ : Move", "    Q    : Quit", "    P   : Pause"]
    for i, instruction in enumerate(instructions):
        controls_win.addstr(i + 2, 2, instruction)
    controls_win.noutrefresh()

def init_board():
    
    board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
    add_new_tile(board)
    add_new_tile(board)
    return board

def add_new_tile(board):
    
    empty_cells = [(r, c) for r in range(BOARD_SIZE) for c in range(BOARD_SIZE) if board[r][c] == 0]
    if empty_cells:
        r, c = random.choice(empty_cells)
        board[r][c] = 2 if random.random() < 0.9 else 4

def handle_line(line):
    
    
    squashed = [val for val in line if val != 0]
    
    
    merged = []
    score_gain = 0
    skip = False
    for i in range(len(squashed)):
        if skip:
            skip = False
            continue
        if i + 1 < len(squashed) and squashed[i] == squashed[i + 1]:
            new_val = squashed[i] * 2
            merged.append(new_val)
            score_gain += new_val
            skip = True
        else:
            merged.append(squashed[i])
            
    
    new_line = merged + [0] * (BOARD_SIZE - len(merged))
    return new_line, score_gain

def move(board, direction):
    
    new_board = copy.deepcopy(board)
    score_gain = 0
    
    if direction in ['left', 'right']:
        for r in range(BOARD_SIZE):
            line = new_board[r]
            if direction == 'right': line.reverse()
            new_line, gain = handle_line(line)
            if direction == 'right': new_line.reverse()
            new_board[r] = new_line
            score_gain += gain
            
    elif direction in ['up', 'down']:
        for c in range(BOARD_SIZE):
            line = [new_board[r][c] for r in range(BOARD_SIZE)]
            if direction == 'down': line.reverse()
            new_line, gain = handle_line(line)
            if direction == 'down': new_line.reverse()
            for r in range(BOARD_SIZE):
                new_board[r][c] = new_line[r]
            score_gain += gain
            
    return new_board, score_gain

def is_game_over(board):
    
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] == 0: return False
            
            if r + 1 < BOARD_SIZE and board[r][c] == board[r+1][c]: return False
            if c + 1 < BOARD_SIZE and board[r][c] == board[r][c+1]: return False
    return True

def main(stdscr):
    
    actual_height, actual_width = stdscr.getmaxyx()
    if actual_height < REQUIRED_HEIGHT or actual_width < REQUIRED_WIDTH:
        return "Terminal too small"

    curses.curs_set(0)
    setup_colors()

    
    info_x = GAME_WIDTH
    game_win = curses.newwin(GAME_HEIGHT, GAME_WIDTH, 0, 0)
    score_win = curses.newwin(5, INFO_WIDTH, 0, info_x)
    controls_win = curses.newwin(5, INFO_WIDTH, 5, info_x)
    game_win.keypad(1)

    
    board = init_board()
    score = 0
    game_over_flag = False
    
    
    while True:
        draw_board_window(game_win, board)
        draw_info_windows(score_win, controls_win, score)
        curses.doupdate()

        if game_over_flag:
            msg_win = curses.newwin(3, 20, GAME_HEIGHT // 2 - 1, GAME_WIDTH // 2 - 10)
            msg_win.border()
            msg_win.addstr(1, 2, "GAME OVER!", curses.color_pair(12) | curses.A_BOLD)
            msg_win.getch()
            break

        key = game_win.getch()

        if key == ord('p'):
            
            pause_win = curses.newwin(3, 12, GAME_HEIGHT // 2 - 1, GAME_WIDTH // 2 - 6)
            pause_win.border()
            pause_win.addstr(1, 3, "PAUSED", curses.color_pair(12) | curses.A_BOLD)
            pause_win.refresh()
            while True:
                pause_key = pause_win.getch()
                if pause_key == ord('p'):
                    break
            
            continue

        if key in [ord('q'), ord('Q')]:
            break
        
        direction = None
        if key == curses.KEY_LEFT: direction = 'left'
        elif key == curses.KEY_RIGHT: direction = 'right'
        elif key == curses.KEY_UP: direction = 'up'
        elif key == curses.KEY_DOWN: direction = 'down'

        if direction:
            new_board, score_gain = move(board, direction)
            if new_board != board:
                board = new_board
                score += score_gain
                add_new_tile(board)
                if is_game_over(board):
                    game_over_flag = True
    return "Thanks for playing!"

if __name__ == "__main__":
    try:
        sys.stdout.write(f"\x1b[8;{REQUIRED_HEIGHT};{REQUIRED_WIDTH}t")
        sys.stdout.flush()
        time.sleep(0.1)
        
        message = curses.wrapper(main)
        print(message)
        
    except curses.error as e:
        print("Error running game with curses.")
        print(f"Reason: {e}")
        print(f"Please ensure your terminal is at least {REQUIRED_WIDTH}x{REQUIRED_HEIGHT} and supports color.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
