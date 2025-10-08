# pop_planner.py
# Simple Partial-Order / backward-style planner (deterministic, user-input)
# Actions are predefined; user provides initial state and goals (comma-separated).
# The planner will try to find a sequence of actions that achieves the goals.

actions = {
    "go_store":   {"pre": ["at_home"],   "add": ["at_store"],   "del": ["at_home"]},
    "buy_milk":   {"pre": ["at_store"],  "add": ["have_milk"],  "del": []},
    "drink_milk": {"pre": ["have_milk"], "add": ["not_thirsty"],"del": ["have_milk"]},
    "buy_bread":  {"pre": ["at_store"],  "add": ["have_bread"],  "del": []},
    "return_home":{"pre": ["at_store"],  "add": ["at_home"],    "del": ["at_store"]}
}

def apply_action(state_set, eff):
    new = set(state_set)
    for d in eff.get("del", []):
        new.discard(d)
    for a in eff.get("add", []):
        new.add(a)
    return new

def achieve(goal, state, plan, actions, visited_goals, trace=False):
    """
    Try to achieve a single goal (backward search).
    Returns (success, new_state, new_plan).
    visited_goals is a set used to avoid infinite recursion on the same goal chain.
    """
    if goal in state:
        return True, state, plan

    if goal in visited_goals:
        return False, state, plan

    # try each action that can add the desired goal
    for action_name, eff in actions.items():
        if goal in eff.get("add", []):
            if trace:
                print(f"> Trying action '{action_name}' to achieve '{goal}'")
            # we must achieve all preconditions first
            new_visited = visited_goals | {goal}
            ok, st_after_pre, plan_after_pre = achieve_all(eff.get("pre", []), state, plan, actions, new_visited, trace)
            if ok:
                # apply action (if not already in plan)
                if action_name not in plan_after_pre:
                    plan_after_pre = plan_after_pre + [action_name]
                new_state = apply_action(st_after_pre, eff)
                if trace:
                    print(f"  -> Action '{action_name}' applied. State now: {sorted(new_state)}. Plan: {plan_after_pre}")
                return True, new_state, plan_after_pre
    # no action could achieve this goal
    if trace:
        print(f"> Failed to achieve goal '{goal}' from state {sorted(state)}")
    return False, state, plan

def achieve_all(goals, state, plan, actions, visited_goals, trace=False):
    """
    Ensure all goals in `goals` are present in state, planning actions as needed.
    Returns (success, new_state, new_plan).
    """
    state_curr = set(state)
    plan_curr = list(plan)
    for g in goals:
        if g in state_curr:
            continue
        ok, state_curr, plan_curr = achieve(g, state_curr, plan_curr, actions, visited_goals, trace)
        if not ok:
            return False, state, plan
    return True, state_curr, plan_curr

def pop_plan(initial_state, goal_state, actions, trace=False):
    ok, final_state, plan = achieve_all(goal_state, set(initial_state), [], actions, set(), trace)
    return ok, final_state, plan

def parse_list_input(s):
    return [tok.strip() for tok in s.split(",") if tok.strip()]

if __name__ == "__main__":
    print("=== Partial Order Planning (POP) — deterministic planner ===")
    print("Available atomic facts you can use (examples): at_home, at_store, have_milk, have_bread, not_thirsty")
    print("Available actions:", ", ".join(actions.keys()))
    init = input("Enter initial state : ").strip()
    goals = input("Enter goal(s) : ").strip()
    trace_input = input("Show planning trace? (y/n): ").strip().lower()
    trace = trace_input == "y"

    initial_state = parse_list_input(init)
    goal_state = parse_list_input(goals)

    success, final_state, plan = pop_plan(initial_state, goal_state, actions, trace)

    if success:
        print("\nPlan found:")
        for i, a in enumerate(plan, 1):
            print(f"  {i}. {a}")
        print("Final state:", sorted(final_state))
    else:
        print("\nNo valid plan found. Try different goals or initial states.")
