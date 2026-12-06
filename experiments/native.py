"""Optional CPython-compatible search kernel for the experiment runners.

Build with python -m experiments.native. Experiments use the local library
when present and fall back to the Python agents otherwise.
"""
import argparse
import ctypes as ct
import os
from pathlib import Path
import shutil
import subprocess
import sys
from functools import lru_cache

from src.agents.mcts.mcts import MCTSAgent
from src.agents.mcts.node import Node

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / ".build" / ("search.dll" if os.name == "nt" else "search.so")
POLICIES = ("random", "heuristic", "eps_greedy")
VARIANTS = ("standard", "no_sqrt", "no_ln", "decaying_c", "tuned", "bias")


class RootRow(ct.Structure):
    _fields_ = [("move", ct.c_int), ("visits", ct.c_int), ("reward", ct.c_double)]


@lru_cache(maxsize=1)
def kernel():
    library = ct.CDLL(str(LIB))
    fn = library.search
    fn.argtypes = [ct.POINTER(ct.c_ubyte), ct.c_int, ct.c_int, ct.c_int, ct.c_int,
                   ct.c_double, ct.c_int, ct.c_int, ct.POINTER(ct.c_uint32),
                   ct.POINTER(RootRow), ct.POINTER(ct.c_int), ct.POINTER(ct.c_double)]
    fn.restype = ct.c_int
    return fn


class BenchmarkMCTS(MCTSAgent):
    """Expose the root and its children, the only tree data used by experiments."""

    def __init__(self, iterations, c, select_by, seed, policy="random", variant="standard"):
        super().__init__(iterations=iterations, c=c, select_by=select_by, seed=seed)
        self.policy = POLICIES.index(policy)
        self.variant = VARIANTS.index(variant)

    def choose_move(self, game):
        if game.is_terminal():
            raise ValueError("Game is already over.")
        state = (ct.c_uint32 * 625)(*self.rng.getstate()[1])
        board = (ct.c_ubyte * len(game.board))(*game.board)
        children = (RootRow * len(board))()
        length, reward = ct.c_int(), ct.c_double()
        self.node_count = kernel()(board, game.size, game.win_len, game.current_player,
                                   self.iterations, self.c, self.policy, self.variant, state,
                                   children, ct.byref(length), ct.byref(reward))
        if self.node_count < 1:
            raise ValueError("Unsupported board or invalid search budget")
        self.rng.setstate((3, tuple(state), None))
        self.root = Node(player=3 - game.current_player)
        self.root.N, self.root.W = self.iterations, reward.value
        for row in children[:length.value]:
            child = Node(move=row.move, parent=self.root, player=game.current_player)
            child.N, child.W = row.visits, row.reward
            self.root.children.append(child)
        return self.best_child().move


def enabled():
    return LIB.is_file() and os.environ.get("AI_G1_PYTHON_ONLY") != "1"


def build(compiler=None):
    compiler = compiler or shutil.which("clang") or shutil.which("gcc") or shutil.which("zig")
    if not compiler:
        raise SystemExit("Pass --compiler with the path to Clang, GCC or Zig.")
    command = [compiler]
    if Path(compiler).stem.lower() == "zig":
        command.append("cc")
    LIB.parent.mkdir(exist_ok=True)
    command += ["-std=c11", "-O3", "-march=native", "-ffp-contract=off", "-shared"]
    if os.name != "nt":
        command.append("-fPIC")
    subprocess.run(command + [str(Path(__file__).with_name("native_search.c")), "-o", str(LIB), "-lm"],
                   check=True)
    print(LIB)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler")
    build(parser.parse_args().compiler)
