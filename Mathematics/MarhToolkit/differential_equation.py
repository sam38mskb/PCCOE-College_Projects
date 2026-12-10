
from sympy import symbols, sympify, diff, integrate, simplify


def calculate_exact(m_input, n_input):
    try:
        x, y = symbols("x y")

        M = sympify(m_input, locals={"x": x, "y": y})
        N = sympify(n_input, locals={"x": x, "y": y})

        M_y = diff(M, y)
        N_x = diff(N, x)

        if simplify(M_y - N_x) != 0:
            return (
                "THE EQUATION IS NOT EXACT\n\n"
                f"dM/dy = {M_y}\n"
                f"dN/dx = {N_x}"
            )

        # Integrate M with respect to x.
        F = integrate(M, x)

        # Find the missing function that depends on y.
        g_prime = simplify(N - diff(F, y))

        if g_prime.has(x):
            raise ValueError("Could not complete the potential function.")

        g = integrate(g_prime, y)
        solution = simplify(F + g)

        return (
            "THE EQUATION IS EXACT\n\n"
            f"dM/dy = {M_y}\n"
            f"dN/dx = {N_x}\n\n"
            f"GENERAL SOLUTION:\n{solution} = C"
        )

    except Exception as error:
        raise ValueError(
            "Invalid M or N expression. Use x and y as variables."
        ) from error
