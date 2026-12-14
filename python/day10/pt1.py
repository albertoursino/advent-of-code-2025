from pathlib import Path

from pulp import LpMinimize, LpProblem, LpStatus, LpVariable, lpSum

# Process input
machines: list[tuple[list[str], list[list[int]], list[str]]] = []
with (Path(__file__).resolve().parents[2] / "inputs" / "p10.txt").open() as f:
    for line in f:
        sl = line.strip()
        sls = sl.split(" ")
        state = []
        buttons = []
        joltages = []
        for e in sls:
            if "]" in e:
                state = [x for x in e[1 : len(e) - 1]]
            elif "(" in e:
                for x in e.split(" "):
                    buttons.append([int(x) for x in e[1 : len(e) - 1] if x != ","])
            else:
                joltages = [x for x in e[1 : len(e) - 1] if x != ","]
        machines.append((state, buttons, joltages))

result = 0.0

for m in machines:
    final_state = m[0]
    buttons = m[1]

    # Define the integer linear programming problem
    problem = LpProblem("Integer_System_Solver", LpMinimize)

    # Define the variables of the problem -> ith-variable == coefficient ith-button
    variables = []
    for i in range(len(buttons)):
        variables.append(LpVariable(f"x{i}", cat="Integer", lowBound=0))

    # Define the objective of the ILP problem
    problem += lpSum(variables), "Minimize Total Presses"

    # Define k_i variables *before* the constraint loop (one for each state)
    k_variables = []
    for i in range(len(final_state)):
        # k_i must be a non-negative integer (it counts pairs of presses)
        k_variables.append(LpVariable(f"k_{i}", cat="Integer", lowBound=0))

    # Create the system equations
    for i, s in enumerate(final_state):
        coefs = []
        for j, b in enumerate(buttons):
            if i in b:  # if the jth-button switches the state at i
                coefs.append(variables[j])

        k_i = k_variables[i]

        if s == ".":
            problem += lpSum(coefs) == k_i * 2, f"Constraint_Eq{i}_Even"
        else:
            problem += lpSum(coefs) == k_i * 2 + 1, f"Constraint_Eq{i}_Odd"

    # print("--- Generated ILP Problem ---")
    # print(problem)
    problem.solve()

    # Check the status of the solution
    status = LpStatus[problem.status]

    if status == "Optimal":
        # Iterate through the list of variables
        for j, var in enumerate(variables):
            # The .varValue attribute holds the numerical result
            press_count = var.varValue
            if press_count is None:
                raise RuntimeError(f"Optimal solution has no value for {var.name}.")

            result += press_count

        #     # Print only the buttons that need to be pressed (count > 0)
        #     if press_count != 0:
        #         print(f"Button {j} (Variable {var.name}) must be pressed: {int(press_count)} times")

        # # If all press counts are 0, the initial state was already the final state
        # if all(var.varValue == 0 or var.varValue is None for var in variables):
        #     print("All button press counts are zero. The initial state already matches the final state.")

print(int(result))
