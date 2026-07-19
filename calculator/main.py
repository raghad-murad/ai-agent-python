import sys
from pkg.calculator import Calculator
from pkg.render import format_json_output

# CLI entry point: takes a math expression as an argument, evaluates it, and prints the result as JSON

def main() -> None:

    calculator = Calculator()

    # If no expression provided, then show usage instructions
    if len(sys.argv) <= 1:
        print("Calculator App")
        print('Usage: python main.py "<expression>"')
        print('Example: python main.py "3 + 5"')
        return

    # Join all CLI args so both "3 + 5" and 3 + 5 work
    expression = " ".join(sys.argv[1:])
    try:
        result = calculator.evaluate(expression)
        if result is not None:
            to_print = format_json_output(expression, result)
            print(to_print)
        else:
            print("Error: Expression is empty or contains only whitespace.")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()