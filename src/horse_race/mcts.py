"""MCTS-UCT chọn nước đi và lấy mẫu xác suất ở các lượt gieo xúc xắc."""

import math
import random
from dataclasses import dataclass, field

from src.agents.base import Agent

from .rules import DICE_FACES, RaceState
from .search import distinct_moves, evaluate


@dataclass(slots=True)
class Node:
    state: RaceState
    untried: list[int] = field(default_factory=list)
    children: dict[int, "Node"] = field(default_factory=dict)
    visits: int = 0
    value_sum: float = 0.0

    @classmethod
    def create(cls, state):
        return cls(state, list(distinct_moves(state)))


class RaceMCTSAgent(Agent):
    name = "MCTS-UCT"

    def __init__(self, iterations=200, c=1.4, rollout_turns=32, greedy_rollout=False, seed=None):
        if type(iterations) is not int or iterations < 1:
            raise ValueError("Số vòng mô phỏng phải là số nguyên dương.")
        if type(rollout_turns) is not int or rollout_turns < 1:
            raise ValueError("Giới hạn mô phỏng phải là số nguyên dương.")
        if not math.isfinite(c) or c < 0:
            raise ValueError("Hệ số khám phá phải hữu hạn và không âm.")
        self.iterations = iterations
        self.c = c
        self.rollout_turns = rollout_turns
        self.greedy_rollout = greedy_rollout
        self.rng = random.Random(seed)
        self.root = None
        self.nodes = 0

    def choose_move(self, state):
        root = Node.create(state)
        if not root.untried:
            raise ValueError("Hãy gieo xúc xắc trước khi chọn nước.")
        self.root = root
        self.nodes = 1
        for _ in range(self.iterations):
            path = self._select_path(root)
            value = self._rollout(path[-1].state, root.state.player)
            for node in path:
                node.visits += 1
                node.value_sum += value

        return max(root.children, key=lambda move: root.children[move].visits)

    def _select_path(self, root):
        node = root
        path = [root]
        while not node.state.is_terminal():
            state = node.state
            if state.die == 0:
                # Xúc xắc được lấy mẫu đều, UCT chỉ áp dụng khi người chơi chọn nước.
                face = self.rng.choice(DICE_FACES)
                if face not in node.children:
                    path.append(self._add_child(node, face, state.with_roll(face)))
                    break
                node = node.children[face]
            elif node.untried:
                move = self.rng.choice(node.untried)
                node.untried.remove(move)
                path.append(self._add_child(node, move, state.play(move)))
                break
            else:
                node = max(
                    node.children.values(),
                    key=lambda child: self._uct(child, node, root.state.player),
                )
            path.append(node)
        return path

    def _add_child(self, parent, action, state):
        child = Node.create(state)
        parent.children[action] = child
        self.nodes += 1
        return child

    def _uct(self, child, parent, player):
        mean = child.value_sum / child.visits
        if parent.state.player != player:
            mean = 1 - mean
        return mean + self.c * math.sqrt(math.log(parent.visits) / child.visits)

    def _rollout(self, state, player):
        last_turn = state.turns + self.rollout_turns
        while state.turns < last_turn and not state.is_terminal():
            if state.die == 0:
                state = state.with_roll(self.rng.choice(DICE_FACES))
                continue

            moves = tuple(distinct_moves(state))
            if self.greedy_rollout and len(moves) > 1 and self.rng.random() < 0.8:
                states = (state.play(move) for move in moves)
                state = max(states, key=lambda child: evaluate(child, state.player))
            else:
                state = state.play(self.rng.choice(moves))
        return (1 + evaluate(state, player)) / 2

    def stats(self):
        return {"nodes": self.nodes, "iterations": self.root.visits if self.root else 0}
