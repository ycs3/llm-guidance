import random, heapq, math

# misleading guidance (decoy) probability
DECOY_PROB = 0.9

def legal_actions(state):
    min_stack = min([len(s) for s in state[1]])
    next_actions = ["PUSH_X", "PUSH_-1", "PUSH_0", "PUSH_1", "PUSH_2"]
    if min_stack >= 1:
        next_actions.extend(["NEG", "DUP"])
    if min_stack >= 2:
        next_actions.extend(["ADD", "SUB", "MUL"])
    return next_actions

# calculates next state after taking action
# state = tuple (current program, current stack for each input)
# action = one of ["PUSH_X", "PUSH_-1", "PUSH_0", "PUSH_1", "PUSH_2", "ADD", "SUB", "MUL", "NEG", "DUP"]
# x = input (list)
def next_state(state, action, x):
    state = (state[0].copy(), [stack.copy() for stack in state[1]])
    state[0].append(action)
    if action == "PUSH_X":
        for idx, stack in enumerate(state[1]):
            stack.append(x[idx])
        return (state[0], state[1])
    elif action == "PUSH_-1":
        for stack in state[1]:
            stack.append(-1)
    elif action == "PUSH_0":
        for stack in state[1]:
            stack.append(0)
    elif action == "PUSH_1":
        for stack in state[1]:
            stack.append(1)
    elif action == "PUSH_2":
        for stack in state[1]:
            stack.append(2)
    elif action == "ADD":
        for stack in state[1]:
            right, left = stack.pop(), stack.pop() # reverse polish
            stack.append(left + right)
    elif action == "SUB":
        for stack in state[1]:
            right, left = stack.pop(), stack.pop() # reverse polish
            stack.append(left - right)
    elif action == "MUL":
        for stack in state[1]:
            right, left = stack.pop(), stack.pop() # reverse polish
            stack.append(left * right)
    elif action == "NEG":
        for stack in state[1]:
            val = stack.pop()
            stack.append(-val)
    elif action == "DUP":
        for stack in state[1]:
            val = stack.pop()
            stack.append(val)
            stack.append(val)
    else:
        assert False
    return state[0], state[1]

# budget counter, count for each evaluate()
class BudgetExhausted(Exception):
    pass

class Budget:
    def __init__(self, limit=50000):
        self.limit = limit
        self.count = 0

    def incr(self):
        if self.count >= self.limit:
            raise BudgetExhausted
        self.count += 1

def evaluate(state, action, x, budget):
    budget.incr()
    return next_state(state, action, x)

def initialize_program(x):
    stack = [[] for _ in range(len(x))]
    state = ([], stack)
    return state

def program_outputs(state):
    ret = []
    for stack in state[1]:
        if len(stack) == 1:
            ret.append(stack[0])
        else:
            ret.append(None)
    return ret

def execute_program(program, x, raw_state=True):
    state = initialize_program(x)
    for action in program:
        state = next_state(state, action, x)
    if raw_state is True:
        return state
    return program_outputs(state)

def dist_single_guidance(next_actions, guided_action, prob=0.8):
    # if prob is None, sample uniform
    if prob is not None and guided_action in next_actions:
        probs = [(1. - prob)/(len(next_actions) - 1) for _ in range(len(next_actions))]
        probs[next_actions.index(guided_action)] = prob
    else: # uniform
        probs = [1./len(next_actions) for _ in range(len(next_actions))]
    return probs

# sample action with guidance with guided_action as prob, otherwise uniform
def sample_single_guidance(next_actions, guided_action, prob=0.8):
    probs = dist_single_guidance(next_actions, guided_action, prob)
    action = random.choices(next_actions, weights=probs, k=1)[0]
    return action

def get_guided_action(state, p):
    def state_follows_guidance(state, p):
        if state[0] == p[:len(state[0])]:
            return True
        return False
    guided_action = None
    if state_follows_guidance(state, p) and len(p) > len(state[0]):
        guided_action = p[len(state[0])]
    return guided_action


# guidance can be None (uniform), guidance_prob, or
# {"d": [decoy sequence], "prob": guidance_prob, "decoy_prob": decoy_prob (optional)}
def action_probs(state, actions, p, guidance):
    d, prob = (guidance["d"], guidance["prob"]) if isinstance(guidance, dict) else (None, guidance)
    guided_action = get_guided_action(state, p)
    decoy = d[len(state[0])] if d is not None and guided_action is not None else None
    if decoy is None:
        return dist_single_guidance(actions, guided_action, prob=prob)
    decoy_prob = guidance.get("decoy_prob", DECOY_PROB)
    probs = [decoy_prob if a == decoy else ((1.-decoy_prob) / (len(actions)-1)) for a in actions]
    return probs

