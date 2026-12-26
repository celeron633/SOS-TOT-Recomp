"""Bilingual progress and errors."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QProgressBar


class Notice(QFrame):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.status = QLabel()
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        self.status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.status.setObjectName("hint")
        self.percent = QLabel()
        self.percent.setObjectName("field")

        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(8)
        self.bar.setValue(0)
        layout.addWidget(self.bar, 1)
        layout.addWidget(self.percent)

    def refresh(self, t, state, message, issue):
        self.setVisible(state in ("busy", "done"))
        self.status.setStyleSheet("color: #a53820; font-weight: bold" if state == "failed" else "")
        self.percent.setText(f"{self.bar.value()}%")
        self.status.setText(issue[0] if issue else t(*message))
