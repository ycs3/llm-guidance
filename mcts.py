import math
import random

def legal_actions(state):
    return ["MUL_2", "ADD_1", "SUB_1"]

def ucb1(parent, child, c=1.41):
    return child.score / child.visits + c * math.sqrt(math.log(parent.visits) / child.visits)

# calculates next state after taking action
def next_state(state, action):
    if action == "MUL_2":
        return [(s*2) for s in state]
    if action == "ADD_1":
        return [(s+1) for s in state]
    if action == "SUB_1":
        return [(s-1) for s in state]
    assert False

def random_policy(state):
    return random.choice(legal_actions(state))

def rollout(state, policy, target_value, max_len=5):
    if state == target_value:
        return 1
    rollout_len = 0
    while rollout_len < max_len and len(legal_actions(state)) > 0:
        action = policy(state)
        state = next_state(state, action)
        if state == target_value:
            return 1
        rollout_len += 1
    return 0

class Node:
    def __init__(self, state, parent=None, action=None, depth=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.children = []
        self.untried = legal_actions(state)
        random.shuffle(self.untried) # uniform prior
        self.visits = 0
        self.score = 0
        self.depth = depth

def is_terminal(node, target, max_program_len):
    return node.state == target or node.depth >= max_program_len

def mcts(state, target, num_simulations=100, max_program_len=5):
    root = Node(state)
    for _ in range(num_simulations):
        node = root
        while not is_terminal(node, target, max_program_len) and len(node.untried) == 0 and len(node.children) > 0:
            node = max(node.children, key=lambda child: ucb1(node, child))
        if not is_terminal(node, target, max_program_len) and len(node.untried) > 0:
            action = node.untried.pop()
            node.children.append(Node(next_state(node.state, action), node, action, node.depth+1))
            node = node.children[-1]
        if node.state == target:
            score = 1
        elif node.depth >= max_program_len:
            score = 0
        else:
            score = rollout(node.state, random_policy, target, max_len=max_program_len-node.depth)
        while node:
            node.visits += 1
            node.score += score
            node = node.parent
    return max(root.children, key=lambda child: child.visits).action

if __name__ == '__main__':
    inp = [1,2,3]
    tgt = [3,5,7]
    program_len = 5
    turn = 0
    while turn < program_len and inp != tgt:
        remaining = program_len - turn
        act = mcts(inp, tgt, max_program_len=remaining)
        inp = next_state(inp, act)
        turn += 1