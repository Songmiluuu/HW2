# Architecture

## Goal

The project is organized to keep chess logic, GUI, AI, and experimentation separate. This makes the system easier to debug, demonstrate, benchmark, and document.

## Module Overview

- `main.py`
  Handles application startup, Pygame initialization, the main loop, and scene switching between menu and game.

- `src/config.py`
  Stores window size, colors, default AI settings, and match configuration helpers.

- `src/game_manager.py`
  Owns the `chess.Board()` object and all gameplay state:
  selected square, legal moves, move history, restart, game over detection, and AI turn scheduling.

- `src/renderer.py`
  Draws the board, highlights, pieces, side panel, and endgame overlay.

- `src/input_handler.py`
  Converts mouse coordinates to chess squares and forwards valid human actions to the game manager.

- `src/ai/`
  Contains both AI agents and the heuristic evaluation function.

- `src/ui/`
  Contains reusable GUI pieces for the menu, buttons, and side panel.

- `src/experiments/`
  Runs automated agent-vs-agent matches and produces CSV/Markdown summaries.

## Execution Flow

### 1. Application Startup

`main.py` initializes Pygame, creates the window, loads the menu scene, and enters the main loop.

### 2. Menu To Match

When the user clicks a mode button:

- the menu builds a `MatchConfig`
- `main.py` creates a new `GameManager`
- the app switches from the menu scene to the game scene

### 3. Human Move Flow

- The player clicks on the board.
- `input_handler.py` maps the mouse position to a chess square.
- `game_manager.py` checks whether the square selects a legal piece or completes a legal move.
- If the move is valid, `board.push(move)` is called and the status is updated.

### 4. AI Move Flow

- If the current side is controlled by an AI agent, `GameManager.update()` starts a background thread.
- The background thread calls `agent.choose_move(board_copy)`.
- When the thread finishes, the main game manager collects the move and applies it to the real board.

This thread-based design prevents the GUI from appearing frozen while an AI is thinking.

### 5. Rendering Flow

Each frame, `renderer.py` draws:

- board squares
- selected square
- legal target squares
- last move highlight
- chess pieces
- side panel with status and AI statistics
- endgame overlay if the match is finished

## Design Decisions

### Separation Of Concerns

Chess rules are delegated to `python-chess`, so no manual legal-move implementation is required. This reduces bugs in special rules such as:

- castling
- en passant
- promotion
- checkmate
- stalemate
- draw conditions

### AI Is Isolated From GUI

The agents only receive a `chess.Board` and return a move. They do not know anything about Pygame or menus. This keeps the system modular and makes benchmarks easy to run outside the GUI.

### Benchmark Is Separate From Gameplay

The benchmark scripts do not depend on the GUI loop. This ensures automated experiments are reproducible and suitable for report generation.

## Simplified Dependency Diagram

```text
main.py
 ├── MenuScene
 ├── Renderer
 ├── InputHandler
 └── GameManager
      ├── python-chess Board
      ├── AlphaBetaAgent / MCTSAgent
      └── match state + AI scheduling

benchmark.py
 ├── AlphaBetaAgent
 ├── MCTSAgent
 └── compare_agents.py
```

## Why This Architecture Fits The Homework

- clear enough for report writing
- small enough to demo live
- modular enough to compare two AI methods fairly
- stable because all chess legality is delegated to `python-chess`
