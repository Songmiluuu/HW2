# Monte Carlo Tree Search (MCTS)

## Core Idea

Monte Carlo Tree Search builds a search tree incrementally by running many simulated playouts instead of exploring all branches to a fixed depth.

It is useful when:

- the search space is large
- a perfect evaluation function is hard to design
- we want a flexible time/iteration budget

## Four Steps Of MCTS

### 1. Selection

Starting from the root, the algorithm repeatedly chooses the child with the best UCT score until it reaches:

- a node with untried moves, or
- a terminal node

### 2. Expansion

If the node is not terminal and still has untried legal moves, one move is expanded into a new child node.

### 3. Simulation

From the new node, the algorithm plays a rollout using a lightweight policy until:

- the game ends, or
- a rollout depth limit is reached

### 4. Backpropagation

The simulation result is propagated back through the visited nodes by updating:

- visit count
- accumulated value

## UCT Formula

This project uses UCT (Upper Confidence Bound applied to Trees):

```text
UCT = (w_i / n_i) + c * sqrt(ln(N) / n_i)
```

Where:

- `w_i`: accumulated value of child `i`
- `n_i`: visit count of child `i`
- `N`: visit count of the parent
- `c`: exploration constant

Interpretation:

- the first term favors moves that have performed well
- the second term favors moves that have been explored less often

So UCT balances exploitation and exploration.

## Node Structure

The node class is implemented in `src/ai/mcts_node.py`.

Each node stores:

- board state
- parent node
- move leading to this state
- child list
- visit count
- total value
- untried legal moves

## Implementation In This Project

The agent is implemented in `src/ai/mcts_agent.py`.

Supported modes:

- fixed iteration budget
- fixed time budget per move

Configurable parameters:

- `iterations`
- `time_budget`
- `exploration_constant`
- `rollout_depth`

## Rollout Policy

The rollout is not purely uniform random. It gives preference to:

- promotions
- checking moves
- captures

This keeps the implementation simple while giving slightly more reasonable simulations than a completely random policy.

If the rollout depth limit is reached before terminal state, the project converts the heuristic board evaluation into a soft reward between 0 and 1.

## Reward Design

Simulation outcomes are mapped as follows:

- Win = 1
- Draw = 0.5
- Loss = 0

Values are stored from the perspective of the player who just moved into the node. This makes child selection consistent in alternating turns.

## Strengths

- flexible with iteration or time budgets
- does not depend entirely on deep fixed-depth search
- easy to compare experimentally against Alpha-Beta

## Weaknesses

- less deterministic than Alpha-Beta
- rollout quality strongly affects performance
- may choose strange moves if the rollout budget is too small

## Why It Fits The Homework

This implementation clearly demonstrates the full MCTS pipeline:

- selection
- expansion
- simulation
- backpropagation

It is also practical for benchmarking because the time/iteration budget is easy to control.