def sample_action(state, p, guidance):
    actions = legal_actions(state)
    return random.choices(actions, weights=action_probs(state, actions, p, guidance), k=1)[0]

def compare_target(state, y, ratio=False):
    count = 0
    for idx, stack in enumerate(state[1]):
        if len(stack) == 1 and stack[0] == y[idx]:
            count += 1
    if ratio is False:
        return count == len(y)
    return count / len(y)

# samples single program
def best_of_n_sample(x, y, p, budget, max_len=8, guidance_prob=0.8):
    state = initialize_program(x)
    while len(state[0]) < max_len:
        action = sample_action(state, p, guidance_prob)
        state = evaluate(state, action, x, budget)
        if compare_target(state, y):
            return state
    return None

# samples programs until task solved or budget runs out
def best_of_n(x, y, p, max_len=8, guidance_prob=0.8, budget=None):
    budget = Budget() if budget is None else budget
    try:
        while True:
            state = best_of_n_sample(x, y, p, budget, max_len=max_len, guidance_prob=guidance_prob)
            if state is not None:
                return state
    except BudgetExhausted:
        return None

def best_first_search(x, y, p, max_len=8, guidance_prob=0.8, budget=None):
    budget = Budget() if budget is None else budget
    min_heap = []
    state = initialize_program(x)
    heapq.heappush(min_heap, (0., state))

    while len(min_heap) > 0:
        neg_logprob, state = heapq.heappop(min_heap)
        if compare_target(state, y):
            return state
        if len(state[0]) >= max_len:
            continue
        actions = legal_actions(state)
        probs = action_probs(state, actions, p, guidance_prob)
        for action in actions:
            prob = probs[actions.index(action)]
            if prob <= 0.:  # no need to expand
                continue
            try:
                state_ = evaluate(state, action, x, budget)
            except BudgetExhausted:
                # no more evaluations: check what is already queued, most likely first
                for _, queued in sorted(min_heap):
                    if compare_target(queued, y):
                        return queued
                return None
            heapq.heappush(min_heap, (neg_logprob - math.log(prob), state_))
    return None

def ucb1(parent, child, c=1.41):
    return child.score / child.visits + c * math.sqrt(math.log(parent.visits) / child.visits)

def puct(parent, child, c=1.41):
    q = child.score / child.visits if child.visits else 0.
    return q + c * child.prior * math.sqrt(parent.visits) / (1 + child.visits)

# calculate partial reward between 0 and 1
def closeness(state, y):
    total = 0.
    for stack, target in zip(state[1], y):
        if stack:
            total += 1. / (1. + abs(stack[-1] - target))
    return total / len(y)

# returns (reward, solved_state), solved_state=None unless target was reached
# with partial_reward=True, failed rollout scores the best closeness (less than 1)
def rollout(state, policy, x, target_value, program, budget, max_len=5, guidance_prob=0.8, partial_reward=False):
    if compare_target(state, target_value):
        return 1, state
    best = 0.99 * closeness(state, target_value) if partial_reward else 0
    rollout_len = 0
    while rollout_len < max_len and len(legal_actions(state)) > 0:
        action = policy(state, program, guidance_prob)
        state = evaluate(state, action, x, budget)
        if compare_target(state, target_value):
            return 1, state
        if partial_reward:
            best = max(best, 0.99 * closeness(state, target_value))
        rollout_len += 1
    return best, None

class Node:
    def __init__(self, state, parent=None, action=None, depth=0, prior=1.):
        self.state = state
        self.parent = parent
        self.action = action
        self.children = []
        self.untried = legal_actions(state)
        random.shuffle(self.untried) # uniform prior
        self.visits = 0
        self.score = 0
        self.depth = depth
        self.prior = prior # for PUCT: P(action | parent state)

# PUCT needs every child prior up front, so create all children at once
def expand_all(node, x, target, p, guidance_prob, budget):
    solved = None
    actions = legal_actions(node.state)
    probs = action_probs(node.state, actions, p, guidance_prob)
    for action, prob in zip(actions, probs):
        child = Node(evaluate(node.state, action, x, budget), node, action, node.depth+1, prior=prob)
        node.children.append(child)
        if compare_target(child.state, target):
            solved = child.state
    random.shuffle(node.children) # break ties
    node.untried = []
    return solved

