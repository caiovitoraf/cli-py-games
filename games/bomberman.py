import curses
import random
import time
import sys
from collections import deque


BOARD_HEIGHT = 15
BOARD_WIDTH = 29
INFO_WIDTH = 20

REQUIRED_HEIGHT = BOARD_HEIGHT + 2
REQUIRED_WIDTH = BOARD_WIDTH + 2 + INFO_WIDTH


PLAYER = '@'
ENEMY = 'E'
WALL_INDESTRUCTIBLE = '#'
WALL_DESTRUCTIBLE = '+'
EMPTY = ' '
BOMB = 'B'
EXPLOSION = '*'


GAME_TICK_MS = 100
BOMB_TIMER_TICKS = 25
EXPLOSION_TICKS = 5
ENEMY_MOVE_TICKS = 8

def setup_colors():
    
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(6, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
    curses.init_pair(10, curses.COLOR_YELLOW, curses.COLOR_BLACK)

def generate_board():
    
    board = [[EMPTY for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
    for r in range(BOARD_HEIGHT):
        for c in range(BOARD_WIDTH):
            if r == 0 or r == BOARD_HEIGHT - 1 or c == 0 or c == BOARD_WIDTH - 1 or (r % 2 == 0 and c % 2 == 0):
                board[r][c] = WALL_INDESTRUCTIBLE
            elif not (r <= 2 and c <= 2) and random.random() < 0.8:
                board[r][c] = WALL_DESTRUCTIBLE
    return board

def draw_full_board(win, board):
    
    win.border()
    for r, row in enumerate(board):
        for c, cell in enumerate(row):
            draw_board_cell(win, r, c, board)

def draw_board_cell(win, r, c, board):
    
    char, attr = ' ', 0
    cell_type = board[r][c]
    if cell_type == WALL_INDESTRUCTIBLE:
        char, attr = '█', curses.color_pair(4) | curses.A_BOLD
    elif cell_type == WALL_DESTRUCTIBLE:
        char, attr = '▒', curses.color_pair(3)
    win.addstr(r + 1, c + 1, char, attr)

def update_drawing(win, board, prev_state, current_state, destroyed_walls):
    
    prev_player, prev_enemies, prev_bombs, prev_explosions = prev_state
    current_player, current_enemies, current_bombs, current_explosions = current_state

    cells_to_clear = set()
    cells_to_clear.add(tuple(prev_player))
    for pos in prev_enemies: cells_to_clear.add(tuple(pos))
    for bomb in prev_bombs: cells_to_clear.add((bomb['r'], bomb['c']))
    for pos in prev_explosions: cells_to_clear.add(tuple(pos))
    for pos in destroyed_walls: cells_to_clear.add(tuple(pos))

    for r, c in cells_to_clear:
        draw_board_cell(win, r, c, board)

    for bomb in current_bombs:
        win.addstr(bomb['r'] + 1, bomb['c'] + 1, BOMB, curses.color_pair(5) | curses.A_BOLD)
    for pos in current_explosions:
        win.addstr(pos[0] + 1, pos[1] + 1, EXPLOSION, curses.color_pair(6) | curses.A_BOLD)
    for enemy in current_enemies:
        win.addstr(enemy[0] + 1, enemy[1] + 1, ENEMY, curses.color_pair(2) | curses.A_BOLD)
    win.addstr(current_player[0] + 1, current_player[1] + 1, PLAYER, curses.color_pair(1) | curses.A_BOLD)

def draw_info_window(win, num_enemies, message=""):
    win.clear(); win.border()
    win.attron(curses.color_pair(10) | curses.A_BOLD); win.addstr(0, 2, " INFO "); win.attroff(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(2, 2, f"Enemies Left: {num_enemies}")
    if message: win.addstr(4, 2, message, curses.A_BOLD)
    win.noutrefresh()

def draw_controls_window(win):
    win.clear(); win.border()
    win.attron(curses.color_pair(10) | curses.A_BOLD); win.addstr(0, 2, " CONTROLS "); win.attroff(curses.color_pair(10) | curses.A_BOLD)
    controls = ["Arrows: Move", "Space : Place Bomb", "  p   : Pause", "  q   : Quit"]
    for i, control in enumerate(controls): win.addstr(i + 2, 2, control)
    win.refresh()

def main(stdscr):
    actual_height, actual_width = stdscr.getmaxyx()
    if actual_height < REQUIRED_HEIGHT or actual_width < REQUIRED_WIDTH:
        return "Terminal too small"

    curses.curs_set(0); setup_colors()

    game_pad = curses.newpad(BOARD_HEIGHT + 2, BOARD_WIDTH + 2)
    game_pad.keypad(1); game_pad.timeout(GAME_TICK_MS)

    info_win = curses.newwin(7, INFO_WIDTH, 0, BOARD_WIDTH + 2)
    controls_win = curses.newwin(7, INFO_WIDTH, 7, BOARD_WIDTH + 2)
    draw_controls_window(controls_win)

    board = generate_board()
    player_pos = [1, 1]
    enemies = [[r, c] for r, row in enumerate(board) if r > 4 for c, cell in enumerate(row) if c > 4 and cell == EMPTY and random.random() < 0.15]
    bombs, explosions = deque(), {}
    tick_counter, game_over, win_message = 0, False, ""

    draw_full_board(game_pad, board)
    draw_info_window(info_win, len(enemies))

    while not game_over:
        prev_state = (list(player_pos), list(enemies), deque(bombs), list(explosions.keys()))
        destroyed_walls = []

        key = game_pad.getch()

        if key == ord('p'):
            pause_win = curses.newwin(3, 12, (BOARD_HEIGHT + 2) // 2 - 1, (BOARD_WIDTH + 2) // 2 - 6)
            pause_win.border()
            pause_win.addstr(1, 3, "PAUSED", curses.color_pair(10) | curses.A_BOLD)
            pause_win.refresh()
            while True:
                pause_key = pause_win.getch()
                if pause_key == ord('p'):
                    break
            continue

        if key in [ord('q'), ord('Q')]: return "Quit by user"

        new_pos = list(player_pos)
        if key == curses.KEY_UP: new_pos[0] -= 1
        elif key == curses.KEY_DOWN: new_pos[0] += 1
        elif key == curses.KEY_LEFT: new_pos[1] -= 1
        elif key == curses.KEY_RIGHT: new_pos[1] += 1
        if board[new_pos[0]][new_pos[1]] in [EMPTY, EXPLOSION]: player_pos = new_pos

        if key == ord(' ') and not any(b['r'] == player_pos[0] and b['c'] == player_pos[1] for b in bombs):
            bombs.append({'r': player_pos[0], 'c': player_pos[1], 'timer': BOMB_TIMER_TICKS})

        tick_counter += 1
        if bombs and bombs[0]['timer'] == BOMB_TIMER_TICKS - 1: bombs.rotate(1)

        for bomb in list(bombs):
            bomb['timer'] -= 1
            if bomb['timer'] <= 0:
                bombs.remove(bomb)
                r, c = bomb['r'], bomb['c']
                explosions[(r, c)] = EXPLOSION_TICKS
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    for i in range(1, 3):
                        nr, nc = r + dr * i, c + dc * i
                        if board[nr][nc] == WALL_INDESTRUCTIBLE: break
                        explosions[(nr, nc)] = EXPLOSION_TICKS
                        if board[nr][nc] == WALL_DESTRUCTIBLE:
                            board[nr][nc] = EMPTY; destroyed_walls.append((nr, nc)); break

        for pos in list(explosions.keys()):
            explosions[pos] -= 1
            if explosions[pos] <= 0: del explosions[pos]

        if tick_counter % ENEMY_MOVE_TICKS == 0:
            for i in range(len(enemies)):
                r, c = enemies[i]
                move = random.choice([(-1,0), (1,0), (0,-1), (0,1), (0,0)])
                nr, nc = r + move[0], c + move[1]
                if board[nr][nc] in [EMPTY, EXPLOSION]: enemies[i] = [nr, nc]

        if player_pos in enemies or tuple(player_pos) in explosions: game_over, win_message = True, "GAME OVER!"
        
        enemies_before_explosion = len(enemies)
        enemies = [e for e in enemies if tuple(e) not in explosions]
        if len(enemies) < enemies_before_explosion: draw_info_window(info_win, len(enemies))

        if not enemies: game_over, win_message = True, "YOU WIN!"

        current_state = (player_pos, enemies, bombs, explosions.keys())
        update_drawing(game_pad, board, prev_state, current_state, destroyed_walls)
        
        game_pad.noutrefresh(0, 0, 0, 0, BOARD_HEIGHT + 1, BOARD_WIDTH + 1)
        curses.doupdate()

    draw_info_window(info_win, len(enemies), win_message)
    curses.doupdate()
    time.sleep(3)
    return win_message

if __name__ == "__main__":
    try:
        sys.stdout.write(f"\x1b[8;{REQUIRED_HEIGHT};{REQUIRED_WIDTH}t")
        sys.stdout.flush()
        time.sleep(0.1)
        message = curses.wrapper(main)
        print(f"Game finished: {message}")
    except curses.error as e:
        print(f"Error running game: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
