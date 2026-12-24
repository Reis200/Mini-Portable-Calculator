import tkinter
import tkinter.font  # as submodule needs to be imported seperately

type Number = int | float
type Token = Number | str

class CalculatorApp:
    OPERATORS = frozenset({"÷", "x", "-", "+", "%"})
    PRIORITY_OPERATORS = frozenset({"÷", "x", "%"})

    DIVISION_ERROR = "Cannot Divide By Zero"
    INVALID_OPERATION = "Invalid operation"
    ERROR_MESSAGES = frozenset({
        DIVISION_ERROR,
        INVALID_OPERATION,
    })

    BACKGROUND = "#101010"
    FOREGROUND = "#F5F5F5"
    CONTROL_BACKGROUND = "#A3A3A3"
    CONTROL_FOREGROUND = "black"
    OPERATOR_BACKGROUND = "#334155"
    EQUALS_BACKGROUND = "#2563EB"
    NUMBER_BACKGROUND = "#222222"

    # Font 
    MAX_FONT_SIZE = 44
    MIN_FONT_SIZE = 14

    def __init__(self) -> None:
        self.main_window = tkinter.Tk()
        self.main_window.title("Mini Portable Calculator")
        self.main_window.geometry("360x560") # excepts a string containing 4 components: width,height, left and top offsets from the edge of the screen (your monitor)

        self.main_window.iconbitmap("icon.ico")

        self.main_window.minsize(360, 560)

        self.font_family = (
            "Reis Pixel"
            if "Reis Pixel" in tkinter.font.families()
            else tkinter.font.nametofont("TkDefaultFont").actual("family") # retrieves underlying system font family
        )
        
        self.build_ui()

    def build_ui(self) -> None:
        self.calc_frame = tkinter.Frame(self.main_window, bg=self.BACKGROUND, padx=12 , pady=12)
        self.calc_frame.pack(fill="both", expand=True)

        # configure rows and column proportions
        for col in range(4):
            self.calc_frame.columnconfigure(col, weight=1, uniform="col")
        
        self.calc_frame.rowconfigure(0, weight=3, uniform="row")
        
        for row in range(1,6):
            self.calc_frame.rowconfigure(row,weight=2, uniform="row")

        # default calc UI and logic vars
        
        self.result_var: float = 0

        # display the result
        self.display_result_var = tkinter.StringVar(value="0")

        # make the StringVar display dynamic (dynamic font scaling)
        self.display_result_var.trace_add("write",self.adjust_display_font)

        self.display_font = tkinter.font.Font(family=self.font_family,size=self.MAX_FONT_SIZE)

        self.display = tkinter.Label(
            self.calc_frame, 
            width=1,
            textvariable=self.display_result_var,
            font=self.display_font,
            anchor="e", # aligns single-line text to the right edge
            justify="right",
            padx=10, # keep the numbers from touching the right border
            bd=0,
            relief="flat",
            bg=self.BACKGROUND,
            fg=self.FOREGROUND
        )
        self.display.grid(row=0, column=0, columnspan=4, sticky="nsew")

        self.display.bind("<Configure>",self.adjust_display_font)

        # Buttons

        self.buttons = [
            ("AC",1,0),("C",1,1),("%",1,2),("÷",1,3),
            ("7",2,0),("8",2,1),("9",2,2),("x",2,3),
            ("4",3,0),("5",3,1),("6",3,2),("-",3,3),
            ("1",4,0),("2",4,1),("3",4,2),("+",4,3),
            ("0",5,0),("±",5,1),(".",5,2),("=",5,3),
        ]

        for button_text, row, col in self.buttons:
            if button_text in {"AC","C","%"}:
                bg = self.CONTROL_BACKGROUND
                fg = self.CONTROL_FOREGROUND
                match button_text:
                    case "AC":
                        command = self.all_clear_pressed
                    case "C":
                        command = self.clear_pressed
                    case "%":
                        command =lambda button_text=button_text: self.operator_pressed(button_text)
            elif button_text in self.OPERATORS:
                bg = self.OPERATOR_BACKGROUND
                fg = self.FOREGROUND
                command =lambda button_text=button_text: self.operator_pressed(button_text)
            elif button_text == "=":
                bg = self.EQUALS_BACKGROUND
                fg = self.FOREGROUND
                command = self.equals_pressed
            else:
                bg = self.NUMBER_BACKGROUND
                fg = self.FOREGROUND
                if button_text == "±":
                    command = self.negate_pressed
                elif button_text == ".":
                    command = self.decimal_point_pressed
                else:
                    command =lambda button_text=button_text: self.number_pressed(button_text)
            
            colspan = 1

            button = tkinter.Button(self.calc_frame,
                text=button_text,
                font=(self.font_family, 24),
                bd=0,relief="flat",
                bg=bg,
                fg=fg,
                activebackground=bg,
                activeforeground=fg,
                highlightthickness=0,
                command=command
            )
            button.grid(row=row, column=col, columnspan=colspan, sticky="nsew",padx=4, pady=4, ipadx=2, ipady=2)

    def adjust_display_font(self,*_args) -> None:
        available_width = self.display.winfo_width() - 2 * self.display.cget("padx")
        if available_width <= 0: # there is a moment when tkinter is initialised that winfo_width() return 1 so prevent unnecessary calculation during initiliasation
            return   
             
        def binary_search_font_finder_helper() -> int:
            """find the largest font size that fits and ideal to the current screen width
             
            :return int -> exact suitable largest font_size ideal for current screen width
            """
            low = self.MIN_FONT_SIZE
            high = self.MAX_FONT_SIZE
            best = self.MIN_FONT_SIZE
            current_calc_text = self.display_result_var.get()
            while low <= high:
                midpoint = low + (high - low) // 2 
                self.display_font.configure(size=midpoint)

                text_width = self.display_font.measure(current_calc_text)

                if text_width <= available_width: # text fits
                    best = midpoint
                    low = midpoint + 1
                else:
                    high = midpoint - 1
            return best
            
        new_font_size: int = binary_search_font_finder_helper()
        self.display_font.configure(size=new_font_size)

    
    def run(self) -> None:
        self.main_window.mainloop()

    # Buttons

    def clear_pressed(self) -> None:
        previous_state: str = self.display_result_var.get().strip()
        if previous_state in self.ERROR_MESSAGES: # handle C after error cases
            current_state = "0"
        else:
            current_state = previous_state[:-1]
            if current_state == "": # handle empty string case
                current_state = "0"
        self.display_result_var.set(current_state)
    def all_clear_pressed(self) -> None:
        self.display_result_var.set("0")  
    
    def negate_pressed(self) -> None:
        previous_state: str = self.display_result_var.get().strip()
        if previous_state in {"", "0", "00"} or previous_state in self.ERROR_MESSAGES:
           return # do nothing


        tokens = self.tokenise(previous_state)
        
        # mid calculation
        if tokens[-1] == "-":
            tokens = tokens[:-1]
        elif tokens[-1] == "+":
            tokens = tokens[:-1]
            tokens.append("-")
        elif len(tokens) == 1 and isinstance(tokens[-1], (int,float)) and tokens[-1] > 0: 
            tokens.insert(-1,"-")
        elif len(tokens) == 1 and isinstance(tokens[-1], (int,float)) and tokens[-1] < 0: 
            tokens[-1] = -tokens[-1]
        # when sign is before the last number
        elif len(tokens) >= 2 and isinstance(tokens[-1], (int,float)) and tokens[-1] < 0:
            if tokens[-2] not in self.OPERATORS:
                tokens.insert(-1,"+")
            tokens[-1] = -tokens[-1]
        elif len(tokens) >= 2 and isinstance(tokens[-1], (int,float)) and tokens[-1] >= 0:
            tokens[-1] = -tokens[-1]
        else:
            self.display_result_var.set(self.INVALID_OPERATION)
            return # do not convert the tokens back

        self.display_result_var.set("".join(str(token) for token in tokens))
                
    def decimal_point_pressed(self) -> None:
        expression: str = self.display_result_var.get().strip()
        
        # invalid/ error prone parse tokens check
        if (
            expression == ""
            or expression in self.OPERATORS
            or any(error in expression for error in self.ERROR_MESSAGES)
            or expression.endswith(tuple(self.OPERATORS))
        ):
            return # do nothing

        tokens = self.tokenise(expression)
        
        if isinstance(tokens[-1], int):
            expression += "."
            self.display_result_var.set(expression)
        # else do nothing 

    def equals_pressed(self) -> None:
        expression: str = self.display_result_var.get().strip()

        if expression == "" or expression[-1] in self.OPERATORS: # if in mid calculation pressing = does nothing ie. 12+ = -> 12+
            return 

        # invalid/ error prone parse tokens check
        if (
            expression in {"0","00"}
            or expression in self.OPERATORS
            or any(error in expression for error in self.ERROR_MESSAGES)
            or expression.endswith(tuple(self.OPERATORS))
        ):
            return # do nothing

        if expression.startswith(tuple(self.OPERATORS)) and expression[0] != "-":
            self.display_result_var.set(self.INVALID_OPERATION)
            return 

        # two pass evaluation algorithm

        try:
            tokens = self.tokenise(expression)
            self.result_var = self.eval_tokens(tokens)
            self.display_result_var.set(self.result_var)
        except ZeroDivisionError:
            self.display_result_var.set(self.DIVISION_ERROR)       
        except:
            self.display_result_var.set(self.INVALID_OPERATION)
            

    def operator_pressed(self, operator: str) -> None:
        previous_state: str = self.display_result_var.get().strip() 
        if previous_state in self.ERROR_MESSAGES:
            previous_state = ""
        if previous_state != "":
            if previous_state.endswith(("x-", "÷-", "%-", "+-","--")):
                if operator == "-":
                    return
                previous_state = previous_state[:-2]
            # x+ -> x+(num) cases can be just num x num removing plus ; # x+ -> x÷(num) cases  # similar with  modulo
            # so user inputs x-÷ -> ÷ ; x-+ -> + ; x-x -> x ;  ÷-÷ -> ÷ ; ÷-+ -> + ; ÷-x -> x ; also for modulo

            elif previous_state.endswith(tuple(self.OPERATORS)) and (operator != "-" or not (previous_state[-1] in self.PRIORITY_OPERATORS)):
                previous_state = previous_state[:-1]
                # do nothing prevent xxxxx ; ----- ; ++++ ; %%%%%
        
                # negate exception but when it is (number)(operation) and any operation pressed makes (number)(diff operation)  
            
        current_state = previous_state + operator
        self.display_result_var.set(current_state)

    def number_pressed(self, number: str) -> None:
        previous_state: str = self.display_result_var.get().strip()
        if previous_state in {"", "0", "00"} or previous_state in self.ERROR_MESSAGES and previous_state[-1] not in self.OPERATORS:
            previous_state = ""
        current_state = previous_state + number
        self.display_result_var.set(current_state)

    # Arithmetic Parser LEZ GO

    def tokenise(self, expression: str) -> list[Token]:
        expression = expression.strip()
        tokens = []
        is_next_num_negative = False
        is_previous_char_operator = False
        number_buffer = ""
        def flush_number_buffer() -> None:
            nonlocal number_buffer
            if number_buffer != "":
                if is_next_num_negative:
                    if "." in number_buffer:
                        tokens.append(-float(number_buffer))
                    else:
                        tokens.append(-int(number_buffer))
                else:    
                    if "." in number_buffer:
                        tokens.append(float(number_buffer))
                    else:
                        tokens.append(int(number_buffer))
                number_buffer = ""
        for index, char in enumerate(expression):
            if char in self.OPERATORS:
                # add - to the tokens depending on context or add -3 or actual negative number
                if not is_previous_char_operator and index != 0: # so negative is operator not unary and not at beginning 
                    flush_number_buffer()
                    is_next_num_negative = False
                    is_previous_char_operator = True
                    tokens.append(char)
                else:
                    flush_number_buffer()
                    is_next_num_negative = False
                    is_previous_char_operator = True
                    if (char == "-") and index != len(expression) - 1:
                        is_next_num_negative = True
                    else:
                        tokens.append(char)
            if char not in self.OPERATORS:
                is_previous_char_operator = False
                number_buffer += char
        flush_number_buffer()
        # print(tokens)
        return tokens

    def eval_tokens(self, tokens: list[Token]) -> Number:
        # priority parse
        while (found := next(((index, token) for index, token in enumerate(tokens) if token in self.PRIORITY_OPERATORS), None))  is not None: 
            index, token = found
            match token:
                case "÷":
                    tokens[index-1:index+2] = [
                        tokens[index - 1] / tokens[index + 1]
                    ]
                case "x": 
                    tokens[index-1:index+2] = [
                        tokens[index - 1] * tokens[index + 1]
                    ]
                case "%":
                    tokens[index-1:index+2] = [
                        tokens[index - 1] % tokens[index + 1]
                    ]
        # second parse
        while (found := next(((index, token) for index, token in enumerate(tokens) if token in self.OPERATORS), None)) is not None: 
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



if __name__ == "__main__":
    main = CalculatorApp()
    main.run()