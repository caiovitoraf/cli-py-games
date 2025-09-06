import curses
import random
import sys
import time

GAME_HEIGHT = 20
GAME_WIDTH = 40
SIDE_PANEL_WIDTH = 20
REQUIRED_HEIGHT = GAME_HEIGHT + 2
REQUIRED_WIDTH = GAME_WIDTH + 2 + SIDE_PANEL_WIDTH

INITIAL_SPEED_MS = 150
MIN_SPEED_MS = 60
SCORE_MILESTONE = 5
SPEED_DECREMENT = 5

def main(stdscr):
    actual_height, actual_width = stdscr.getmaxyx()
    if actual_height < REQUIRED_HEIGHT or actual_width < REQUIRED_WIDTH:
        return -1, "Terminal too small"

    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.curs_set(0)

    game_win_w = GAME_WIDTH + 2
    game_win = curses.newwin(GAME_HEIGHT + 2, game_win_w, 0, 0)
    score_win = curses.newwin(5, SIDE_PANEL_WIDTH, 0, game_win_w)
    instructions_win = curses.newwin(7, SIDE_PANEL_WIDTH, 5, game_win_w)
    
    game_win.keypad(1)
    game_win.timeout(INITIAL_SPEED_MS)

    snk_x = (GAME_WIDTH // 2) // 4
    snk_y = GAME_HEIGHT // 2
    snake = [[snk_y, snk_x], [snk_y, snk_x - 1], [snk_y, snk_x - 2]]

    food = [GAME_HEIGHT // 2, (GAME_WIDTH // 2) // 2]
    score, level = 0, 1
    key = curses.KEY_RIGHT
    paused = False

    
    game_win.border()
    score_win.border()
    score_win.attron(curses.color_pair(3) | curses.A_BOLD)
    score_win.addstr(0, 2, " STATS ")
    score_win.attroff(curses.color_pair(3) | curses.A_BOLD)
    score_win.addstr(2, 2, f"Score: {score}")
    score_win.addstr(3, 2, f"Level: {level}")

    instructions_win.border()
    instructions_win.attron(curses.color_pair(3) | curses.A_BOLD)
    instructions_win.addstr(0, 2, " CONTROLS ")
    instructions_win.attroff(curses.color_pair(3) | curses.A_BOLD)
    controls = ["←/→/↑/↓ : Move", "    p     : Pause", "    q     : Quit"]
    for i, control in enumerate(controls):
        instructions_win.addstr(i + 2, 2, control)

    game_win.addstr(food[0] + 1, food[1] * 2 + 1, '**', curses.color_pair(2) | curses.A_BOLD)
    for part in snake[1:]:
        game_win.addstr(part[0] + 1, part[1] * 2 + 1, 'oo', curses.color_pair(1))
    game_win.addstr(snake[0][0] + 1, snake[0][1] * 2 + 1, '@@', curses.color_pair(1) | curses.A_BOLD)

    
    while True:
        score_win.noutrefresh()
        instructions_win.noutrefresh()
        game_win.noutrefresh()
        curses.doupdate()

        next_key = game_win.getch()

        if next_key in [ord('q'), ord('Q')]:
            break

        if next_key == ord('p'):
            paused = not paused
            if paused:
                game_win.addstr(GAME_HEIGHT // 2, GAME_WIDTH // 2 - 4, "PAUSED", curses.color_pair(3) | curses.A_BOLD)
                game_win.refresh()
            while paused:
                time.sleep(0.1)
                key_pause = game_win.getch()
                if key_pause == ord('p'):
                    paused = False
                    
                    game_win.addstr(GAME_HEIGHT // 2, GAME_WIDTH // 2 - 4, " " * 6)
                    break
        
        if next_key != -1:
            if (next_key == curses.KEY_LEFT and key != curses.KEY_RIGHT) or \
               (next_key == curses.KEY_RIGHT and key != curses.KEY_LEFT) or \
               (next_key == curses.KEY_UP and key != curses.KEY_DOWN) or \
               (next_key == curses.KEY_DOWN and key != curses.KEY_UP):
                key = next_key

        new_head = [snake[0][0], snake[0][1]]

        if key == curses.KEY_DOWN: new_head[0] += 1
        elif key == curses.KEY_UP: new_head[0] -= 1
        elif key == curses.KEY_LEFT: new_head[1] -= 1
        elif key == curses.KEY_RIGHT: new_head[1] += 1
        
        if new_head[0] < 0 or new_head[0] >= GAME_HEIGHT or \
           new_head[1] < 0 or new_head[1] >= GAME_WIDTH / 2 or \
           new_head in snake:
            break

        if new_head == food:
            score += 1
            food = None
            while food is None:
                nf = [
                    random.randint(0, GAME_HEIGHT - 1),
                    random.randint(0, (GAME_WIDTH // 2) - 1)
                ]
                food = nf if nf not in snake else None
            game_win.addstr(food[0] + 1, food[1] * 2 + 1, '**', curses.color_pair(2) | curses.A_BOLD)
            
            level = (score // SCORE_MILESTONE) + 1
            new_speed = max(MIN_SPEED_MS, INITIAL_SPEED_MS - (level * SPEED_DECREMENT))
            game_win.timeout(new_speed)
            
            score_win.addstr(2, 2, ' ' * (SIDE_PANEL_WIDTH - 4))
            score_win.addstr(3, 2, ' ' * (SIDE_PANEL_WIDTH - 4))
            score_win.addstr(2, 2, f"Score: {score}")
            score_win.addstr(3, 2, f"Level: {level}")
        else:
            tail = snake.pop()
            game_win.addstr(tail[0] + 1, tail[1] * 2 + 1, '  ')
        
        game_win.addstr(snake[0][0] + 1, snake[0][1] * 2 + 1, 'oo', curses.color_pair(1))
        
        snake.insert(0, new_head)
        game_win.addstr(snake[0][0] + 1, snake[0][1] * 2 + 1, '@@', curses.color_pair(1) | curses.A_BOLD)
    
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
        print(f"Please ensure your terminal is at least {REQUIRED_WIDTH}x{REQUIRED_HEIGHT}.")