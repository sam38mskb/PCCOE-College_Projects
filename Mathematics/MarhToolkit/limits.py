
from sympy import symbols, sympify, limit


def calculate_limit(function_input, point_input):
    try:
        x = symbols("x")
        function = sympify(function_input, locals={"x": x})
        point = sympify(point_input, locals={"x": x})

        return limit(function, x, point)

    except Exception as error:
        raise ValueError(
            "Could not calculate the limit. Check the function and point."
        ) from error



