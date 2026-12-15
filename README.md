# Personal Savings Calculator

A console-based Python application (**Beginner** level) for tracking personal savings goals, recording deposits and withdrawals, calculating completion progress, and estimating the time needed to reach each goal.

## Features
- **Create Savings Goals:** Add a new goal with a title, target amount, initial saved balance, and planned monthly contribution.
- **Deposits & Withdrawals:** Add funds to a goal or withdraw money with automatic balance validation (prevents withdrawing more than the current saved amount).
- **Progress Tracking:** View detailed statistics for each goal (amount saved, remaining amount, completion percentage, estimated months remaining) as well as total savings across all goals.
- **Delete Goals:** Remove completed or unneeded goals from the list.
- **Data Persistence (Bonus):** Automatically saves goals to `savings_goals.json` and loads them on startup.
- **Input Validation:** Handles invalid inputs gracefully (non-numeric values, empty strings, negative numbers) without crashing.

## Requirements & How to Run
- **Python 3.10+** (uses only standard library modules: `json`, `math`, `os`).
- Run the program from the project directory:
  ```bash
  python savings_calculator.py
