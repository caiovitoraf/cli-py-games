import curses
import random
import sys
import time

GAME_HEIGHT = 24
GAME_WIDTH = 80
SCORE_WIDTH = 20
REQUIRED_HEIGHT = GAME_HEIGHT + 2
REQUIRED_WIDTH = GAME_WIDTH + 2 + SCORE_WIDTH

PADDLE_HEIGHT = 5
WINNING_SCORE = 5

def draw_paddle(win, y, x, char):
    for i in range(PADDLE_HEIGHT):
        win.addstr(int(y) + i + 1, x, char, curses.color_pair(1))

def draw_ball(win, pos, char):
    win.addstr(int(pos[1]) + 1, int(pos[0]) + 1, char, curses.color_pair(1) | curses.A_BOLD)

def draw_score_window(win, player_score, computer_score):
    win.clear()
    win.border()
    win.attron(curses.color_pair(3) | curses.A_BOLD)
    win.addstr(0, 2, " SCORE ")
    win.attroff(curses.color_pair(3) | curses.A_BOLD)
    win.addstr(2, 2, f"Player: {player_score}")
    win.addstr(3, 2, f"Computer: {computer_score}")
    win.noutrefresh()

def draw_instructions_window(win):
    win.clear()
    win.border()
    win.attron(curses.color_pair(3) | curses.A_BOLD)
    win.addstr(0, 2, " CONTROLS ")
    win.attroff(curses.color_pair(3) | curses.A_BOLD)
    win.addstr(2, 2, "↑/↓ : Move")
    win.addstr(3, 2, "  q : Quit")
    win.refresh()

def reset_ball(ball_pos, ball_vel):
    ball_pos[0] = GAME_WIDTH // 2
    ball_pos[1] = GAME_HEIGHT // 2
    ball_vel[0] = random.choice([-1, 1])
    ball_vel[1] = random.choice([-1, 1])

def main(stdscr):
    actual_height, actual_width = stdscr.getmaxyx()
    if actual_height < REQUIRED_HEIGHT or actual_width < REQUIRED_WIDTH:
        return -1, "Terminal too small"

    curses.start_color()
    curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.curs_set(0)

    game_win = curses.newwin(GAME_HEIGHT + 2, GAME_WIDTH + 2, 0, 0)
    score_win = curses.newwin(5, SCORE_WIDTH, 0, GAME_WIDTH + 2)
    instructions_win = curses.newwin(5, SCORE_WIDTH, 5, GAME_WIDTH + 2)
    
    game_win.keypad(1)
    game_win.timeout(60)

    player_y = computer_y = GAME_HEIGHT // 2 - PADDLE_HEIGHT // 2
    ball_pos = [GAME_WIDTH // 2, GAME_HEIGHT // 2]
    ball_vel = [random.choice([-1, 1]), random.choice([-1, 1])]
    player_score, computer_score = 0, 0
    
    
    draw_instructions_window(instructions_win)
    draw_score_window(score_win, player_score, computer_score)
    game_win.border()
    
    last_player_y, last_computer_y = player_y, computer_y
    last_ball_pos = list(ball_pos)

    while player_score < WINNING_SCORE and computer_score < WINNING_SCORE:
        
        key = game_win.getch()

        if key in [ord('q'), ord('Q')]:
            break
        elif key == curses.KEY_UP:
            player_y = max(0, player_y - 2)
        elif key == curses.KEY_DOWN:
            player_y = min(GAME_HEIGHT - PADDLE_HEIGHT, player_y + 2)
        
        if computer_y + PADDLE_HEIGHT // 2 < ball_pos[1] and computer_y < GAME_HEIGHT - PADDLE_HEIGHT:
            computer_y += 1
        elif computer_y + PADDLE_HEIGHT // 2 > ball_pos[1] and computer_y > 0:
            computer_y -= 1

        ball_pos[0] += ball_vel[0]
        ball_pos[1] += ball_vel[1]

        if ball_pos[1] <= 0 or ball_pos[1] >= GAME_HEIGHT - 1:
            ball_vel[1] *= -1

        if int(ball_pos[0]) == 1 and player_y <= ball_pos[1] < player_y + PADDLE_HEIGHT:
            ball_vel[0] *= -1
        elif int(ball_pos[0]) == GAME_WIDTH - 2 and computer_y <= ball_pos[1] < computer_y + PADDLE_HEIGHT:
            ball_vel[0] *= -1

        point_scored = False
        if ball_pos[0] < 0:
            computer_score += 1
            point_scored = True
        elif ball_pos[0] >= GAME_WIDTH:
            player_score += 1
            point_scored = True
        
        if point_scored:
            reset_ball(ball_pos, ball_vel)
            draw_score_window(score_win, player_score, computer_score)

        
        draw_paddle(game_win, last_player_y, 2, ' ')
        draw_paddle(game_win, last_computer_y, GAME_WIDTH - 1, ' ')
        draw_ball(game_win, last_ball_pos, ' ')

        draw_paddle(game_win, player_y, 2, '█')
        draw_paddle(game_win, computer_y, GAME_WIDTH - 1, '█')
        draw_ball(game_win, ball_pos, '●')

        
        game_win.noutrefresh()
        score_win.noutrefresh()
        instructions_win.noutrefresh()
        curses.doupdate()

        last_player_y, last_computer_y = player_y, computer_y
        last_ball_pos = list(ball_pos)
    
    winner = "Player" if player_score > computer_score else "Computer"
    return f"{winner} wins!", "Success"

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