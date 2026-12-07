import sys, json, time
from collections import defaultdict
from multiprocessing import Pool

from search import Budget, best_of_n, best_first_search, mcts

GUIDANCE = [0.2, 0.5, 0.8] # reference instruction prob at non-decoy steps
METHODS = { # setup for this experiment
    "best_of_n": (best_of_n, {}),
    "best_first": (best_first_search, {}),
    "mcts": (mcts, {"partial_reward": True, "use_puct": True}),
}

def run(job):
    task, method, guidance_prob, budget_limit, decoy_prob = job
    search_fn, kwargs = METHODS[method]
    budget = Budget(budget_limit)
    d = task.get("d")
    n_decoys = sum(a is not None for a in d) if d else 0
    guidance = {"d": d, "prob": guidance_prob, "decoy_prob": decoy_prob} if n_decoys else guidance_prob
    start = time.time()
    state = search_fn(task["x"], task["y"], task["program"], max_len=len(task["program"]),
                      guidance_prob=guidance, budget=budget, **kwargs)
    return {"id": task["id"], "difficulty": task["difficulty"], "method": method,
            "guidance": guidance_prob, "n_decoys": n_decoys, "solved": state is not None,
            "evals": budget.count, "sec": time.time() - start}

def output_stats(results):
    rows = defaultdict(list)
    for r in results:
        rows[(r["difficulty"], r["method"], r["guidance"])].append(r)
    print("%-10s %-11s %5s %4s %8s %14s %6s" % ("difficulty", "method", "guid", "n", "success", "evals(solved)", "sec"))
    for (difficulty, method, guidance), rs in sorted(rows.items()):
        solved = [r for r in rs if r["solved"]]
        success = 100. * len(solved) / len(rs)
        if solved:
            mean_evals = sum(r["evals"] for r in solved) / len(solved)
        else:
            mean_evals = float("nan")
        mean_sec = sum(r["sec"] for r in rs) / len(rs)
        print("%-10s %-11s %5.1f %4d %7.1f%% %14.0f %6.2f" % (difficulty, method, guidance, len(rs), success, mean_evals, mean_sec))

if __name__ == "__main__":
    # python evaluate.py [dataset.json] [budget] [decoy_prob]
    path = sys.argv[1]
    tasks = json.load(open(path))
    budget = int(sys.argv[2])
    decoy_prob = float(sys.argv[3])
    for i, t in enumerate(tasks):
        t["id"] = i
    jobs = [(t, m, g, budget, decoy_prob) for t in tasks for m in METHODS for g in GUIDANCE]
    with Pool() as pool:  # use multiple cores
        results = pool.map(run, jobs, chunksize=4)
    out = "runs_dp%s_%s" % (decoy_prob, path.split("/")[-1])
    json.dump(results, open(out, "w"), indent=1)
    output_stats(results)
