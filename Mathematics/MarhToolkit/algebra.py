
from sympy import symbols, sympify, factor, simplify, solve


def calculate_algebra(operation, user_input):
    try:
        x = symbols("x")
        expression = sympify(user_input, locals={"x": x})

        if operation == "Factor":
            return factor(expression)
        elif operation == "Simplify":
            return simplify(expression)
        elif operation == "Solve":
            return solve(expression, x)
        else:
            raise ValueError("Unknown algebra operation.")

    except Exception as error:
        raise ValueError(
            "Invalid mathematical expression. Use x as the variable."
        ) from error
