
import ast
from sympy import Matrix


def calculate_matrix(operation, input_a, input_b=""):
    try:
        A = Matrix(ast.literal_eval(input_a))

        if operation == "Determinant":
            return A.det()
        elif operation == "Inverse":
            return A.inv()
        elif operation == "Transpose":
            return A.transpose()
        elif operation == "Trace":
            return A.trace()
        elif operation == "Eigenvalues":
            return A.eigenvals()
        elif operation == "Add":
            B = Matrix(ast.literal_eval(input_b))
            return A + B
        elif operation == "Subtract":
            B = Matrix(ast.literal_eval(input_b))
            return A - B
        elif operation == "Multiply":
            B = Matrix(ast.literal_eval(input_b))
            return A * B
        else:
            raise ValueError("Unknown matrix operation.")

    except Exception as error:
        raise ValueError(
            "Invalid matrix. Check brackets, values, and matrix dimensions."
        ) from error
