# CLI Python Games

A collection of classic games implemented in Python using the `curses` library for a command-line interface.

## Games Included

*   **2048**
*   **Bomberman**
*   **Breakout**
*   **Connect Four**
*   **Flappy Bird**
*   **Pac-Man**
*   **Pong**
*   **Snake**
*   **Tetris**

## How to Run

### Prerequisites

Make sure you have Python 3 installed on your system.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/caiovitoraf/cli-py-games.git
    ```
2.  **Navigate to the project directory:**
    ```bash
    cd cli-py-games
    ```

### Running the Games

To launch the game hub and select a game, run the `main.py` script:

```bash
python3 main.py
```

Use the arrow keys to navigate through the game list and `Enter` to launch a game. Press `q` to quit.

### Important Notes

*   **Terminal Size:** Ensure your terminal is large enough to accommodate the games. Each game has its own minimum required dimensions, but generally, a full-screen terminal is recommended.
*   **Operating System:** These games are designed to run on Unix-like systems (Linux, macOS) that support `curses`. They may not work as expected on Windows without a compatibility layer (like WSL or Cygwin).
