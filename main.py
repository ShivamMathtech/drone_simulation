import sys

from PyQt6 import QtWidgets

from app.core.simulation import SimulationEngine
from app.ui.main_window import MainWindow


def main() -> int:
    app = QtWidgets.QApplication(sys.argv)
    engine = SimulationEngine()
    engine.start()
    window = MainWindow(engine)
    window.show()
    exit_code = app.exec()
    engine.stop()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
