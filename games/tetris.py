import curses
import random
import sys
import time
import copy

GAME_HEIGHT = 26
GAME_WIDTH = 10
INFO_WIDTH = 30
REQUIRED_HEIGHT = 28
REQUIRED_WIDTH = (GAME_WIDTH * 2 + 2) + INFO_WIDTH

INITIAL_SPEED_MS = 500
SCORE_MILESTONE = 500
SPEED_INCREMENT_MS = 25
MIN_SPEED_MS = 50

def draw_piece(win, piece, is_ghost=False):
    shape = piece['shape'][piece['rotation']]
    char = '[]'
    
    if is_ghost:
        attr = curses.color_pair(piece['color']) | curses.A_DIM
    else:
        attr = curses.color_pair(piece['color']) | curses.A_BOLD

    for i, row in enumerate(shape):
        for j, cell in enumerate(row):
            if cell:
                win.addstr(piece['y'] + i + 1, (piece['x'] + j) * 2 + 1, char, attr)

def erase_piece(win, piece):
    shape = piece['shape'][piece['rotation']]
    for i, row in enumerate(shape):
        for j, cell in enumerate(row):
            if cell:
                win.addstr(piece['y'] + i + 1, (piece['x'] + j) * 2 + 1, '  ')

def draw_board(win, board):
    win.clear()
    win.border()
    for i, row in enumerate(board):
        for j, cell in enumerate(row):
            if cell > 0:
                win.addstr(i + 1, j * 2 + 1, '[]', curses.color_pair(cell) | curses.A_BOLD)
    win.noutrefresh()

