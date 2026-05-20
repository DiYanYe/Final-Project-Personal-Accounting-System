import os
import sys
import tkinter as tk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from gui import AccountGUI


def main():
    root = tk.Tk()
    AccountGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
