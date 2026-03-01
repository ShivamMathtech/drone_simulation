from typing import Optional

from PyQt6 import QtCore, QtWidgets


class PanelWidget(QtWidgets.QFrame):
    def __init__(self, title: str, parent: Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(parent)
        self.setFrameShape(QtWidgets.QFrame.Shape.StyledPanel)
        self.setStyleSheet("QFrame { background-color: #12151a; color: #e5e7eb; }")
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        title_label = QtWidgets.QLabel(title)
        title_label.setStyleSheet("QLabel { font-weight: 600; }")
        layout.addWidget(title_label)
        self.body = QtWidgets.QWidget()
        layout.addWidget(self.body)


class StatRow(QtWidgets.QWidget):
    def __init__(self, label: str, parent: Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(parent)
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.label = QtWidgets.QLabel(label)
        self.value = QtWidgets.QLabel("--")
        self.value.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.label)
        layout.addWidget(self.value)


class ControlButton(QtWidgets.QPushButton):
    def __init__(self, text: str, parent: Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(text, parent)
        self.setStyleSheet(
            "QPushButton { background-color: #1f2937; color: #e5e7eb; padding: 6px; }"
            "QPushButton:hover { background-color: #374151; }"
        )
