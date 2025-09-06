import curses
import os
import subprocess
import time
import sys


REQUIRED_HEIGHT = 23
REQUIRED_WIDTH = 50
EMOJIS = ["(^_^)", "(*^▽^*)", "(^o^)", "(^O^)", "(≧∇≦)", "(^-^)"]

LONGEST_EMOJI_LEN = len(max(EMOJIS, key=len))

def setup_colors():
    
    curses.start_color()
    
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    
    curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)

def get_games():
    
    games_dir = "games"
    if not os.path.isdir(games_dir):
        
        os.makedirs(games_dir)
        return []
    
    
    py_files = [f for f in os.listdir(games_dir) if f.endswith(".py")]
    py_files.sort()
    return py_files

def draw_windows(stdscr, hub_win, controls_win, games, current_selection, animation_frame):
    
    screen_h, screen_w = stdscr.getmaxyx()
    h, w = hub_win.getmaxyx()
    window_interior_width = w - 2

    
    title_attr = curses.color_pair(2) | curses.A_BOLD
    current_emoji = EMOJIS[animation_frame % len(EMOJIS)]
    padded_emoji = current_emoji.center(LONGEST_EMOJI_LEN)
    
    animation_y = hub_win.getbegyx()[0] - 2
    animation_x = (screen_w - len(padded_emoji)) // 2
    stdscr.attron(title_attr)
    
    stdscr.addstr(animation_y, 0, " " * (screen_w - 1))
    stdscr.addstr(animation_y, animation_x, padded_emoji)
    stdscr.attroff(title_attr)

    
    hub_win.border()
    
    
    title = " GAME HUB "
    hub_win.attron(title_attr)
    hub_win.addstr(0, (w - len(title)) // 2, title)
    hub_win.attroff(title_attr)

    
    if not games:
        msg = "No games found in 'games' folder."
        hub_win.addstr(h // 2, (w - len(msg)) // 2, msg)
    else:
        
        list_start_y = (h // 2) - (len(games) // 2)
        for i, game_name in enumerate(games):
            display_name = game_name.replace('_', ' ').replace('.py', '').title()
            padded_name = display_name.center(window_interior_width)
            
            x = 1
            y = list_start_y + i

            if 0 < y < h - 1:
                
                hub_win.addstr(y, x, " " * window_interior_width)
                if i == current_selection:
                    hub_win.attron(curses.color_pair(1))
                    hub_win.addstr(y, x, padded_name)
                    hub_win.attroff(curses.color_pair(1))
                else:
                    hub_win.addstr(y, x, padded_name)
    hub_win.noutrefresh()

    
    controls_win.border()
    controls_title = " CONTROLS "
    controls_win.attron(title_attr)
    controls_win.addstr(0, (controls_win.getmaxyx()[1] - len(controls_title)) // 2, controls_title)
    controls_win.attroff(title_attr)

    instructions = ["↑/↓ : Navigate", "Enter: Launch", "  q  : Quit"]
    for i, instruction in enumerate(instructions):
        controls_win.addstr(i + 2, 2, instruction)
    controls_win.noutrefresh()


def main(stdscr):
    
    actual_height, actual_width = stdscr.getmaxyx()
    if actual_height < REQUIRED_HEIGHT or actual_width < REQUIRED_WIDTH:
        return "Terminal too small"

    curses.curs_set(0)
    setup_colors()
    stdscr.keypad(1)
    stdscr.timeout(150)
    
    
    hub_height, hub_width = 12, 40
    
    hub_y = (actual_height - hub_height - 7) // 2 + 1
    hub_x = (actual_width - hub_width) // 2
    hub_win = curses.newwin(hub_height, hub_width, hub_y, hub_x)

    controls_height = 7
    controls_y = hub_y + hub_height
    controls_win = curses.newwin(controls_height, hub_width, controls_y, hub_x)

    
    current_selection = 0
    games = get_games()
    animation_frame = 0

    while True:
        draw_windows(stdscr, hub_win, controls_win, games, current_selection, animation_frame)
        curses.doupdate()

        key = stdscr.getch()

        if key in [ord('q'), ord('Q')]:
            break

        if key != -1:
            if games: 
                if key == curses.KEY_UP:
                    current_selection = (current_selection - 1) % len(games)
                elif key == curses.KEY_DOWN:
                    current_selection = (current_selection + 1) % len(games)
                elif key == curses.KEY_ENTER or key in [10, 13]:
                    selected_game = os.path.join("games", games[current_selection])
                    
                    curses.endwin()
                    print(f"Launching {selected_game}...")
                    
                    subprocess.run(["python3", selected_game])
                    
                    sys.stdout.write(f"\x1b[8;{actual_height};{actual_width}t")
                    sys.stdout.flush()
                    time.sleep(0.1) 
                    stdscr = curses.initscr()
                    curses.start_color()
                    stdscr.keypad(True)
                    curses.noecho()
                    curses.cbreak()
                    stdscr.timeout(150)
                    setup_colors() 

                    hub_win = curses.newwin(hub_height, hub_width, hub_y, hub_x)
                    controls_win = curses.newwin(controls_height, hub_width, controls_y, hub_x)
        
        animation_frame += 1
            
    return "Thanks for using the Game Hub!"


if __name__ == "__main__":
    if not os.path.isdir("games"):
        os.makedirs("games")

    try:
        sys.stdout.write(f"\x1b[8;{REQUIRED_HEIGHT};{REQUIRED_WIDTH}t")
        sys.stdout.flush()
        time.sleep(0.1)

        message = curses.wrapper(main)
        print(message)
    except curses.error as e:
        print("Error running game hub with curses.")
        print(f"Reason: {e}")
        print(f"Please ensure your terminal is at least {REQUIRED_WIDTH}x{REQUIRED_HEIGHT} and supports color.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

