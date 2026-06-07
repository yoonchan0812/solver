#!/usr/bin/env python3
import ast
import sys
from pathlib import Path


class ExpressionEvaluator(ast.NodeVisitor):
    def visit(self, node):
        if isinstance(node, ast.Expression):
            return self.visit(node.body)
        return super().visit(node)

    def visit_BinOp(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        if isinstance(node.op, ast.FloorDiv):
            return left // right
        if isinstance(node.op, ast.Mod):
            return left % right
        if isinstance(node.op, ast.Pow):
            return left ** right
        raise ValueError(f"Unsupported binary operator: {ast.dump(node.op)}")

    def visit_UnaryOp(self, node):
        operand = self.visit(node.operand)
        if isinstance(node.op, ast.UAdd):
            return +operand
        if isinstance(node.op, ast.USub):
            return -operand
        raise ValueError(f"Unsupported unary operator: {ast.dump(node.op)}")

    def visit_Constant(self, node):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"Unsupported constant type: {type(node.value).__name__}")

    def visit_Name(self, node):
        raise ValueError(f"Invalid expression: name '{node.id}' is not allowed")

    def generic_visit(self, node):
        raise ValueError(f"Invalid expression: {type(node).__name__}")


EVALUATOR = ExpressionEvaluator()


def safe_eval(expression: str) -> float:
    parsed = ast.parse(expression, mode="eval")
    return EVALUATOR.visit(parsed)


def evaluate_line(expression: str) -> str:
    expression = expression.strip()
    if not expression:
        return ""

    try:
        result = safe_eval(expression)
    except (SyntaxError, ValueError, ZeroDivisionError):
        return "N/A"

    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return str(result)


def process_file(file_path: Path) -> None:
    text = file_path.read_text(encoding="utf-8")
    expressions = [line.strip() for line in text.splitlines() if line.strip()]
    if not expressions:
        raise SystemExit("Input file is empty")

    results = [evaluate_line(expression) for expression in expressions]
    output_path = file_path.with_name("output.txt")
    output_path.write_text("\n".join(results) + "\n", encoding="utf-8")
    print(f"Results written to: {output_path}")


def process_expression(args: list[str]) -> None:
    expression = " ".join(args).strip()
    if not expression:
        raise SystemExit("No expression provided")
    print(evaluate_line(expression))


def usage() -> None:
    print("Usage:")
    print("  solver.py '<expression>'")
    print("  solver.py <testcase-file>")
    sys.exit(1)


def main() -> None:
    if len(sys.argv) < 2:
        usage()

    arg = sys.argv[1]
    path = Path(arg)
    if len(sys.argv) == 2 and path.is_file():
        process_file(path)
    else:
        process_expression(sys.argv[1:])


if __name__ == "__main__":
    main()
