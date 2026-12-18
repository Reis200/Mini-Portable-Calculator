import tkinter


class Main:
    operators = frozenset({"÷","x","-","+","%"})
    priority_operators = frozenset({"÷","x","%"})
    digits = {"0","1","2","3","4","5","6","7","8","9"}

    def clear_pressed(self) -> None:
        previousState: str = self.display_result_var.get().strip()
        currentState = previousState[:-1]
        self.display_result_var.set(currentState)
    def all_clear_pressed(self) -> None:
        self.display_result_var.set("")

    def tokenise(self, expression: str) -> list:
        expression = expression.strip()
        tokens = []
        is_next_num_negative = False
        acc_num = ""
        def mini_acc_checker() -> None:
            nonlocal acc_num
            if acc_num != "":
                if is_next_num_negative:
                    if "." in acc_num:
                        tokens.append(-float(acc_num))
                    else:
                        tokens.append(-int(acc_num))
                else:    
                    if "." in acc_num:
                        tokens.append(float(acc_num))
                    else:
                        tokens.append(int(acc_num))
                acc_num = ""
        for index, char in enumerate(expression):
            if char in self.operators:
                # don't add - to the tokens instead add -3 or actual negative number
                mini_acc_checker()
                is_next_num_negative = False
                if (char == "-") and index != len(expression) - 1:
                    is_next_num_negative = True
                else:
                    tokens.append(char)
            if char not in self.operators:
                acc_num += char
        mini_acc_checker()
        print(tokens)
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
        # case where [6,-3,-5] unary negations combined properly so negation becomes addtion with negative numbers
        if found == None:
             tokens[0] = sum(tokens)
        
        return (int(tokens[0])) if tokens[0] % 1 == 0 else tokens[0] # convert to int where cases like 59.0

             
    
    def negate_pressed(self) -> None:
        previousState: str = self.display_result_var.get().strip()
        if previousState in {"", "0","00","Cannot Divide By Zero", "Invalid operation"}:
           return # do nothing


        tokens = self.tokenise(previousState)
        
        # mid calculation
        if tokens[-1] == "-":
            tokens = tokens[:-1]
        elif tokens[-1] == "+":
            tokens = tokens[:-1]
            tokens.append("-")
        elif len(tokens) == 1 and isinstance(tokens[-1], (int,float)): # for sure it is positive number
            tokens.insert(-1,"-")
        # when sign is before the last number
        elif len(tokens) >= 2 and isinstance(tokens[-1], (int,float)) and tokens[-1] < 0:
            tokens.insert(-1,"+")
            tokens[-1] = -tokens[-1]
        elif len(tokens) >= 2 and isinstance(tokens[-1], (int,float)) and tokens[-1] >= 0:
            tokens[-1] = -tokens[-1]
        else:
            self.display_result_var.set("Invalid operation")
            return # do not convert the tokens back

        self.display_result_var.set("".join([str(token) for token in tokens]))
                

    def equals_pressed(self) -> None:
        expression: str = self.display_result_var.get().strip()

        if expression == "" or expression[-1] in self.operators: # if in mid calculation pressing = does nothing ie. 12+ = -> 12+
            return 

        # invalid/ error prone parse tokens check
        if (
            expression in {"0","00"}
            or expression in self.operators
            or "Cannot Divide By Zero" in expression
            or "Invalid operation" in expression
            or expression.endswith(tuple(self.operators))
        ):
            return # do nothing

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
        self.is_current_calc_finished = False
        if previousState in {"Cannot Divide By Zero", "Invalid operation"}:
            previousState = ""
        if previousState != "":
            if operator == self.previous_operator_pressed and previousState[-1] == operator:
                return # do nothing prevent xxxxx ; ----- ; ++++ ; %%%%%
            if previousState[-1] in self.operators and operator != "-": # negate exception but when it is (number)(operation) and any operation pressed makes (number)(diff operation)
                previousState = previousState[:-1]
        currentState = previousState + operator
        self.previous_operator_pressed = operator
        self.display_result_var.set(currentState)

    def number_pressed(self, number: str) -> None:
        previousState: str = self.display_result_var.get().strip()
        if previousState in {"","0","00", "Cannot Divide By Zero", "Invalid operation"} or self.is_current_calc_finished and previousState[-1] not in self.operators:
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

        # default calc UI and logic vars
        self.previous_operator_pressed = ""
        
        self.result_var: float = 0
        
        self.is_current_calc_finished = False

        self.forbidden_tokeniser_parameters_set = {"-","+","÷","x","00", "0", "Cannot Divide By Zero"}

        # display the result
        self.display_result_var = tkinter.StringVar(value="0")

        # make the StringVar display dynamic (dynamic font scaling)
        self.display_result_var.trace_add("write",self.adjust_display_font)

        self.display = tkinter.Label(
            self.calc_frame, 
            width=1,
            textvariable=self.display_result_var,
            font=("Segoe UI", 44),
            anchor="e", # aligns single-line text to the right edge
            justify="right",
            padx=10, # keep the numbers from touching the right border
            bd=0,
            relief="flat",
            bg="#101010",
            fg="#F5F5F5"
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

    def adjust_display_font(self,var_name,_index,_mode) -> None:
        pass
        # print(self.display.winfo_width()) # 336 starting amount
        # print(self.calc_frame.winfo_width()) # 360 starting amount
        

    def run(self) -> None:
        self.main_window.mainloop()


if __name__ == "__main__":
    main = Main()
    main.run()