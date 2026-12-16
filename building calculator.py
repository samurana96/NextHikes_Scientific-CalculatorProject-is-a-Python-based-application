
import tkinter as tk
from tkinter import ttk
import math
import ast
import operator


class ScientificCalculator:

    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Scientific Calculator")
        self.root.geometry("480x700")
        self.root.minsize(400, 600)
        self.root.configure(bg="#151923")

        self.expression = ""
        self.history = []

        self.display_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")

        self.create_ui()
        self.bind_keyboard()

    # =====================================
    # USER INTERFACE
    # =====================================

    def create_ui(self):

        title = tk.Label(
            self.root,
            text="SCIENTIFIC CALCULATOR",
            font=("Arial", 19, "bold"),
            bg="#151923",
            fg="#00D9FF"
        )
        title.pack(pady=12)

        self.entry = tk.Entry(
            self.root,
            textvariable=self.display_var,
            font=("Arial", 25),
            bg="#252B38",
            fg="white",
            insertbackground="white",
            justify="right",
            relief="flat",
            bd=12
        )
        self.entry.pack(
            fill="x",
            padx=15,
            pady=10,
            ipady=15
        )

        status = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Arial", 9),
            bg="#151923",
            fg="#AAB2C0",
            anchor="w"
        )
        status.pack(fill="x", padx=18)

        # Button layout

        button_frame = tk.Frame(
            self.root,
            bg="#151923"
        )
        button_frame.pack(
            expand=True,
            fill="both",
            padx=10,
            pady=10
        )

        buttons = [
            ["sin", "cos", "tan", "log", "ln"],
            ["sqrt", "(", ")", "π", "e"],
            ["7", "8", "9", "/", "C"],
            ["4", "5", "6", "*", "⌫"],
            ["1", "2", "3", "-", "%"],
            ["0", ".", "^", "+", "="]
        ]

        for r, row in enumerate(buttons):

            button_frame.grid_rowconfigure(r, weight=1)

            for c, value in enumerate(row):

                button_frame.grid_columnconfigure(
                    c, weight=1
                )

                bg = "#252B38"
                fg = "white"

                if value == "=":
                    bg = "#00A86B"

                elif value in ["C", "⌫"]:
                    bg = "#D64545"

                elif value in [
                    "sin", "cos", "tan",
                    "log", "ln", "sqrt",
                    "π", "e"
                ]:
                    bg = "#34495E"

                elif value in [
                    "+", "-", "*", "/", "^", "%"
                ]:
                    bg = "#1769AA"

                btn = tk.Button(
                    button_frame,
                    text=value,
                    font=("Arial", 13, "bold"),
                    bg=bg,
                    fg=fg,
                    activebackground="#00BFFF",
                    activeforeground="white",
                    relief="flat",
                    cursor="hand2",
                    command=lambda v=value:
                        self.button_click(v)
                )

                btn.grid(
                    row=r,
                    column=c,
                    sticky="nsew",
                    padx=3,
                    pady=3
                )

        # History section

        history_button = tk.Button(
            self.root,
            text="VIEW CALCULATION HISTORY",
            font=("Arial", 11, "bold"),
            bg="#34495E",
            fg="white",
            relief="flat",
            command=self.show_history
        )

        history_button.pack(
            fill="x",
            padx=15,
            pady=8
        )

        footer = tk.Label(
            self.root,
            text="Enter: Calculate | Esc: Clear | Backspace: Delete",
            font=("Arial", 9),
            bg="#151923",
            fg="#778899"
        )
        footer.pack(pady=8)

    # =====================================
    # BUTTON OPERATIONS
    # =====================================

    def button_click(self, value):

        if value == "C":
            self.clear()

        elif value == "⌫":
            self.backspace()

        elif value == "=":
            self.calculate()

        elif value == "π":
            self.append("pi")

        elif value == "e":
            self.append("e")

        elif value == "^":
            self.append("**")

        elif value in [
            "sin", "cos", "tan",
            "log", "ln", "sqrt"
        ]:
            self.append(value + "(")

        else:
            self.append(value)

    def append(self, value):

        if self.display_var.get() in [
            "Error",
            "Cannot divide by zero"
        ]:
            self.expression = ""

        self.expression += value
        self.display_var.set(self.expression)
        self.status_var.set("Ready")

    def clear(self):

        self.expression = ""
        self.display_var.set("")
        self.status_var.set("Cleared")

    def backspace(self):

        self.expression = self.expression[:-1]
        self.display_var.set(self.expression)
        self.status_var.set("Ready")

    # =====================================
    # SAFE MATHEMATICAL PARSER
    # =====================================

    def safe_evaluate(self, expression):

        functions = {
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "log": math.log10,
            "ln": math.log,
            "sqrt": math.sqrt,
            "abs": abs
        }

        constants = {
            "pi": math.pi,
            "e": math.e
        }

        binary_ops = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.Mod: operator.mod
        }

        unary_ops = {
            ast.UAdd: operator.pos,
            ast.USub: operator.neg
        }

        def evaluate(node):

            if isinstance(node, ast.Expression):
                return evaluate(node.body)

            elif isinstance(node, ast.Constant):

                if type(node.value) not in (int, float):
                    raise ValueError("Invalid number")

                return node.value

            elif isinstance(node, ast.Name):

                if node.id in constants:
                    return constants[node.id]

                raise ValueError("Unknown constant")

            elif isinstance(node, ast.BinOp):

                op_type = type(node.op)

                if op_type not in binary_ops:
                    raise ValueError("Invalid operator")

                left = evaluate(node.left)
                right = evaluate(node.right)

                # Prevent excessively large powers
                if isinstance(node.op, ast.Pow):
                    if abs(left) > 1e100 or abs(right) > 1000:
                        raise ValueError("Number too large")

                return binary_ops[op_type](left, right)

            elif isinstance(node, ast.UnaryOp):

                op_type = type(node.op)

                if op_type not in unary_ops:
                    raise ValueError("Invalid operation")

                return unary_ops[op_type](
                    evaluate(node.operand)
                )

            elif isinstance(node, ast.Call):

                if not isinstance(node.func, ast.Name):
                    raise ValueError("Invalid function")

                name = node.func.id

                if name not in functions:
                    raise ValueError("Function not allowed")

                if node.keywords or len(node.args) != 1:
                    raise ValueError("Invalid arguments")

                argument = evaluate(node.args[0])

                return functions[name](argument)

            else:
                raise ValueError("Invalid expression")

        tree = ast.parse(expression, mode="eval")

        result = evaluate(tree)

        if isinstance(result, complex):
            raise ValueError("Complex numbers unsupported")

        if not isinstance(result, (int, float)):
            raise ValueError("Invalid result")

        if not math.isfinite(result):
            raise ValueError("Result out of range")

        return result

    # =====================================
    # CALCULATE
    # =====================================

    def calculate(self):

        if not self.expression:
            return

        original = self.expression

        try:

            result = self.safe_evaluate(original)

            if isinstance(result, float):
                result = round(result, 12)

                if result.is_integer():
                    result = int(result)

            result_text = str(result)

            self.history.append(
                f"{original} = {result_text}"
            )

            self.expression = result_text
            self.display_var.set(result_text)

            self.status_var.set("Calculation successful")

        except ZeroDivisionError:

            self.show_error("Cannot divide by zero")

        except (
            ValueError,
            TypeError,
            SyntaxError,
            OverflowError,
            ArithmeticError
        ):

            self.show_error("Invalid mathematical expression")

        except Exception:

            self.show_error("Calculation error")

    def show_error(self, message):

        self.display_var.set(message)
        self.expression = ""
        self.status_var.set("Error")

    # =====================================
    # CALCULATION HISTORY
    # =====================================

    def show_history(self):

        window = tk.Toplevel(self.root)
        window.title("Calculation History")
        window.geometry("400x450")
        window.configure(bg="#151923")

        tk.Label(
            window,
            text="CALCULATION HISTORY",
            font=("Arial", 15, "bold"),
            bg="#151923",
            fg="#00D9FF"
        ).pack(pady=12)

        frame = tk.Frame(window, bg="#151923")
        frame.pack(fill="both", expand=True, padx=12, pady=8)

        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side="right", fill="y")

        history_list = tk.Listbox(
            frame,
            font=("Arial", 12),
            bg="#252B38",
            fg="white",
            selectbackground="#1769AA",
            yscrollcommand=scrollbar.set
        )
        history_list.pack(side="left", fill="both", expand=True)

        scrollbar.config(command=history_list.yview)

        for item in reversed(self.history):
            history_list.insert(tk.END, item)

        def clear_history():

            self.history.clear()
            history_list.delete(0, tk.END)

        tk.Button(
            window,
            text="CLEAR HISTORY",
            bg="#D64545",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            command=clear_history
        ).pack(fill="x", padx=12, pady=12)

    # =====================================
    # KEYBOARD SUPPORT
    # =====================================

    def bind_keyboard(self):

        self.root.bind("<Return>", self.keyboard_equal)
        self.root.bind("<KP_Enter>", self.keyboard_equal)
        self.root.bind("<Escape>", self.keyboard_clear)
        self.root.bind("<BackSpace>", self.keyboard_backspace)
        self.root.bind("<Key>", self.keyboard_input)

    def keyboard_equal(self, event=None):

        self.calculate()
        return "break"

    def keyboard_clear(self, event=None):

        self.clear()
        return "break"

    def keyboard_backspace(self, event=None):

        self.backspace()
        return "break"

    def keyboard_input(self, event):

        char = event.char

        if char in "0123456789.+-*/()%":
            self.append(char)
            return "break"

        elif char == "^":
            self.append("**")
            return "break"

        return None


# =====================================
# START APPLICATION
# =====================================

if __name__ == "__main__":

    root = tk.Tk()

    app = ScientificCalculator(root)

    root.mainloop()
