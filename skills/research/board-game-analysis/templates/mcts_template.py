"""Game-agnostic MCTS skeleton — verified on the Azul engine (2026-10).

Contract: adapt the four ENGINE functions at the bottom to your engine,
then use `MCTSPlayer.choose(game)` as a per-move strategy. The engine must
offer (Azul equivalents in comments):
  game.clone()                       -> independent deep copy (no shared refs)
  game.apply_pick(p, *act)           -> apply one legal action (strict validate)
  game.is_terminal()                 -> Azul: game.table_empty() (round just closed)
  game.advance_after_move(p)         -> next player index incl. round resolution
  game.play(policy, max_steps)       -> final scores, or None if budget hit
  game.players / game.current        -> state access
Incomplete rollouts (None) consume an iteration but skip all backup: this
template accumulates raw terminal scores, not normalized draw values. If no
rollout completes, choose a legal expanded action without claiming a value.
Keep the SEARCH code as-is: the verified failure modes are all in
selection/backup, documented in the SKILL.md Pitfalls.
"""
from __future__ import annotations
import math
import time


class _Node:
    __slots__ = ("game", "turn", "parent", "children", "untried", "n", "w",
                 "_act")

    def __init__(self, game, turn, parent=None, _act=None):
        self.game = game
        self.turn = turn          # player to move at this node
        self.parent = parent
        self.children = []
        self.untried = []         # legal actions not yet expanded
        self.n = 0
        self.w = [0.0] * game.num_players   # terminal score sums, per player
        self._act = _act

    def ucb_child(self, c, mover):
        """Descend to the child maximizing the MOVER's own terminal score
        (self-interested UCB1). Never called when children is empty.
        An unvisited child wins outright."""
        best, best_v = None, -1e30
        for ch in self.children:
            if not ch.n:
                return ch
            v = ch.w[mover] / ch.n + c * math.sqrt(math.log(self.n) / ch.n)
            if v > best_v:
                best_v, best = v, ch
        return best


def _prune(acts, legal_set_size_threshold=30, doomed=()):
    """Drop doomed actions (e.g. floor-only moves) when the choice set is
    large; never prune below a nonempty set."""
    if len(acts) <= legal_set_size_threshold:
        return acts
    out = [a for a in acts if not any(pred(a) for pred in doomed)]
    return out if out else acts


class MCTSPlayer:
    def __init__(self, time_budget=0.25, ucb_c=math.sqrt(2.0),
                 rollout_policy=None, max_rollout_steps=5000, max_iters=None):
        self.time_budget = time_budget
        self.c = ucb_c
        self.rollout_policy = rollout_policy
        self.max_rollout_steps = max_rollout_steps
        self.max_iters = max_iters  # fixed iteration count: reproducible runs

    def choose(self, game):
        my_id = game.current
        root = _Node(game, my_id)
        root.untried = _prune(self.legal_actions(game, my_id))
        t0 = time.perf_counter()
        iters = 0
        while (iters < self.max_iters
               if self.max_iters is not None
               else time.perf_counter() - t0 < self.time_budget):
            node = root
            # select: descend while the node is FULLY EXPANDED and
            # non-terminal. (Pitfall: 'while children' breaks this — the
            # first child makes the loop descend forever down one path.)
            while True:
                if self.is_terminal(node.game):
                    break
                if node.untried:
                    break
                if not node.children:
                    break
                node = node.ucb_child(self.c, node.turn)
            # expand: materialize ONE untried action (lazy expansion)
            if not self.is_terminal(node.game) and node.untried:
                act = node.untried.pop()
                cg = node.game.clone()
                self.apply_action(cg, node.turn, act)
                child = _Node(cg, self.advance(cg, node.turn),
                              parent=node, _act=act)
                child.untried = _prune(self.legal_actions(cg, child.turn))
                node.children.append(child)
                node = child
            # value: terminal scores, or play out the rest
            if self.is_terminal(node.game):
                ts = [p.score for p in node.game.players]
            else:
                rg = node.game.clone()
                scores = rg.play([self.rollout_policy] * rg.num_players,
                                 max_steps=self.max_rollout_steps)
                if scores is None:
                    iters += 1
                    continue  # budget exhausted: no terminal outcome to back up
                ts = scores
            # backup: accumulate each player's terminal score per node;
            # each node's mover later maximizes its OWN final score
            # (NOT a minimax margin — opponents play fixed heuristics).
            cur = node
            while cur is not None:
                cur.n += 1
                for i, s in enumerate(ts):
                    cur.w[i] += s
                cur = cur.parent
            iters += 1

        if not root.children:
            raise RuntimeError("no legal actions")
        evaluated = [child for child in root.children if child.n]
        if not evaluated:
            return root.children[0]._act  # legal fallback; all values unknown
        return max(evaluated,
                   key=lambda x: (x.w[my_id] / x.n, x.n))._act

    # ---- adapt to your engine (Azul implementation shown in comments) ----
    def legal_actions(self, g, turn):
        # Azul: per factory pile -> whole-color picks; per center color;
        # each with line targets 0..4 (if open) plus floor target 5.
        raise NotImplementedError

    def apply_action(self, g, turn, act):
        # Azul: g.apply_pick(g.players[turn], act[0], act[1], act[2])
        raise NotImplementedError

    def advance(self, g, turn):
        # Azul: if g.table_empty(): (g.end_round() if not g.finished) ;
        #       return g.current else return (turn + 1) % g.num_players
        raise NotImplementedError

    def is_terminal(self, g):
        # Azul: g.table_empty()  (round just closed; end_round resolves it)
        raise NotImplementedError
