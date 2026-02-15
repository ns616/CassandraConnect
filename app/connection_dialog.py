"""Add/Edit connection dialog."""
from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QLabel,
    QMessageBox,
)
from PyQt6.QtCore import Qt

from .connection_manager import ConnectionConfig


class ConnectionDialog(QDialog):
    def __init__(self, parent=None, existing: ConnectionConfig | None = None):
        super().__init__(parent)
        self.existing = existing
        self.config: ConnectionConfig | None = None
        self.setWindowTitle("Edit Connection" if existing else "Add Connection")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("My Cassandra")
        if self.existing:
            self.name_edit.setText(self.existing.name)
        form.addRow("Connection Name:", self.name_edit)

        self.host_edit = QLineEdit()
        self.host_edit.setPlaceholderText("127.0.0.1")
        if self.existing:
            self.host_edit.setText(self.existing.host)
        else:
            self.host_edit.setText("127.0.0.1")
        form.addRow("Host:", self.host_edit)

        self.port_edit = QLineEdit()
        self.port_edit.setPlaceholderText("9042")
        if self.existing:
            self.port_edit.setText(str(self.existing.port))
        else:
            self.port_edit.setText("9042")
        form.addRow("Port:", self.port_edit)

        layout.addLayout(form)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.test_btn = QPushButton("Test")
        self.test_btn.clicked.connect(self._on_test)
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self._on_save)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(self.test_btn)
        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.cancel_btn)
        layout.addLayout(btn_row)

    def _get_config(self) -> ConnectionConfig | None:
        name = self.name_edit.text().strip()
        host = self.host_edit.text().strip()
        port_s = self.port_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation", "Connection name is required.")
            return None
        if not host:
            QMessageBox.warning(self, "Validation", "Host is required.")
            return None
        if not port_s:
            QMessageBox.warning(self, "Validation", "Port is required.")
            return None
        try:
            port = int(port_s)
        except ValueError:
            QMessageBox.warning(self, "Validation", "Port must be a number.")
            return None
        return ConnectionConfig(name=name, host=host, port=port)

    def _on_test(self):
        cfg = self._get_config()
        if not cfg:
            return
        try:
            from cassandra.cluster import Cluster
            c = Cluster(contact_points=[cfg.host], port=cfg.port)
            c.connect()
            c.shutdown()
            QMessageBox.information(self, "Test", "Connection successful.")
        except Exception as e:
            QMessageBox.critical(
                self, "Test Failed", f"Could not connect:\n{e}"
            )

    def _on_save(self):
        cfg = self._get_config()
        if not cfg:
            return
        self.config = cfg
        self.accept()

    def get_config(self) -> ConnectionConfig | None:
        return self.config
