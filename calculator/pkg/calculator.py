from collections.abc import Callable

# Core calculator logic: evaluates infix math expressions (e.g. "3 + 7 * 2") using two stacks and operator precedence

class Calculator:
    def __init__(self) -> None:

        # Supported operators and the actual math behind each one
        self.operators: dict[str, Callable[[float, float], float]] = {
            "+": lambda a, b: a + b,
            "-": lambda a, b: a - b,
            "*": lambda a, b: a * b,
            "/": lambda a, b: a / b,
        }

        # Higher precedence = evaluated first (* and / before + and -)
        self.precedence: dict[str, int] = {
            "+": 1,
            "-": 1,
            "*": 2,
            "/": 2,
        }

    def evaluate(self, expression: str) -> float | None:

        if not expression or expression.isspace():
            return None
        
        # Tokens must be space-separated: "3 + 5", not "3+5"
        tokens = expression.strip().split()
        return self._evaluate_infix(tokens)

    def _evaluate_infix(self, tokens: list[str]) -> float:

        # Two stacks: one for numbers, one for pending operators
        values: list[float] = []
        operators: list[str] = []

        for token in tokens:
            if token in self.operators:

                # Before pushing a new operator, apply any pending ones with equal or higher precedence
                while (
                    operators
                    and operators[-1] in self.operators
                    and self.precedence[operators[-1]] >= self.precedence[token]
                ):
                    self._apply_operator(operators, values)
                operators.append(token)
            else:
                try:
                    values.append(float(token))
                except ValueError:
                    raise ValueError(f"invalid token: {token}")

        # Apply whatever operators are left
        while operators:
            self._apply_operator(operators, values)

        
        # A valid expression reduces to exactly one final value
        if len(values) != 1:
            raise ValueError("invalid expression")

        return values[0]

    def _apply_operator(self, operators: list[str], values: list[float]) -> None:

        # Pop one operator and its two operands, push the result back
        if not operators:
            return

        operator = operators.pop()
        if len(values) < 2:
            raise ValueError(f"not enough operands for operator {operator}")

        b = values.pop()
        a = values.pop()
        values.append(self.operators[operator](a, b))