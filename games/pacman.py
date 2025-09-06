import curses
import random
import sys
import time

def SIDE_PANEL_WIDTH():
    return 25

def load_map_and_entities(filepath="games/map.txt"):
    try:
        with open(filepath, 'r') as f:
            lines = [line.rstrip('\n') for line in f.readlines()]
    except FileNotFoundError:
        print(f"Error: {filepath} not found! Using a default map.")
        lines = [
            "###################",
            "#o..#....#....#..o#",
            "#.##.##..#..##.##.#",
            "#...P....#........#",
            "#.##.#.#####.#.##.#",
            "#....# G #...#....#",
            "#####.## # ##.#####",
            "    #.#---#.# #    ",
            "#####.# G #.#.#####",
            "     .# G #.#     ",
            "#####.# G #.#.#####",
            "    #.#---#.# #    ",
            "#####.## # ##.#####",
            "#....#...#...#....#",
            "#.##.#.#####.#.##.#",
            "#o..#....#....#..o#",
            "#.##.##..#..##.##.#",
            "#........#........#",
            "###################",
        ]

    pacman_start = None
    ghost_starts = []
    clean_map = []

    for r, row in enumerate(lines):
        new_row = []
        for c, char in enumerate(row):
            if char == 'P':
                pacman_start = {'y': r, 'x': c, 'char': '@', 'dy': 0, 'dx': 0}
                new_row.append('.')
            elif char == 'G':
                ghost_starts.append({'y': r, 'x': c, 'char': random.choice(['&', 'M', 'W', '$']), 'color': random.randint(2, 6), 'state': 'chase', 'home': (r, c)})
                new_row.append(' ')
            else:
                new_row.append(char)
        clean_map.append("".join(new_row))

    if not pacman_start:
        raise ValueError("Map file must contain a 'P' for Pac-Man's start position.")

    return clean_map, pacman_start, ghost_starts

MAP, PACMAN_START, GHOST_STARTS = load_map_and_entities()
MAP_HEIGHT = len(MAP)
MAP_WIDTH = len(MAP[0])
REQUIRED_HEIGHT = MAP_HEIGHT + 2
REQUIRED_WIDTH = (MAP_WIDTH * 2) + 2 + SIDE_PANEL_WIDTH()

def setup_side_panel(stats_win, instructions_win):
    stats_win.border()
    stats_win.attron(curses.color_pair(10) | curses.A_BOLD)
    stats_win.addstr(0, 2, " STATS ")
    stats_win.attroff(curses.color_pair(10) | curses.A_BOLD)
    stats_win.noutrefresh()

    instructions_win.border()
    instructions_win.attron(curses.color_pair(10) | curses.A_BOLD)
    instructions_win.addstr(0, 2, " CONTROLS ")
    instructions_win.attroff(curses.color_pair(10) | curses.A_BOLD)
    instructions_win.addstr(2, 2, "Arrow Keys: Move")
    instructions_win.addstr(3, 2, "P: Pause Game")
    instructions_win.addstr(4, 2, "Q: Quit Game")
    instructions_win.refresh()

def update_stats(stats_win, score, lives):
    score_text = f"Score: {score}".ljust(SIDE_PANEL_WIDTH() - 4)
    lives_text = f"Lives: {lives}".ljust(SIDE_PANEL_WIDTH() - 4)
    stats_win.addstr(2, 2, score_text)
    stats_win.addstr(3, 2, lives_text)
    stats_win.noutrefresh()

def draw_map(win, current_map):
    win.border()
    for r, row in enumerate(current_map):
        for c, char in enumerate(row):
            if char == '#':
                win.addstr(r + 1, c * 2 + 1, '██', curses.color_pair(5) | curses.A_BOLD)
            elif char == '.':
                win.addstr(r + 1, c * 2 + 1, '• ', curses.color_pair(1))
            elif char == 'o':
                win.addstr(r + 1, c * 2 + 1, '● ', curses.color_pair(10) | curses.A_BOLD)
            elif char == '-':
                win.addstr(r + 1, c * 2 + 1, '━━', curses.color_pair(3) | curses.A_BOLD)
            else:
                win.addstr(r + 1, c * 2 + 1, '  ')
    win.noutrefresh()

def draw_entities(win, pacman, ghosts):
    for g in ghosts:
        color = 8 if g['state'] == 'frightened' else g['color']
        win.addstr(g['y'] + 1, g['x'] * 2 + 1, g['char'] * 2, curses.color_pair(color) | curses.A_BOLD)

    win.addstr(pacman['y'] + 1, pacman['x'] * 2 + 1, pacman['char'] * 2, curses.color_pair(10) | curses.A_BOLD)

