"""Simple calculator application with CLI and GUI options.

Run this module directly to launch the graphical calculator by default.
Use the ``--cli`` flag to run the command-line interface instead.
"""

from __future__ import annotations

import sys
import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

try:  # pragma: no cover - GUI imports are optional at runtime
    import tkinter as tk
    from tkinter import messagebox
except ImportError:  # pragma: no cover - fallback for headless environments
    tk = None
    messagebox = None


NumberList = List[float]
OperationFunc = Callable[..., float]


@dataclass(frozen=True)
class Operation:
    """Represents a calculator operation."""

    name: str
    func: OperationFunc
    operands: int
    help_text: str


class Calculator:
    """A collection of basic calculator operations."""

    def add(self, a: float, b: float) -> float:
        return a + b

    def subtract(self, a: float, b: float) -> float:
        return a - b

    def multiply(self, a: float, b: float) -> float:
        return a * b

    def divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero.")
        return a / b

    def power(self, base: float, exponent: float) -> float:
        return math.pow(base, exponent)

    def sqrt(self, value: float) -> float:
        if value < 0:
            raise ValueError("Cannot take the square root of a negative number.")
        return math.sqrt(value)


class CalculatorApp:
    """Tkinter-based GUI for the calculator."""

    def __init__(self, root: "tk.Tk", calculator: Calculator) -> None:
        if tk is None:
            raise RuntimeError("Tkinter is not available on this system.")

        self.root = root
        self.calc = calculator
        self.operations = build_operations(self.calc)
        self.binary_ops = {
            "+": self.operations["1"],
            "-": self.operations["2"],
            "*": self.operations["3"],
            "/": self.operations["4"],
            "^": self.operations["5"],
        }
        self.unary_ops = {"√": self.operations["6"]}
        self.display_var = tk.StringVar(value="0")
        self.reset_display = True
        self.pending_operation: Optional[Operation] = None
        self.first_operand: Optional[float] = None

        self._build_layout()

    def _build_layout(self) -> None:
        self.root.title("Python Calculator")
        self.root.resizable(False, False)
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.grid(sticky="nsew")

        display_entry = tk.Entry(
            main_frame,
            textvariable=self.display_var,
            justify="right",
            font=("Segoe UI", 20),
            bd=10,
            relief="sunken",
        )
        display_entry.grid(row=0, column=0, columnspan=4, sticky="nsew", pady=(0, 10))

        buttons = [
            ("C", self.clear, 1, 0),
            ("√", lambda: self.apply_unary("√"), 1, 1),
            ("^", lambda: self.set_operation("^"), 1, 2),
            ("/", lambda: self.set_operation("/"), 1, 3),
            ("7", lambda: self.append_digit("7"), 2, 0),
            ("8", lambda: self.append_digit("8"), 2, 1),
            ("9", lambda: self.append_digit("9"), 2, 2),
            ("*", lambda: self.set_operation("*"), 2, 3),
            ("4", lambda: self.append_digit("4"), 3, 0),
            ("5", lambda: self.append_digit("5"), 3, 1),
            ("6", lambda: self.append_digit("6"), 3, 2),
            ("-", lambda: self.set_operation("-"), 3, 3),
            ("1", lambda: self.append_digit("1"), 4, 0),
            ("2", lambda: self.append_digit("2"), 4, 1),
            ("3", lambda: self.append_digit("3"), 4, 2),
            ("+", lambda: self.set_operation("+"), 4, 3),
            ("0", lambda: self.append_digit("0"), 5, 0),
            (".", lambda: self.append_digit("."), 5, 1),
            ("=", self.calculate_result, 5, 2, 2),
        ]

        for button in buttons:
            text, command, row, column, *rest = button
            colspan = rest[0] if rest else 1
            button = tk.Button(
                main_frame,
                text=text,
                command=command,
                width=4,
                height=2,
                font=("Segoe UI", 16),
                padx=5,
                pady=5,
            )
            button.grid(row=row, column=column, columnspan=colspan, sticky="nsew", padx=2, pady=2)

        for row_index in range(1, 6):
            main_frame.grid_rowconfigure(row_index, weight=1)
        for column_index in range(4):
            main_frame.grid_columnconfigure(column_index, weight=1)

    def append_digit(self, char: str) -> None:
        current_value = self.display_var.get()
        if self.reset_display or current_value == "0":
            new_value = "0" if char == "." else ""
            self.display_var.set(new_value + char)
        else:
            if char == "." and "." in current_value:
                return
            self.display_var.set(current_value + char)
        self.reset_display = False

    def set_operation(self, symbol: str) -> None:
        try:
            self.first_operand = float(self.display_var.get())
        except ValueError:
            self._show_error("Please enter a valid number before selecting an operation.")
            return
        self.pending_operation = self.binary_ops[symbol]
        self.reset_display = True

    def apply_unary(self, symbol: str) -> None:
        try:
            value = float(self.display_var.get())
            result = self.unary_ops[symbol].func(value)
        except Exception as exc:  # noqa: BLE001 - GUI feedback
            self._show_error(str(exc))
            return
        self.display_var.set(self._format_number(result))
        self.reset_display = True

    def calculate_result(self) -> None:
        if self.pending_operation is None or self.first_operand is None:
            return
        try:
            second_operand = float(self.display_var.get())
            result = self.pending_operation.func(self.first_operand, second_operand)
        except Exception as exc:  # noqa: BLE001 - GUI feedback
            self._show_error(str(exc))
        else:
            self.display_var.set(self._format_number(result))
        finally:
            self.reset_display = True
            self.pending_operation = None
            self.first_operand = None

    def clear(self) -> None:
        self.display_var.set("0")
        self.reset_display = True
        self.pending_operation = None
        self.first_operand = None

    def _format_number(self, value: float) -> str:
        if value.is_integer():
            return str(int(value))
        return str(round(value, 10)).rstrip("0").rstrip(".")

    def _show_error(self, message: str) -> None:
        if messagebox is not None:
            messagebox.showerror("Calculator Error", message)
        else:
            print(f"Error: {message}")

