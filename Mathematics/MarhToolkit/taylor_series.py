
from sympy import symbols, sympify, series


def calculate_series(function_input, point_input, order_input):
    try:
        x = symbols("x")
        function = sympify(function_input, locals={"x": x})
        point = sympify(point_input, locals={"x": x})
        order = int(order_input)

        if order < 1:
            raise ValueError("Series order must be a positive integer.")

        return series(function, x, point, order)

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(
            "Could not calculate the series. Check all inputs."
        ) from error
