
from sympy import symbols, sympify, diff


def calculate_derivative(function_input, order_input):
    try:
        x = symbols("x")
        function = sympify(function_input, locals={"x": x})
        order = int(order_input)

        if order < 1:
            raise ValueError("Order must be a positive integer.")

        return diff(function, x, order)

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(
            "Invalid function or order. Enter a valid positive integer."
        ) from error
