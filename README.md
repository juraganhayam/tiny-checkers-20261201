# Tiny Checkers Engine

Checkers (English draughts) in 4,079 bytes of Python 3, stdlib only.
Negamax with alpha-beta + PVS, fixed node budget (deterministic),
capture quiescence, transposition table, piece-square evaluation.
Plays via the contest env: POST /game, POST /move.
