import random
import heapq
import math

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
    if guided_action in next_actions:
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

def compare_target(state, y, ratio=False):
    count = 0
    for idx, stack in enumerate(state[1]):
        if len(stack) == 1 and stack[0] == y[idx]:
            count += 1
    if ratio is False:
        return count == len(y)
    return count / len(y)

def best_of_n_sample(x, y, p, max_len=8, guidance_prob=0.8):
    state = initialize_program(x)
    #for i in range(max_len):
    while len(state[0]) < max_len:
        action = sample_single_guidance(legal_actions(state), get_guided_action(state, p), prob=guidance_prob)
        state = next_state(state, action, x)
        if compare_target(state, y):
            return state
    return None

def best_first_search(x, y, p, max_len=8, guidance_prob=0.8):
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
        guided_action = get_guided_action(state, p)
        probs = dist_single_guidance(actions, guided_action, prob=guidance_prob)
        for action in actions:
            prob = probs[actions.index(action)]
            state_ = next_state(state, action, x)
            heapq.heappush(min_heap, (neg_logprob - math.log(prob), state_))
    return None


if __name__ == '__main__':
    p = ["PUSH_X", "PUSH_2", "MUL", "PUSH_1", "ADD"]
    x = [1, 3, 5, 7, 9]
    #y = [3, 7, 11]
    state = execute_program(p, x)
    y = program_outputs(state)
    print("program:")
    print(p)
    print("input:")
    print(x)
    print()

    print("[best of n]")
    for i in range(1, 10):
        guidance_prob = i/10.
        count = 0
        saved_state = None
        for i in range(100):
            state = best_of_n_sample(x, y, p, guidance_prob=guidance_prob)
            if state is not None:
                count += int(compare_target(state, y))
                saved_state = state
        print("guidance_prob:", guidance_prob)
        print("best_of_n:", count, "out of 100")
        print(saved_state)
    print()

    print("[best first search]")
    for i in range(1, 10):
        guidance_prob = i/10.
        state = best_first_search(x, y, p, guidance_prob=guidance_prob)
        print("guidance_prob:", guidance_prob)
        print("best first search:")
        print(state)