def is_terminal(node, target, max_program_len):
    return compare_target(node.state, target) or node.depth >= max_program_len

def random_policy(state):
    return random.choice(legal_actions(state))

def guided_policy(state, p, guidance_prob=0.8):
    return sample_action(state, p, guidance_prob)

def mcts_step(state, x, target, p, budget, num_simulations=100, max_program_len=5, guidance_prob=0.8, partial_reward=False, use_puct=False):
    root = Node(state)
    for _ in range(num_simulations):
        node = root
        if use_puct:
            while not is_terminal(node, target, max_program_len) and (node is root or node.visits > 0):
                if not node.children:
                    solved = expand_all(node, x, target, p, guidance_prob, budget)
                    if solved is not None:
                        return None, solved
                node = max(node.children, key=lambda child: puct(node, child))
        else:
            while not is_terminal(node, target, max_program_len) and len(node.untried) == 0 and len(node.children) > 0:
                node = max(node.children, key=lambda child: ucb1(node, child))
            if not is_terminal(node, target, max_program_len) and len(node.untried) > 0:
                action = node.untried.pop()
                node.children.append(Node(evaluate(node.state, action, x, budget), node, action, node.depth+1))
                node = node.children[-1]
        if compare_target(node.state, target):
            return None, node.state  # solution found in tree
        elif node.depth >= max_program_len:
            score = 0.99 * closeness(node.state, target) if partial_reward else 0
        else:
            score, solved = rollout(node.state, guided_policy, x, target, p, budget, max_len=max_program_len-node.depth, guidance_prob=guidance_prob, partial_reward=partial_reward)
            if solved is not None:
                return None, solved  # solution found in rollout
        while node:
            node.visits += 1
            node.score += score
            node = node.parent
    return max(root.children, key=lambda child: child.visits).action, None

def mcts_episode(x, y, p, budget, max_len=8, guidance_prob=0.8, partial_reward=False, use_puct=False, num_simulations=100):
    state = initialize_program(x)
    turn = 0
    while turn < max_len:
        if compare_target(state, y):
            return state
        remaining = max_len - turn
        action, solved = mcts_step(state, x, y, p, budget, num_simulations=num_simulations, max_program_len=remaining, guidance_prob=guidance_prob, partial_reward=partial_reward, use_puct=use_puct)
        if solved is not None:
            return solved
        state = evaluate(state, action, x, budget)
        turn += 1
    if compare_target(state, y):
        return state
    return None

# restarts episodes until task solved or the budget runs out
def mcts(x, y, p, max_len=8, guidance_prob=0.8, partial_reward=False, use_puct=False, num_simulations=100, budget=None):
    budget = Budget() if budget is None else budget
    try:
        while True:
            state = mcts_episode(x, y, p, budget, max_len=max_len, guidance_prob=guidance_prob, partial_reward=partial_reward, use_puct=use_puct, num_simulations=num_simulations)
            if state is not None:
                return state
    except BudgetExhausted:
        return None

if __name__ == '__main__':
    # test run: python search.py
    p = ["PUSH_X", "PUSH_2", "MUL", "PUSH_1", "ADD"]
    p = ["PUSH_X", "PUSH_1", "ADD", "DUP", "MUL", "PUSH_X", "MUL", "NEG"]
    d = [None, None, "MUL", None, None, "PUSH_0", None, None] # decoy: misleading guidance
    x = [1, 3, 5, 7, 9]
    #y = [3, 7, 11]
    state = execute_program(p, x)
    y = program_outputs(state)
    print("program:")
    print(p)
    print("decoys:")
    print(d)
    print("input:")
    print(x)
    print()

    methods = [
        ("best of n", best_of_n, {}),
        ("best first search", best_first_search, {}),
        ("mcts", mcts, {"partial_reward": True, "use_puct": True}),
    ]
    for name, search, kwargs in methods:
        print(f"[{name}]")
        for i in range(1, 10):
            guidance_prob = i/10.
            budget = Budget(50000)
            #guidance = {"d": d, "prob": guidance_prob}  # run with decoy
            guidance = guidance_prob # run without decoy
            state = search(x, y, p, guidance_prob=guidance, budget=budget, **kwargs)
            print("guidance_prob:", guidance_prob, "evaluations:", budget.count)
            print(None if state is None else state[0])
        print()
