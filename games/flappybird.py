import curses
import random
import time
import sys



GAME_WIDTH = 60
GAME_HEIGHT = 20
SIDE_PANEL_WIDTH = 25


REQUIRED_HEIGHT = GAME_HEIGHT + 2
REQUIRED_WIDTH = GAME_WIDTH + 2 + SIDE_PANEL_WIDTH


def setup_windows():
    
    game_pad = curses.newpad(GAME_HEIGHT + 2, GAME_WIDTH + 2)
    stats_win = curses.newwin(6, SIDE_PANEL_WIDTH, 0, GAME_WIDTH + 2)
    controls_win = curses.newwin(5, SIDE_PANEL_WIDTH, 6, GAME_WIDTH + 2)
    return game_pad, stats_win, controls_win


def draw_stats_window(win, score, high_score):
    
    win.clear()
    win.border()
    win.attron(curses.color_pair(4) | curses.A_BOLD)
    win.addstr(0, 2, " STATS ")
    win.attroff(curses.color_pair(4) | curses.A_BOLD)
    win.addstr(2, 2, f"Score: {score}".ljust(SIDE_PANEL_WIDTH - 4))
    win.addstr(3, 2, f"High Score: {high_score}".ljust(SIDE_PANEL_WIDTH - 4))
    win.noutrefresh()


def draw_controls_window(win):
    
    win.clear()
    win.border()
    win.attron(curses.color_pair(4) | curses.A_BOLD)
    win.addstr(0, 2, " CONTROLS ")
    win.attroff(curses.color_pair(4) | curses.A_BOLD)
    win.addstr(2, 2, "Spacebar: Flap")
    win.addstr(3, 2, "Q: Quit Game")
    win.refresh()


def game_loop(stdscr):
    
    
    curses.curs_set(0)
    stdscr.nodelay(1)
    stdscr.timeout(100)

    
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_YELLOW, -1)
    curses.init_pair(2, curses.COLOR_GREEN, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_CYAN, -1)

    game_pad, stats_win, controls_win = setup_windows()
    high_score = 0

    
    draw_controls_window(controls_win)

    
    while True:
        
        bird_y = GAME_HEIGHT // 2
        bird_vel = 0
        gravity = 1
        flap_strength = -2

        pipes = []
        pipe_spawn_timer = 0
        pipe_gap_size = 5
        pipe_width = 4

        score = 0
        game_over = False

        
        game_pad.clear()
        game_pad.border()
        draw_stats_window(stats_win, score, high_score)

        
        while not game_over:
            
            prev_bird_y = int(bird_y)
            prev_pipes = [p.copy() for p in pipes]

            
            key = stdscr.getch()
            if key == ord(' '):
                bird_vel = flap_strength
            elif key in [ord('q'), ord('Q')]:
                return "Thanks for playing!", "Success"

            
            bird_vel += gravity
            bird_y += bird_vel
            bird_y = int(bird_y)

            
            if pipe_spawn_timer <= 0:
                gap_top = random.randint(2, GAME_HEIGHT - pipe_gap_size - 2)
                pipes.append({
                    'x': GAME_WIDTH,
                    'gap_top': gap_top,
                    'scored': False
                })
                pipe_spawn_timer = 40
            pipe_spawn_timer -= 1

            
            for pipe in pipes:
                pipe['x'] -= 1
            if pipes and pipes[0]['x'] < -pipe_width:
                pipes.pop(0)

            
            bird_x = 5
            if not (0 < bird_y < GAME_HEIGHT):
                game_over = True
            for pipe in pipes:
                if bird_x + 1 > pipe['x'] and bird_x < pipe['x'] + pipe_width:
                    if not (pipe['gap_top'] < bird_y < pipe['gap_top'] + pipe_gap_size):
                        game_over = True

            
            pipe_passed = False
            for pipe in pipes:
                if not pipe['scored'] and pipe['x'] + pipe_width < bird_x:
                    score += 1
                    pipe['scored'] = True
                    pipe_passed = True
                    if score > high_score:
                        high_score = score
            
            

            
            if 0 < prev_bird_y < GAME_HEIGHT:
                game_pad.addstr(prev_bird_y + 1, bird_x + 1, ' ')
            for pipe in prev_pipes:
                if pipe['x'] < GAME_WIDTH:
                    for y in range(GAME_HEIGHT + 1):
                        if not (pipe['gap_top'] < y < pipe['gap_top'] + pipe_gap_size):
                            for i in range(pipe_width):
                                if 0 <= pipe['x'] + i < GAME_WIDTH:
                                    game_pad.addstr(y + 1, pipe['x'] + i + 1, ' ')

            
            for pipe in pipes:
                for y in range(GAME_HEIGHT + 1):
                    if not (pipe['gap_top'] < y < pipe['gap_top'] + pipe_gap_size):
                        for i in range(pipe_width):
                            if 0 <= pipe['x'] + i < GAME_WIDTH:
                                game_pad.addstr(y + 1, pipe['x'] + i + 1, '█', curses.color_pair(2))
            if 0 < bird_y < GAME_HEIGHT:
                game_pad.addstr(bird_y + 1, bird_x + 1, '>', curses.color_pair(1) | curses.A_BOLD)

            
            if pipe_passed:
                draw_stats_window(stats_win, score, high_score)

            game_pad.noutrefresh(0, 0, 0, 0, GAME_HEIGHT + 1, GAME_WIDTH + 1)
            curses.doupdate()

        
        h, w = game_pad.getmaxyx()
        msg = "GAME OVER"
        restart_msg = "Press 'R' to Restart"
        game_pad.addstr(h // 2 - 1, (w - len(msg)) // 2, msg, curses.color_pair(3) | curses.A_BOLD)
        game_pad.addstr(h // 2 + 1, (w - len(restart_msg)) // 2, restart_msg)
        game_pad.noutrefresh(0, 0, 0, 0, GAME_HEIGHT + 1, GAME_WIDTH + 1)
        curses.doupdate()

        
        stdscr.timeout(-1)
        while True:
            key = stdscr.getch()
            if key in [ord('r'), ord('R')]:
                stdscr.timeout(100)
                break
            elif key in [ord('q'), ord('Q')]:
                return "Thanks for playing!", "Success"


def main(stdscr):
    
    if curses.COLS < REQUIRED_WIDTH or curses.LINES < REQUIRED_HEIGHT:
        return -1, "Terminal too small"

    return game_loop(stdscr)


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
        print("=======================")
        print(f" {final_message} ")
        print("=======================")
    else:
        print("Could not start the game.")
        print(f"Reason: {status}")
        print(f"Please ensure your terminal is at least {REQUIRED_WIDTH}x{REQUIRED_HEIGHT}.")