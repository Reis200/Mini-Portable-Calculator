import tkinter


class Main:
    operators = {"÷","x","-","+","%"}
    priority_operators = {"÷","x","%"}
    previous_operator_pressed = ""

    def clear_pressed(self) -> None:
        previousState: str = self.display_result_var.get().strip()
        currentState = previousState[:-1]
        self.display_result_var.set(currentState)
    def all_clear_pressed(self) -> None:
        self.display_result_var.set("")

    def tokenise(self, expression: str) -> list:
        expression = expression.strip()
        tokens = []
        isLastTokenOperand = False
        prevOperand = ""
        acc_num = ""
        def mini_acc_checker():
            nonlocal acc_num
            if acc_num != "":
                if "." in acc_num:
                    tokens.append(float(acc_num))
                else:
                    tokens.append(int(acc_num))
                acc_num = ""
        for index, char in enumerate(expression):
            if isLastTokenOperand and char == "-" and char == prevOperand: #-- -> + ; 
                tokens.pop()
            if char in self.operators:
                prevOperand = char
                mini_acc_checker()
                tokens.append(char)
                isLastTokenOperand = True
            if char not in self.operators:
                acc_num += char
                isLastTokenOperand = False
        mini_acc_checker()
        return tokens

    def eval_tokens(self, tokens: list) -> int | float:
        # priority parse
        while (found := next(((index, token) for index, token in enumerate(tokens) if token in self.priority_operators), None))  is not None: 
            index, token = found
            match token:
                case "÷":
                    try:
                        tokens[index-1:index+2] = [
                            tokens[index - 1] / tokens[index + 1]
                        ]
                    except ZeroDivisionError:
                        raise ZeroDivisionError
                case "x": 
                    tokens[index-1:index+2] = [
                        tokens[index - 1] * tokens[index + 1]
                    ]
                case "%":
                    try:
                        tokens[index-1:index+2] = [
                            tokens[index - 1] % tokens[index + 1]
                        ]
                    except ZeroDivisionError:
                        raise ZeroDivisionError
        # second parse
        while (found := next(((index, token) for index, token in enumerate(tokens) if token in self.operators), None)) is not None: 
            index, token = found
            match token:
                case "+":
                    tokens[index-1:index+2] = [
                        tokens[index - 1] + tokens[index + 1]
                    ]
                case "-": 
                    tokens[index-1:index+2] = [
                        tokens[index - 1] - tokens[index + 1]
                    ]


        return (int(tokens[0])) if tokens[0] % 1 == 0 else tokens[0] # convert to int where cases like 59.0

             
    
    def negate_pressed(self) -> None:
        previousState: str = self.display_result_var.get().strip()
        if previousState in {"0","00"}:
           return # do nothing

        tokens = self.tokenise(previousState)

        self.display_result_var.set("".join([str(token) for token in tokens]))

    def equals_pressed(self) -> None:
        expression: str = self.display_result_var.get().strip()

        if expression[-1] in self.operators: # if in mid calculation pressing = does nothing ie. 12+ = -> 12+
            return 

        # two pass evaluation algorithm

        tokens = self.tokenise(expression)

        try:
            self.result_var = self.eval_tokens(tokens)
            self.display_result_var.set(self.result_var)
            self.is_current_calc_finished = True
        except ZeroDivisionError:
            self.display_result_var.set("Cannot Divide By Zero")
            self.is_current_calc_finished = True
        


    def operator_pressed(self, operator: str) -> None:
        previousState: str = self.display_result_var.get().strip() 
        if previousState in {"Cannot Divide By Zero"}:
            previousState = ""
        if previousState != "" and operator != "-":
            if operator == self.previous_operator_pressed and previousState[-1] == operator:
                return # do nothing prevent xxxxx ; ----- ; ++++ ; %%%%%
            if previousState[-1] in self.operators:
                previousState = previousState[:-1]
        currentState = previousState + operator
        self.previous_operator_pressed = operator
        self.display_result_var.set(currentState)

    def number_pressed(self, number: str) -> None:
        previousState: str = self.display_result_var.get().strip()
        if previousState in {"0","00", "Cannot Divide By Zero"} or self.is_current_calc_finished:
            self.display_result_var.set("")
            self.is_current_calc_finished = False
            previousState = ""
        currentState = previousState + number
        self.display_result_var.set(currentState)

    def __init__(self) -> None:
        self.main_window = tkinter.Tk()
        self.main_window.title("Mini Portable Calculator")
        self.main_window.geometry("360x560") # excepts a string containing 4 components: width,height, left and top offsets from the edge of the screen (your monitor)

        self.main_window.iconbitmap("icon.ico")

        self.main_window.minsize(360, 560)

        self.build_ui()

    def build_ui(self) -> None:
        self.calc_frame = tkinter.Frame(self.main_window, bg="#101010", padx=12 , pady=12)
        self.calc_frame.pack(fill="both", expand=True)

        # configure rows and column proportions
        for col in range(4):
            self.calc_frame.columnconfigure(col, weight=1, uniform="col")
        
        self.calc_frame.rowconfigure(0, weight=3, uniform="row")
        
        for row in range(1,6):
            self.calc_frame.rowconfigure(row,weight=2, uniform="row")

        # display the result
        self.display_result_var = tkinter.StringVar(value="0")

        self.result_var: float = 0

        self.is_current_calc_finished = False

        self.display = tkinter.Entry(
            self.calc_frame, 
            width=1,
            textvariable=self.display_result_var,
            font=("Segoe UI", 44),
            justify="right",
            bd=0,
            relief="flat",
            bg="#101010",
            fg="#F5F5F5",
            insertbackground="#F5F5F5"
        )
        self.display.grid(row=0, column=0, columnspan=4, sticky="nsew")

        # Buttons

        self.buttons = [
            ("AC",1,0),("C",1,1),("%",1,2),("÷",1,3),
            ("7",2,0),("8",2,1),("9",2,2),("x",2,3),
            ("4",3,0),("5",3,1),("6",3,2),("-",3,3),
            ("1",4,0),("2",4,1),("3",4,2),("+",4,3),
            ("0",5,0),("±",5,1),(".",5,2),("=",5,3),
        ]

        for buttonName, row, col in self.buttons:
            if buttonName in {"AC","C","%"}:
                bg = "#A3A3A3"
                fg = "black"
                hv = "#C4C4C4"
                match buttonName:
                    case "AC":
                        command =lambda: self.all_clear_pressed()
                    case "C":
                        command =lambda: self.clear_pressed()
                    case "%":
                        command =lambda buttonName=buttonName: self.operator_pressed(buttonName)
            elif buttonName in {"÷", "x", "-", "+"}:
                bg = "#334155"
                fg = "#F5F5F5"
                hv = "#475569"
                command =lambda buttonName=buttonName: self.operator_pressed(buttonName)
            elif buttonName in {"="}:
                bg = "#2563EB"
                fg = "#F5F5F5"
                hv = "#3B82F6"
                command =lambda: self.equals_pressed()
            else:
                bg = "#222222"
                fg = "#F5F5F5"
                hv = "#383838"
                if buttonName == "±":
                    command =lambda: self.negate_pressed()
                else:
                    command =lambda buttonName=buttonName: self.number_pressed(buttonName)
            
            colspan = 1

            button = tkinter.Button(self.calc_frame,
                text=buttonName,
                font=("Segoe UI", 24),
                bd=0,relief="flat",
                bg=bg,
                fg=fg,
                activebackground=bg,
                activeforeground=fg,
                highlightthickness=0,
                highlightbackground=hv,
                command=command
            )
            button.grid(row=row, column=col, columnspan=colspan, sticky="nsew",padx=4, pady=4, ipadx=2, ipady=2)


    def run(self) -> None:
        self.main_window.mainloop()


if __name__ == "__main__":
    main = Main()
    main.run()