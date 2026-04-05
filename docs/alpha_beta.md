# Alpha-Beta Pruning

## Minimax Idea

Chess is a two-player zero-sum game. Minimax models this by assuming:

- White tries to maximize the evaluation score
- Black tries to minimize the evaluation score

At each depth, the algorithm explores legal moves recursively and selects the move that leads to the best outcome under optimal play.

## Why Alpha-Beta Pruning

Plain minimax evaluates every branch up to the search depth. Alpha-beta pruning improves this by skipping branches that cannot affect the final decision.

- `alpha`: the best score the maximizing player can already guarantee
- `beta`: the best score the minimizing player can already guarantee

If `alpha >= beta`, the current branch is pruned.

This makes the search faster while keeping the same final move as full minimax.

## Pseudocode

```text
function alphabeta(node, depth, alpha, beta, maximizing):
    if depth == 0 or node is terminal:
        return evaluate(node)

    if maximizing:
        value = -infinity
        for child in children(node):
            value = max(value, alphabeta(child, depth - 1, alpha, beta, false))
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return value
    else:
        value = +infinity
        for child in children(node):
            value = min(value, alphabeta(child, depth - 1, alpha, beta, true))
            beta = min(beta, value)
            if alpha >= beta:
                break
        return value
```

## Implementation In This Project

The Alpha-Beta agent is implemented in `src/ai/alpha_beta_agent.py`.

Main characteristics:

- recursive minimax with alpha-beta pruning
- configurable search depth
- move ordering to improve pruning
- runtime statistics:
  nodes searched, time taken, best move, score

## Evaluation Function

The heuristic is implemented in `src/ai/evaluation.py`.

It combines:

- Material score
  - Pawn = 100
  - Knight = 320
  - Bishop = 330
  - Rook = 500
  - Queen = 900
  - King = 20000
- Piece-square tables
  Positional bonuses for centralization and safer king placement
- Mobility bonus
  Difference in legal move count between White and Black
- Check bonus / penalty
  Penalizes the side currently in check
- Terminal scores
  Very large values for checkmate, zero for draws

## Move Ordering

To improve pruning effectiveness, moves are sorted so that likely strong moves are searched earlier:

- promotions first
- checking moves early
- captures early
- castling gets a small bonus

Better move ordering usually causes more cutoffs and reduces the number of explored nodes.

## Strengths

- deterministic
- explainable
- efficient at shallow to medium depth
- good fit for classic adversarial search topics in AI coursework

## Weaknesses

- performance depends heavily on the evaluation function
- fixed-depth search can miss long tactical sequences
- search cost grows quickly as depth increases

## Why It Fits The Homework

This implementation is simple enough to understand and document, but complete enough to demonstrate:

- minimax search
- alpha-beta pruning
- heuristic evaluation
- empirical timing and node statistics
