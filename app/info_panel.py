"""Info grid panel for schema/connection info."""
from PyQt6.QtWidgets import QTextEdit
from PyQt6.QtGui import QFont


class InfoPanel(QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFont(QFont("Monospace", 10))
        self.setPlaceholderText("Connection, keyspace, or table schema info will appear here.")

    def set_info(self, text: str) -> None:
        self.setPlainText(text)

    def clear_info(self) -> None:
        self.clear()
