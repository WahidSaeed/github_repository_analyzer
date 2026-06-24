import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from gui.main_window import MainWindow


def main() -> None:
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