def main(stdscr):
    if curses.COLS < REQUIRED_WIDTH or curses.LINES < REQUIRED_HEIGHT:
        return -1, "Terminal too small"

    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_WHITE, -1)
    curses.init_pair(2, curses.COLOR_RED, -1)
    curses.init_pair(3, curses.COLOR_MAGENTA, -1)
    curses.init_pair(4, curses.COLOR_CYAN, -1)
    curses.init_pair(5, curses.COLOR_BLUE, -1)
    curses.init_pair(6, 208, -1)
    curses.init_pair(8, curses.COLOR_WHITE, curses.COLOR_BLUE)
    curses.init_pair(10, curses.COLOR_YELLOW, -1)
    curses.curs_set(0)

    game_win = curses.newwin(MAP_HEIGHT + 2, MAP_WIDTH * 2 + 2, 0, 0)
    stats_win = curses.newwin(5, SIDE_PANEL_WIDTH(), 0, MAP_WIDTH * 2 + 2)
    instructions_win = curses.newwin(6, SIDE_PANEL_WIDTH(), 5, MAP_WIDTH * 2 + 2)
    
    game_win.keypad(1)
    game_win.timeout(150)

    score, lives = 0, 3
    current_map = [list(row) for row in MAP]
    
    pacman = PACMAN_START.copy()
    ghosts = [g.copy() for g in GHOST_STARTS]
    
    frightened_timer = 0
    
    setup_side_panel(stats_win, instructions_win)
    draw_map(game_win, current_map)

    while lives > 0:
        update_stats(stats_win, score, lives)
        draw_map(game_win, current_map)
        draw_entities(game_win, pacman, ghosts)
        curses.doupdate()

        key = game_win.getch()

        if key in [ord('p'), ord('P')]:
            game_win.timeout(-1)
            while True:
                if game_win.getch() in [ord('p'), ord('P')]: break
            game_win.timeout(150)

        elif key in [ord('q'), ord('Q')]: return "You quit the game.", "Success"
        elif key == curses.KEY_UP: pacman['dy'], pacman['dx'] = -1, 0
        elif key == curses.KEY_DOWN: pacman['dy'], pacman['dx'] = 1, 0
        elif key == curses.KEY_LEFT: pacman['dy'], pacman['dx'] = 0, -1
        elif key == curses.KEY_RIGHT: pacman['dy'], pacman['dx'] = 0, 1
        
        next_y, next_x = pacman['y'] + pacman['dy'], pacman['x'] + pacman['dx']

        if 0 <= next_y < MAP_HEIGHT and 0 <= next_x < MAP_WIDTH and \
           current_map[next_y][next_x] not in ['#', '-']:
            pacman['y'], pacman['x'] = next_y, next_x
        
        cell = current_map[pacman['y']][pacman['x']]
        if cell == '.':
            score += 10; current_map[pacman['y']][pacman['x']] = ' '
        elif cell == 'o':
            score += 50; frightened_timer = 60
            for g in ghosts: g['state'] = 'frightened'
            current_map[pacman['y']][pacman['x']] = ' '

        if frightened_timer > 0:
            frightened_timer -= 1
            if frightened_timer == 0:
                for g in ghosts: g['state'] = 'chase'

        for g in ghosts:
            if random.random() < 0.8:
                moves = []
                if g['y'] > 0 and current_map[g['y'] - 1][g['x']] != '#': moves.append((-1, 0))
                if g['y'] < MAP_HEIGHT - 1 and current_map[g['y'] + 1][g['x']] != '#': moves.append((1, 0))
                if g['x'] > 0 and current_map[g['y']][g['x'] - 1] != '#': moves.append((0, -1))
                if g['x'] < MAP_WIDTH - 1 and current_map[g['y']][g['x'] + 1] != '#': moves.append((0, 1))

                if moves:
                    dy, dx = random.choice(moves)
                    g['y'] += dy
                    g['x'] += dx

            if g['y'] == pacman['y'] and g['x'] == pacman['x']:
                if g['state'] == 'frightened':
                    score += 200; g['y'], g['x'] = g['home']; g['state'] = 'chase'
                else:
                    lives -= 1
                    if lives > 0:
                        pacman['y'], pacman['x'] = PACMAN_START['y'], PACMAN_START['x']
                        for ghost in ghosts: ghost['y'], ghost['x'] = ghost['home']
                    break
        
        if sum(row.count('.') for row in current_map) + sum(row.count('o') for row in current_map) == 0:
            return "You ate all the pellets!", "Success"

    return "The ghosts caught you!", "Success"

if __name__ == "__main__":
    sys.stdout.write(f"\x1b[8;{REQUIRED_HEIGHT};{REQUIRED_WIDTH}t")
    sys.stdout.flush()
    time.sleep(0.1)

    final_message, status = "", ""
    try:
        final_message, status = curses.wrapper(main)
    except (curses.error, ValueError) as e:
        status = f"Error: {e}"

    if status == "Success":
        print("=======================")
        print("      GAME OVER!      ")
        print(f" {final_message} ")
        print("=======================")
    else:
        print("Could not start the game.")
        print(f"Reason: {status}")
        print(f"Please ensure your terminal is at least {REQUIRED_WIDTH}x{REQUIRED_HEIGHT}.")
