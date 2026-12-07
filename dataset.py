import sys, random, json
from search import Budget, best_first_search, execute_program, initialize_program, legal_actions, next_state, program_outputs

def random_program(x, length):
    state = initialize_program(x)
    for _ in range(length):
        state = next_state(state, random.choice(legal_actions(state)), x)
    for s in state[1]:
        if len(s) != 1:
            return None # program needs to end with single value
    return state[0]

def make_decoys(program, x, n_decoys):
    d = [None] * len(program) # None for d means follow the guidance
    for i, step in enumerate(random.sample(range(len(program)), 3)):
        legal = legal_actions(execute_program(program[:step], x))
        decoy = random.choice([a for a in legal if a != program[step]])
        if i < n_decoys:
            d[step] = decoy
    return d

def difficulty(x, y, program, budget_limit):
    # run best-first search to figure out budget spent (difficulty)
    budget = Budget(budget_limit)
    solved = best_first_search(x, y, program, max_len=len(program), guidance_prob=None, budget=budget)
    return budget.count, solved is not None

def generate_tasks(n_tasks, budget_limit, n_decoys):
    tasks = []
    while len(tasks) < n_tasks:
        x = random.sample(range(-5, 6), random.randint(5, 10)) # input values
        program = random_program(x, random.randint(4, 8))
        if program is None:
            continue
        y = program_outputs(execute_program(program, x, raw_state=True))
        if len(set(y)) < 2: # identical output for any input
            continue
        count, solved = difficulty(x, y, program, budget_limit)
        tasks.append({"program": program, "x": x, "y": y, "budget": count, "solved": solved,
                      "d": make_decoys(program, x, n_decoys)})
    return tasks

def make_dataset(n_tasks, budget_limit, n_decoys):
    task_pool = generate_tasks(int(n_tasks * 1.5), budget_limit, n_decoys)
    task_pool.sort(key=lambda x: x["budget"])
    size = len(task_pool) // 3
    n_per_difficulty = n_tasks // 3
    # split into easy, medium and hard tasks
    tasks = []
    for t in random.sample(task_pool[:size], n_per_difficulty):
        tasks.append({**t, "difficulty": "easy"})
    for t in random.sample(task_pool[size:size*2], n_per_difficulty):
        tasks.append({**t, "difficulty": "medium"})
    for t in random.sample(task_pool[size*2:], n_per_difficulty):
        tasks.append({**t, "difficulty": "hard"})
    return tasks

if __name__ == "__main__":
    # Usage: python3 dataset.py [n_tasks] [budget] [n_decoys]
    n_tasks = int(sys.argv[1])
    budget_limit = int(sys.argv[2])
    n_decoys = int(sys.argv[3]) # between 0 and 3
    random.seed(0)
    tasks = make_dataset(n_tasks, budget_limit, n_decoys)
    json.dump(tasks, open(f"dataset_k{n_decoys}.json", "w"))
