import curses
import random
import sys
import time
import copy

GAME_HEIGHT = 24
GAME_WIDTH = 60
SIDE_PANEL_WIDTH = 20
REQUIRED_HEIGHT = GAME_HEIGHT + 2
REQUIRED_WIDTH = GAME_WIDTH + 2 + SIDE_PANEL_WIDTH

PADDLE_WIDTH = 10
BRICK_ROWS = 6
BRICK_COLS = 10

def draw_paddle(win, x, char):
    paddle_str = char * PADDLE_WIDTH
    win.addstr(GAME_HEIGHT, int(x) + 1, paddle_str, curses.color_pair(1))

def draw_ball(win, pos, char):
    win.addstr(int(pos[1]) + 1, int(pos[0]) + 1, char, curses.color_pair(1) | curses.A_BOLD)

def draw_stats_window(win, score, lives):
    win.clear()
    win.border()
    win.attron(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(0, 2, " STATS ")
    win.attroff(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(2, 2, f"Score: {score}")
    win.addstr(3, 2, f"Lives: {lives}")
    win.noutrefresh()

def draw_instructions_window(win):
    win.clear()
    win.border()
    win.attron(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(0, 2, " CONTROLS ")
    win.attroff(curses.color_pair(10) | curses.A_BOLD)
    win.addstr(2, 2, "←/→ : Move Paddle")
    win.addstr(3, 2, "  q : Quit")
    win.refresh()

def reset_ball_and_paddle(ball_pos, ball_vel, paddle_x_ref):
    paddle_x_ref[0] = GAME_WIDTH // 2 - PADDLE_WIDTH // 2
    ball_pos[0] = GAME_WIDTH // 2
    ball_pos[1] = GAME_HEIGHT - 2
    ball_vel[0] = random.choice([-1, 1])
    ball_vel[1] = -1

def main(stdscr):
    actual_height, actual_width = stdscr.getmaxyx()
    if actual_height < REQUIRED_HEIGHT or actual_width < REQUIRED_WIDTH:
        return -1, "Terminal too small"

    curses.start_color()
    curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(10, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.curs_set(0)

    game_win = curses.newwin(GAME_HEIGHT + 2, GAME_WIDTH + 2, 0, 0)
    stats_win = curses.newwin(5, SIDE_PANEL_WIDTH, 0, GAME_WIDTH + 2)
    instructions_win = curses.newwin(5, SIDE_PANEL_WIDTH, 5, SIDE_PANEL_WIDTH)
    
    game_win.keypad(1)
    game_win.timeout(80)

    brick_colors = [2, 2, 3, 3, 4, 5]
    bricks = [[brick_colors[r] for _ in range(BRICK_COLS)] for r in range(BRICK_ROWS)]
    brick_width = GAME_WIDTH // BRICK_COLS

    score, lives = 0, 3
    paddle_x_ref = [0]
    ball_pos, ball_vel = [0, 0], [0, 0]
    reset_ball_and_paddle(ball_pos, ball_vel, paddle_x_ref)
    paddle_x = paddle_x_ref[0]

    needs_redraw_stats = True
    
    
    draw_instructions_window(instructions_win)
    game_win.border()
    for r in range(BRICK_ROWS):
        for c in range(BRICK_COLS):
            for i in range(brick_width):
                game_win.addstr(r + 1, c * brick_width + i + 1, '█', curses.color_pair(bricks[r][c]) | curses.A_BOLD)
    
    while lives > 0:
        
        if needs_redraw_stats:
            draw_stats_window(stats_win, score, lives)
            needs_redraw_stats = False

        
        last_paddle_x = paddle_x
        last_ball_pos = list(ball_pos)

        
        key = game_win.getch()
        if key in [ord('q'), ord('Q')]:
            break
        elif key == curses.KEY_LEFT:
            paddle_x = max(0, paddle_x - 3)
        elif key == curses.KEY_RIGHT:
            paddle_x = min(GAME_WIDTH - PADDLE_WIDTH, paddle_x + 3)
        
        ball_pos[0] += ball_vel[0]
        ball_pos[1] += ball_vel[1]

        if ball_pos[0] <= 0 or ball_pos[0] >= GAME_WIDTH - 1:
            ball_vel[0] *= -1
        if ball_pos[1] <= 0:
            ball_vel[1] *= -1

        if int(ball_pos[1]) == GAME_HEIGHT - 1 and paddle_x <= ball_pos[0] < paddle_x + PADDLE_WIDTH:
            ball_vel[1] *= -1

        brick_r, brick_c = int(ball_pos[1] - 1), int(ball_pos[0] // brick_width)
        if 0 <= brick_r < BRICK_ROWS and 0 <= brick_c < BRICK_COLS and bricks[brick_r][brick_c] > 0:
            bricks[brick_r][brick_c] = 0
            ball_vel[1] *= -1
            score += 10
            needs_redraw_stats = True
            for i in range(brick_width):
                game_win.addstr(brick_r + 1, brick_c * brick_width + i + 1, ' ')

        if ball_pos[1] >= GAME_HEIGHT:
            lives -= 1
            needs_redraw_stats = True
            if lives > 0:
                reset_ball_and_paddle(ball_pos, ball_vel, paddle_x_ref)
                paddle_x = paddle_x_ref[0]
        
        
        draw_paddle(game_win, last_paddle_x, ' ')
        draw_ball(game_win, last_ball_pos, ' ')
        draw_paddle(game_win, paddle_x, '█')
        draw_ball(game_win, ball_pos, '●')
        
        
        game_win.noutrefresh()
        stats_win.noutrefresh()
        instructions_win.noutrefresh()
        curses.doupdate()

        if sum(sum(row) for row in bricks) == 0:
            return f"You cleared all bricks!", "Success"

    return f"You ran out of lives.", "Success"

if __name__ == "__main__":
    sys.stdout.write(f"\x1b[8;{REQUIRED_HEIGHT};{REQUIRED_WIDTH}t")
    sys.stdout.flush()
    time.sleep(0.1)

    final_message, status = "", ""
    try:
        final_message, status = curses.wrapper(main)
    except curses.error as e:
        status = f"Curses error: {e}"

    if status == "Success":
        print("====================")
        print("     GAME OVER!     ")
        print(f"   {final_message}   ")
        print("====================")
    else:
        print("Could not start the game.")
        print(f"Reason: {status}")
        print(f"Please ensure your terminal is at least {REQUIRED_WIDTH}x{REQUIRED_HEIGHT}.")