def build_operations(calc: Calculator) -> Dict[str, Operation]:
    """Creates a dictionary of available calculator operations."""

    return {
        "1": Operation("Addition", calc.add, 2, "Add two numbers."),
        "2": Operation("Subtraction", calc.subtract, 2, "Subtract second number from first."),
        "3": Operation("Multiplication", calc.multiply, 2, "Multiply two numbers."),
        "4": Operation("Division", calc.divide, 2, "Divide first number by second."),
        "5": Operation("Power", calc.power, 2, "Raise first number to the power of second."),
        "6": Operation("Square Root", calc.sqrt, 1, "Take the square root of a number."),
    }


def get_operands(count: int) -> NumberList:
    """Prompt the user to enter the required number of operands."""

    operands: NumberList = []
    for index in range(1, count + 1):
        while True:
            try:
                value = float(input(f"Enter number {index}: "))
            except ValueError:
                print("Invalid input. Please enter a numeric value.")
                continue
            operands.append(value)
            break
    return operands


def display_menu(operations: Dict[str, Operation]) -> None:
    """Print the available calculator operations."""

    print("\n=== Python Calculator ===")
    for key, operation in sorted(operations.items()):
        print(f"{key}. {operation.name} - {operation.help_text}")
    print("0. Exit")


def execute_operation(operation: Operation, operands: NumberList) -> float:
    """Execute the selected operation with the provided operands."""

    return operation.func(*operands)


def run_cli() -> None:
    """Run the command-line calculator interface."""

    calc = Calculator()
    operations = build_operations(calc)

    while True:
        display_menu(operations)
        choice = input("\nSelect an option: ").strip()

        if choice == "0":
            print("Goodbye!")
            break

        operation = operations.get(choice)
        if operation is None:
            print("Invalid selection. Please try again.")
            continue

        try:
            operands = get_operands(operation.operands)
            result = execute_operation(operation, operands)
        except Exception as exc:  # noqa: BLE001 - user facing CLI
            print(f"Error: {exc}")
            continue

        print(f"Result: {result}")


def launch_gui() -> None:
    """Launch the Tkinter-based calculator UI."""

    if tk is None:
        raise RuntimeError("Tkinter is not available on this system.")

    root = tk.Tk()
    _app = CalculatorApp(root, Calculator())
    root.mainloop()


def main(argv: Optional[List[str]] = None) -> None:
    """Run the calculator as a GUI by default, with an optional CLI mode."""

    args = sys.argv[1:] if argv is None else argv

    if "--cli" in args:
        run_cli()
        return

    if tk is None:
        print("Tkinter is not available. Falling back to CLI mode.")
        run_cli()
        return

    launch_gui()


if __name__ == "__main__":
    main()

