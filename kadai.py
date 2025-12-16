import flet as ft


class CalcButton(ft.ElevatedButton):
    def __init__(self, text, button_clicked, expand=1):
        super().__init__()
        self.text = text
        self.expand = expand
        self.on_click = button_clicked
        self.data = text


class DigitButton(CalcButton):
    def __init__(self, text, button_clicked, expand=1):
        super().__init__(text, button_clicked, expand)
        self.bgcolor = ft.Colors.WHITE24
        self.color = ft.Colors.WHITE


class ActionButton(CalcButton):
    def __init__(self, text, button_clicked):
        super().__init__(text, button_clicked)
        self.bgcolor = ft.Colors.ORANGE
        self.color = ft.Colors.WHITE


class ExtraActionButton(CalcButton):
    def __init__(self, text, button_clicked):
        super().__init__(text, button_clicked)
        self.bgcolor = ft.Colors.BLUE_GREY_100
        self.color = ft.Colors.BLACK


class CalculatorApp(ft.Container):
    def __init__(self):
        super().__init__()
        self.reset()
        self.memory = 0

        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.border_radius.all(20)
        self.padding = 20

        self.content = ft.Column(
            controls=[
                ft.Row(controls=[self.result], alignment="end"),

                ft.Row(
                    controls=[
                        ExtraActionButton("AC", self.button_clicked),
                        ExtraActionButton("⌫", self.button_clicked),
                        ExtraActionButton("%", self.button_clicked),
                        ActionButton("/", self.button_clicked),
                    ]
                ),

                ft.Row(
                    controls=[
                        ExtraActionButton("√", self.button_clicked),
                        ExtraActionButton("x²", self.button_clicked),
                        ExtraActionButton("1/x", self.button_clicked),
                        ActionButton("*", self.button_clicked),
                    ]
                ),

                ft.Row(
                    controls=[
                        DigitButton("7", self.button_clicked),
                        DigitButton("8", self.button_clicked),
                        DigitButton("9", self.button_clicked),
                        ActionButton("-", self.button_clicked),
                    ]
                ),

                ft.Row(
                    controls=[
                        DigitButton("4", self.button_clicked),
                        DigitButton("5", self.button_clicked),
                        DigitButton("6", self.button_clicked),
                        ActionButton("+", self.button_clicked),
                    ]
                ),

                ft.Row(
                    controls=[
                        DigitButton("1", self.button_clicked),
                        DigitButton("2", self.button_clicked),
                        DigitButton("3", self.button_clicked),
                        ExtraActionButton("M+", self.button_clicked),
                    ]
                ),

                ft.Row(
                    controls=[
                        DigitButton("0", self.button_clicked, expand=2),
                        DigitButton(".", self.button_clicked),
                        ExtraActionButton("MR", self.button_clicked),
                        ActionButton("=", self.button_clicked),
                    ]
                ),
            ]
        )

    def button_clicked(self, e):
        data = e.control.data

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data.isdigit() or data == ".":
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value += data

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(self.operand1, float(self.result.value), self.operator)
            self.operator = data
            self.operand1 = float(self.result.value) if self.result.value != "Error" else 0
            self.new_operand = True

        elif data == "=":
            self.result.value = self.calculate(self.operand1, float(self.result.value), self.operator)
            self.reset()

        elif data == "%":
            self.result.value = self.format_number(float(self.result.value) / 100)
            self.reset()

        elif data == "+/-":
            value = float(self.result.value)
            self.result.value = str(self.format_number(-value))

        elif data == "√":
            value = float(self.result.value)
            self.result.value = "Error" if value < 0 else self.format_number(value ** 0.5)
            self.reset()

        elif data == "x²":
            value = float(self.result.value)
            self.result.value = self.format_number(value ** 2)
            self.reset()

        elif data == "1/x":
            value = float(self.result.value)
            self.result.value = "Error" if value == 0 else self.format_number(1 / value)
            self.reset()

        elif data == "⌫":
            self.result.value = self.result.value[:-1] if len(self.result.value) > 1 else "0"

        elif data == "M+":
            self.memory += float(self.result.value)

        elif data == "MR":
            self.result.value = str(self.memory)
            self.new_operand = True

        self.update()

    def format_number(self, num):
        return int(num) if num % 1 == 0 else num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)
        if operator == "-":
            return self.format_number(operand1 - operand2)
        if operator == "*":
            return self.format_number(operand1 * operand2)
        if operator == "/":
            return "Error" if operand2 == 0 else self.format_number(operand1 / operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Advanced Calculator"
    page.add(CalculatorApp())


ft.app(main)
