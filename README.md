# Mini Portable Calculator

A lightweight desktop calculator built using Python and Tkinter, featuring a custom arithmetic expression evaluator implemented from scratch.

## Overview

This project was developed as a personal learning project to explore Python GUI development, object-oriented programming, expression parsing and algorithm design.

Rather than relying on Python's built-in `eval()` function or external mathematical libraries, the calculator uses a custom two-pass evaluation algorithm to process arithmetic expressions and respect operator precedence.

## Features

- Minimalist dark-themed graphical interface.
- Responsive window layout using Tkinter's grid system.
- Custom arithmetic tokeniser.
- Two-pass arithmetic expression evaluation.
- Operator precedence and left-to-right associativity.
- Chained arithmetic operations.
- Integer and floating-point arithmetic.
- No external Python dependencies.

## Supported Operations

| Operation | Symbol |
|-----------|--------|
| Addition | + |
| Subtraction | - |
| Multiplication | x |
| Division | ÷ |
| Modulo | % |

## How It Works

The arithmetic engine consists of three main stages:

1. Tokenisation — Converts the input expression into a list of numerical values and operators.
2. First evaluation pass — Evaluates multiplication, division and modulo operations.
3. Second evaluation pass — Evaluates addition and subtraction operations.

During evaluation, operands and their corresponding operator are progressively replaced with their calculated result using Python list slice assignment.

For example:

    Expression: 2+3x4

    Tokens:      [2, "+", 3, "x", 4]
    First pass:  [2, "+", 12]
    Second pass: [14]

    Result: 14

The evaluator does not use recursion, Shunting Yard or Python's built-in eval() function.

## Requirements

- Python 3.10 or newer
- Tkinter
- No third-party Python libraries required

Developed using Python 3.14 on Windows.

## Running the Application

Download or clone the repository, navigate to the project directory and run:

    python main.py

## Example Calculations

| Expression | Result |
|------------|--------|
| 9x9x9x9 | 6561 |
| 2+3x4 | 14 |
| 100÷5x2 | 40 |
| 2.5x4 | 10.0 |
| 25+3x12-4÷2 | 59 |
| 12.5x8+144÷12-7x3+100%9-2.5x4 | 82.0 |

## Known Issues and Limitations — v1.0

The current release is an early working version.

- Unary negation and negative number parsing are not fully supported.
- Malformed arithmetic expressions may raise unhandled exceptions.
- Division and modulo by zero require improved error handling.
- Long expressions may exceed the visible display area.
- Standard floating-point precision limitations apply.
- Parentheses and advanced mathematical functions are not supported.

## Development Roadmap

- [x] Tkinter graphical interface
- [x] Responsive grid layout
- [x] Custom arithmetic tokenisation
- [x] Two-pass expression evaluation
- [x] Operator precedence
- [x] Chained operations
- [x] Floating-point arithmetic
- [ ] Unary negation support
- [ ] Expression validation
- [ ] Robust exception handling
- [ ] Dynamic display font scaling
- [ ] Automated unit testing
- [ ] Further code refactoring and optimisation

## Learning Objectives

This project provides practical experience with:

- Object-oriented programming in Python
- Event-driven programming
- Lambda expressions and closures
- GUI development and geometry management
- Lexical analysis and tokenisation
- Arithmetic expression evaluation
- Operator precedence and associativity
- List manipulation and slice assignment
- Debugging and software testing

## Project Status

**Current version: v1.0**

Core arithmetic functionality has been implemented and manually tested. Further development will focus on improving reliability, input validation and usability.

This project is primarily educational and will continue to evolve as part of my programming journey.