def draw_score_window(win, score, level):
    win.clear()
    win.border()
    win.attron(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(0, 2, " STATS ")
    win.attroff(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(2, 2, f"Score: {score}")
    win.addstr(3, 2, f"Level: {level}")
    win.noutrefresh()

def draw_piece_preview_window(win, piece, title):
    win.clear()
    win.border()
    win.attron(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(0, 2, f" {title} ")
    win.attroff(curses.color_pair(10) | curses.A_BOLD)
    if piece:
        shape = piece['shape'][0]
        start_y = (win.getmaxyx()[0] - len(shape)) // 2
        start_x = (win.getmaxyx()[1] - len(shape[0]) * 2) // 2
        for i, row in enumerate(shape):
            for j, cell in enumerate(row):
                if cell:
                    win.addstr(start_y + i, start_x + (j * 2), '[]', curses.color_pair(piece['color']) | curses.A_BOLD)
    win.noutrefresh()

def draw_instructions_window(win):
    win.clear()
    win.border()
    win.attron(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(0, 2, " CONTROLS ")
    win.attroff(curses.color_pair(10) | curses.A_BOLD)
    instructions = [
        "←/→ : Move", "  ↑   : Rotate", "  ↓   : Soft Drop",
        "Space : Hard Drop", "  c   : Hold", "  p   : Pause", "  q   : Quit"
    ]
    for i, instruction in enumerate(instructions):
        win.addstr(i + 2, 2, instruction)
    win.refresh()

def is_valid_position(board, piece):
    shape = piece['shape'][piece['rotation']]
    for i, row in enumerate(shape):
        for j, cell in enumerate(row):
            if cell:
                y, x = piece['y'] + i, piece['x'] + j
                if not (0 <= y < GAME_HEIGHT and 0 <= x < GAME_WIDTH and board[y][x] == 0):
                    return False
    return True

def main(stdscr):
    actual_height, actual_width = stdscr.getmaxyx()
    if actual_height < REQUIRED_HEIGHT or actual_width < REQUIRED_WIDTH:
        return -1, "Terminal too small"

    curses.start_color()
    curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_BLUE, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(6, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(7, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(10, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.curs_set(0)
    
    game_win_w, game_win_h = GAME_WIDTH * 2 + 2, GAME_HEIGHT + 2
    info_x = game_win_w
    
    game_win = curses.newwin(game_win_h, game_win_w, 0, 0)
    score_win = curses.newwin(5, INFO_WIDTH, 0, info_x)
    next_piece_win = curses.newwin(7, INFO_WIDTH, 5, info_x)
    hold_piece_win = curses.newwin(7, INFO_WIDTH, 12, info_x)
    instructions_win = curses.newwin(9, INFO_WIDTH, 19, info_x)
    
    game_win.keypad(1)
    game_win.timeout(INITIAL_SPEED_MS)

    shapes = [
        {'rotations': [[[1, 1, 1, 1]], [[1], [1], [1], [1]]], 'color': 1},
        {'rotations': [[[1, 1], [1, 1]]], 'color': 2},
        {'rotations': [[[0, 1, 0], [1, 1, 1]], [[1, 0], [1, 1], [1, 0]], [[1, 1, 1], [0, 1, 0]], [[0, 1], [1, 1], [0, 1]]], 'color': 3},
        {'rotations': [[[1, 0, 0], [1, 1, 1]], [[1, 1], [1, 0], [1, 0]], [[1, 1, 1], [0, 0, 1]], [[0, 1], [0, 1], [1, 1]]], 'color': 4},
        {'rotations': [[[0, 0, 1], [1, 1, 1]], [[1, 0], [1, 0], [1, 1]], [[1, 1, 1], [1, 0, 0]], [[1, 1], [0, 1], [0, 1]]], 'color': 5},
        {'rotations': [[[0, 1, 1], [1, 1, 0]], [[1, 0], [1, 1], [0, 1]]], 'color': 6},
        {'rotations': [[[1, 1, 0], [0, 1, 1]], [[0, 1], [1, 1], [1, 0]]], 'color': 7}
    ]
    
    def new_piece():
        piece_data = random.choice(shapes)
        return {
            'shape': piece_data['rotations'], 'rotation': 0, 'color': piece_data['color'],
            'x': GAME_WIDTH // 2 - len(piece_data['rotations'][0][0]) // 2, 'y': 0
        }

    board = [[0] * GAME_WIDTH for _ in range(GAME_HEIGHT)]
    score, level = 0, 0
    game_over = False
    current_piece, next_piece, held_piece = new_piece(), new_piece(), None
    can_hold, paused = True, False
    
    draw_instructions_window(instructions_win)
    draw_board(game_win, board)
    draw_score_window(score_win, score, level)
    draw_piece_preview_window(next_piece_win, next_piece, "NEXT")
    draw_piece_preview_window(hold_piece_win, held_piece, "HOLD")
    
    last_piece = copy.deepcopy(current_piece)

    while not game_over:
        key = game_win.getch()

        if key in [ord('q'), ord('Q')]:
            break

        if key == ord('p'):
            paused = not paused
        if paused:
            pause_win = curses.newwin(3, 12, game_win_h // 2 - 1, game_win_w // 2 - 6)
            pause_win.border()
            pause_win.addstr(1, 3, "PAUSED", curses.color_pair(10) | curses.A_BOLD)
            pause_win.refresh()
            continue
        
        erase_piece(game_win, last_piece)
        
        ghost_piece = last_piece.copy()
        while is_valid_position(board, ghost_piece): ghost_piece['y'] += 1
        ghost_piece['y'] -= 1
        erase_piece(game_win, ghost_piece)

        if key == ord('c') and can_hold:
            if held_piece is None:
                held_piece, current_piece = current_piece, next_piece
                next_piece = new_piece()
            else:
                current_piece, held_piece = held_piece, current_piece
            
            current_piece['x'] = GAME_WIDTH // 2 - len(current_piece['shape'][0][0]) // 2
            current_piece['y'] = 0
            if not is_valid_position(board, current_piece): game_over = True
            can_hold = False
            draw_piece_preview_window(hold_piece_win, held_piece, "HOLD")
            draw_piece_preview_window(next_piece_win, next_piece, "NEXT")

        piece_copy = copy.deepcopy(current_piece)
        if key == curses.KEY_LEFT: piece_copy['x'] -= 1
        elif key == curses.KEY_RIGHT: piece_copy['x'] += 1
        elif key == curses.KEY_UP: piece_copy['rotation'] = (piece_copy['rotation'] + 1) % len(piece_copy['shape'])
        elif key == curses.KEY_DOWN: piece_copy['y'] += 1
        elif key == ord(' '):
            while is_valid_position(board, piece_copy): piece_copy['y'] += 1
            piece_copy['y'] -= 1
        
        if is_valid_position(board, piece_copy):
            current_piece = piece_copy
        
        gravity_piece = copy.deepcopy(current_piece)
        gravity_piece['y'] += 1
        
        if key == ord(' ') or not is_valid_position(board, gravity_piece):
            shape = current_piece['shape'][current_piece['rotation']]
            for i, row in enumerate(shape):
                for j, cell in enumerate(row):
                    if cell: board[current_piece['y'] + i][current_piece['x'] + j] = current_piece['color']
            
            new_board = [row for row in board if not all(row)]
            cleared_lines = GAME_HEIGHT - len(new_board)
            if cleared_lines > 0:
                score += (cleared_lines ** 2) * 100
                board = [[0] * GAME_WIDTH for _ in range(cleared_lines)] + new_board
                level = score // SCORE_MILESTONE
                new_speed = max(MIN_SPEED_MS, INITIAL_SPEED_MS - (level * SPEED_INCREMENT_MS))
                game_win.timeout(new_speed)
                draw_score_window(score_win, score, level)

            draw_board(game_win, board)
            
            current_piece = next_piece
            next_piece = new_piece()
            can_hold = True
            draw_piece_preview_window(next_piece_win, next_piece, "NEXT")
            
            if not is_valid_position(board, current_piece): game_over = True
        else:
            current_piece['y'] += 1
        
        ghost_piece = current_piece.copy()
        while is_valid_position(board, ghost_piece): ghost_piece['y'] += 1
        ghost_piece['y'] -= 1
        draw_piece(game_win, ghost_piece, is_ghost=True)

        draw_piece(game_win, current_piece)
        curses.doupdate()
        last_piece = copy.deepcopy(current_piece)
        
    return score, "Success"

if __name__ == "__main__":
    sys.stdout.write(f"\x1b[8;{REQUIRED_HEIGHT};{REQUIRED_WIDTH}t")
    sys.stdout.flush()
    time.sleep(0.1)

    final_score = 0
    message = ""
    try:
        final_score, message = curses.wrapper(main)
    except curses.error as e:
        message = f"Curses error: {e}"

    if message == "Success":
        print("====================")
        print("    GAME OVER!    ")
        print(f"  Final Score: {final_score}  ")
        print("====================")
    else:
        print("Could not start the game.")
        print(f"Reason: {message}")
        print(f"Please ensure your terminal is at least {REQUIRED_WIDTH}x{REQUIRED_HEIGHT} and supports color.")
