"""Verify the official game logs and regenerate the paper's LaTeX tables and figures."""
import argparse
import csv
from collections import defaultdict
from itertools import product
from math import isclose, isfinite
from pathlib import Path
from statistics import mean

from experiments.exp_mcts_correctness import OPPONENTS
from experiments import exp_horse_race as race
from experiments.exp_n_vs_winrate import LOW_ITERS
from src import config
from src.horse_race.rules import MAX_TURNS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/csv"
TABLES = ROOT / "report/tables"
FIGURES = ROOT / "results/figures"
BOARDS = ("3x3", "9x9 (5 quân)")
SHORT = ("3x3", "9x9")
ROLL_BUDGETS = (100, 500, 1000, 2000)
IMPROVED = (("tuned", 1.0), ("tuned", 2.0), ("bias", 1.4), ("control", 0.5))


def read(name):
    with (DATA / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def index(rows, keys):
    result = {tuple(row[k] for k in keys): row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate rows for {keys}")
    return result


def verify_series(name, keys, expected):
    summary = index(read(name), keys)
    games = defaultdict(list)
    for row in read(name + "_games"):
        games[tuple(row[k] for k in keys)].append(row)
    expected = {tuple(map(str, key)) for key in expected}
    if set(summary) != expected or set(games) != expected:
        raise ValueError(f"{name}: missing or unexpected configurations")
    for key, row in summary.items():
        rows = sorted(games[key], key=lambda g: int(g["game"]))
        n = len(rows)
        scores = [float(g["result"]) for g in rows]
        if (n != config.N_GAMES or int(row["games"]) != n or
            [int(g["game"]) for g in rows] != list(range(n)) or
            [int(g["a_first"]) for g in rows] != [int(i % 2 == 0) for i in range(n)] or
            len({int(g["seed"]) for g in rows}) != n or not set(scores) <= {0, 0.5, 1}):
            raise ValueError(f"{name} {key}: invalid game log")
        counts = [scores.count(x) for x in (1, 0.5, 0)]
        if counts != [int(row[k]) for k in ("wins", "draws", "losses")]:
            raise ValueError(f"{name} {key}: W/D/L mismatch")
        for col in ("ms_per_move_a", "ms_per_move_b"):
            if any(not isfinite(float(g[col])) or float(g[col]) <= 0 for g in rows):
                raise ValueError(f"{name} {key}: invalid timing")
        for metric, value in (("win_rate", counts[0]/n), ("score", mean(scores)),
                              ("ms_per_move", mean(float(g["ms_per_move_a"]) for g in rows))):
            if not isclose(float(row[metric]), value, abs_tol=1e-9):
                raise ValueError(f"{name} {key}: {metric} mismatch")
        row["opponent_ms"] = mean(float(g["ms_per_move_b"]) for g in rows)
    return summary


def table(name, headers, rows):
    lines = [r"\begin{tabular}{l" + "r"*(len(headers)-1) + "}", r"\toprule",
             " & ".join(headers) + r" \\", r"\midrule"]
    for row in rows:
        lines.append(" & ".join(map(str, row)) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}"])
    (TABLES / f"{name}.tex").write_text("\n".join(lines)+"\n", encoding="utf-8")


def wdl(row):
    return "/".join(row[k] for k in ("wins", "draws", "losses"))


def horse_race_results():
    settings = [(*race.MATCHES[0], race.DEPTH, 0), (*race.MATCHES[1], 0, race.ITERATIONS)]
    keys = ("challenger", "opponent", "depth", "iterations")
    summaries = verify_series("horse_race", keys, settings)
    games = defaultdict(list)
    for row in read("horse_race_games"):
        if (int(row["dice_seed"]) != config.SEED + int(row["game"]) // 2
                or not 1 <= int(row["rolls"]) <= MAX_TURNS
                or (float(row["result"]) == 0.5 and int(row["rolls"]) != MAX_TURNS)):
            raise ValueError("Invalid horse race seed, roll count, or draw")
        games[row["challenger"]].append(row)
    labels = {"expecti_ab": "Expectiminimax (pruned)", "uniform": "Uniform move",
              "uct_guided": "UCT (guided rollout)", "uct_random": "UCT (random rollout)"}
    lines = []
    by_player = {}
    times = {}
    for a, b, depth, iterations in settings:
        summary = summaries[a, b, str(depth), str(iterations)]
        for side, player in (("a", a), ("b", b)):
            ordered = ("wins", "draws", "losses") if side == "a" else ("losses", "draws", "wins")
            counts = [int(summary[field]) for field in ordered]
            by_player[player] = counts
            rows = games[a]
            decisions = sum(int(row["decisions_" + side]) for row in rows)
            nodes = sum(int(row["nodes_" + side]) for row in rows)
            if decisions <= 0 or ((player == "uniform") != (nodes == 0)):
                raise ValueError(f"Invalid horse race search counters for {player}")
            ms = mean(float(row["ms_per_move_" + side]) for row in rows)
            times[player] = ms
            lines.append([labels[player], "/".join(map(str, counts)), f"{counts[0]/len(rows):.0%}".replace("%", r"\%"),
                          f"{nodes/decisions:.1f}", f"{ms:.2f}" if ms >= 0.01 else r"$<0.01$"])
    table("horse_race", ["Player", "W/D/L", "Win", "Nodes", "ms"], lines)
    probes = read("horse_race_pruning")
    if (sorted(int(r["seed"]) for r in probes) != list(range(config.SEED, config.SEED + 25))
            or any(int(r["pruned_nodes"]) > int(r["plain_nodes"]) or
                   not isclose(float(r["plain_value"]), float(r["pruned_value"]), abs_tol=1e-12) for r in probes)):
        raise ValueError("Invalid depth-three horse race comparison")
    plain, pruned = (sum(int(r[k + "_nodes"]) for r in probes) for k in ("plain", "pruned"))
    return {"HorseGames": sum(map(len, games.values())), "HorseSearchWins": by_player["expecti_ab"][0],
            "HorseGuidedWins": by_player["uct_guided"][0], "HorseProbeCount": len(probes),
            "HorseTimeRatio": f"{times['uct_guided'] / times['uct_random']:.2f}",
            "HorseSameMoves": sum(r["plain_move"] == r["pruned_move"] for r in probes),
            "HorsePlainNodes": f"{plain:,}", "HorsePrunedNodes": f"{pruned:,}",
            "HorseNodeSaving": f"{1 - pruned/plain:.1%}".replace("%", r"\%")}


def generate(figures=True):
    budgets = config.ITERATIONS
    TABLES.mkdir(exist_ok=True)
    cdata = verify_series("mcts_c_values", ("board","c","iterations"), product(BOARDS, config.C_VALUES, budgets))
    correct = verify_series("mcts_correctness", ("opponent","iterations"), product(OPPONENTS, budgets))
    roll = verify_series("rollout_comparison", ("board","policy","iterations"),
                         product(BOARDS, ("heuristic","eps_greedy"), ROLL_BUDGETS))
    match = verify_series("mcts_n_vs_wn_match", ("board","iterations"),
                          [(b,i) for b,its in zip(BOARDS, ((20,100,1000),(20,100,500))) for i in its])
    variants = verify_series("uct_variants", ("board","variant","c","iterations"),
                             product(SHORT, ("no_sqrt","no_ln","decaying_c"), [1.4], [100]))
    improved = verify_series("uct_improvements", ("board","variant","c","iterations"),
                             [(b,v,c,i) for b in SHORT for v,c in IMPROVED for i in (100,500,1000)])
    guarded = verify_series("guarded_match", ("opponent","iterations"), product(OPPONENTS,[100]))
    quality = index(read("mcts_n_vs_wn_quality"), ("iterations","rule"))
    if set(quality) != set(product(map(str,LOW_ITERS),("N","W/N"))) or any(
            int(r["searches"]) != 2000 for r in quality.values()):
        raise ValueError("Incomplete paired root-rule measurements")
    roots = index(read("mcts_root_stats"), ("iterations","move"))
    for it in (20,1000):
        rows = [r for (budget,_),r in roots.items() if int(budget)==it]
        if len(rows) != 5 or sum(int(r["N"]) for r in rows) != it:
            raise ValueError("Incomplete example root")
    proof = read("guarded_proof")
    if {r["side"] for r in proof} != {"1","2"} or any(int(r["terminal_losses"]) for r in proof):
        raise ValueError("Incomplete exhaustive 3x3 check")
    opponents = list(OPPONENTS)
    table("correctness", ["Iterations","Optimal AB","Random"], [
        [i, *[wdl(correct[o,str(i)]) for o in opponents]] for i in budgets])
    table("guarded", ["Side","States","Won","Drawn","Lost"], [
        ["X" if r["side"]=="1" else "O",r["positions"],r["terminal_wins"],r["terminal_draws"],r["terminal_losses"]] for r in proof])
    minimax = read("minimax_vs_ab")
    table("minimax", ["Board","Depth","Minimax","AB","Saved"], [
        [f"{r['board_size']}x{r['board_size']}",r["depth"],r["minimax_nodes"],r["alpha_beta_nodes"],
         f"{1-int(r['alpha_beta_nodes'])/int(r['minimax_nodes']):.1%}".replace("%",r"\%")] for r in minimax])
    for board, tag in zip(BOARDS,SHORT):
        table("c_wdl_"+tag, ["$c$",*map(str,budgets)], [
            [c,*[wdl(cdata[board,str(c),str(i)]) for i in budgets]] for c in config.C_VALUES])
        rows = []
        for it in ROLL_BUDGETS:
            h,e = [roll[board,p,str(it)] for p in ("heuristic","eps_greedy")]
            rows.append([it,wdl(h),wdl(e),f"{float(h['ms_per_move'])/h['opponent_ms']:.2f}",
                         f"{float(e['ms_per_move'])/e['opponent_ms']:.2f}"])
        table("rollout_"+tag, ["Iter.","H W/D/L",r"$\epsilon$ W/D/L","H/R",r"$\epsilon$/R"], rows)
        table("improved_"+tag, ["Challenger","100","500","1000"], [
            [f"{v.title()} {c:g}",*[wdl(improved[tag,v,str(c),str(i)]) for i in (100,500,1000)]] for v,c in IMPROVED])
    table("quality", ["Iter.",r"Opt. $N$",r"Opt. $W/N$",r"Stable $N$",r"Stable $W/N$"], [
        [i,*[f"{float(quality[str(i),r][k]):.3f}" for k in ("optimal_rate","stability") for r in ("N","W/N")]] for i in LOW_ITERS])
    root_rows = []
    for move in sorted({m for _,m in roots}):
        early,late = roots["20",move], roots["1000",move]
        root_rows.append([move,early["W"],early["N"],late["W"],late["N"],f"{float(late['win_rate']):.3f}"])
    table("root",["Move","$W_{20}$","$N_{20}$","$W_{1000}$","$N_{1000}$","Rate"],root_rows)
    table("match", ["Board","Iterations",r"$N$ W/D/L",r"$N$ score"], [
        [board.split()[0],i,wdl(r),f"{float(r['score']):.2f}"] for (board,i),r in match.items()])
    table("variants",["Variant","3x3 W/D/L","9x9 W/D/L"], [
        [label,*[wdl(variants[b,v,"1.4","100"]) for b in SHORT]]
        for v,label in (("no_sqrt","Remove square root"),("no_ln","Remove logarithm"),("decaying_c","Decay $c$"))])
    series = [cdata,correct,roll,match,variants,improved,guarded]
    total = sum(int(r["games"]) for group in series for r in group.values())
    macros = {"TotalGames":total,"GuardAgainstAB":wdl(guarded[opponents[0],"100"]),
              "GuardAgainstRandom":wdl(guarded[opponents[1],"100"])}
    macros.update(horse_race_results())
    (TABLES/"metrics.tex").write_text("".join("\\newcommand{\\"+k+"}{"+str(v)+"}\n" for k,v in macros.items()), encoding="utf-8")
    if figures:
        from experiments.plots import plot_rollout_comparison
        from experiments.plots_mcts import plot_c_vs_iterations, plot_n_vs_wn
        plot_c_vs_iterations(DATA/"mcts_c_values.csv",FIGURES)
        plot_n_vs_wn(DATA/"mcts_n_vs_wn_quality.csv",FIGURES/"mcts_n_vs_wn.png")
        plot_rollout_comparison(DATA/"rollout_comparison.csv",FIGURES)
    print(f"Verified {total} games in {sum(map(len, series))} match configurations.")
    print(f"Verified {macros['HorseGames']} horse races and {macros['HorseProbeCount']} pruning positions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables-only", action="store_true")
    generate(not parser.parse_args().tables_only)
