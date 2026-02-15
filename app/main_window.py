"""Main application window."""
import csv
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QToolBar,
    QComboBox,
    QPushButton,
    QStatusBar,
    QFileDialog,
    QMessageBox,
    QLabel,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSettings

import qtawesome as qta

from .theme import THEME_LIGHT, THEME_DARK, get_app_stylesheet

from .connection_manager import (
    ConnectionConfig,
    load_connections,
    save_connections,
    CassandraClient,
)
from .connection_dialog import ConnectionDialog
from .left_panel import LeftPanel
from .query_editor_tabs import QueryEditorTabs
from .result_grid import ResultGrid


def _icon(name: str, color: str = "gray"):
    try:
        return qta.icon(name, color=color)
    except Exception:
        return qta.icon("fa5s.square", color=color)


class QueryRunner(QThread):
    finished = pyqtSignal(object)  # result or exception
    row = pyqtSignal(object)

    def __init__(self, client: CassandraClient, query: str):
        super().__init__()
        self.client = client
        self.query = query
        self._cancelled = False

    def run(self):
        try:
            if self._cancelled:
                return
            result = self.client.execute(self.query)
            rows = list(result)
            self.finished.emit(("ok", result.column_names, rows))
        except Exception as e:
            self.finished.emit(("error", str(e), None))

    def cancel(self):
        self._cancelled = True


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cassandra Connect")
        self.resize(1200, 800)

        self.client = CassandraClient()
        self._connections: list[ConnectionConfig] = load_connections()
        self._current_keyspace: str | None = None
        self._runner: QueryRunner | None = None

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(4, 4, 4, 4)

        # --- Top controls ---
        toolbar = QToolBar()
        toolbar.setMovable(False)
        add_conn_btn = QPushButton()
        add_conn_btn.setIcon(_icon("fa5s.plus","green"))
        add_conn_btn.setToolTip("Add connection")
        add_conn_btn.setFixedHeight(28)
        add_conn_btn.setMaximumWidth(36)
        add_conn_btn.clicked.connect(self._on_add_connection)
        toolbar.addWidget(add_conn_btn)

        self._theme_btn = QPushButton()
        self._theme_btn.setIcon(_icon("fa5s.moon", "yellow"))
        self._theme_btn.setToolTip("Dark mode")
        self._theme_btn.setFixedHeight(28)
        self._theme_btn.setMaximumWidth(36)
        self._theme_btn.clicked.connect(self._on_toggle_theme)
        toolbar.addWidget(self._theme_btn)

        toolbar.addWidget(QLabel("Keyspace:"))
        self.keyspace_combo = QComboBox()
        self.keyspace_combo.setMinimumWidth(180)
        self.keyspace_combo.currentTextChanged.connect(self._on_keyspace_selected)
        toolbar.addWidget(self.keyspace_combo)


        self.execute_btn = QPushButton("Execute")
        self.execute_btn.setIcon(_icon("fa5s.play", "green"))
        self.execute_btn.clicked.connect(self._on_execute)
        toolbar.addWidget(self.execute_btn)
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setIcon(_icon("fa5s.stop", "red"))
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._on_stop)
        toolbar.addWidget(self.stop_btn)


        export_btn = QPushButton("Export")
        export_btn.setIcon(_icon("fa5s.file-export", "teal"))
        export_btn.clicked.connect(self._on_export)
        toolbar.addWidget(export_btn)
        save_btn = QPushButton("Save")
        save_btn.setIcon(_icon("fa5s.save", "teal"))
        save_btn.clicked.connect(self._on_save_query)
        toolbar.addWidget(save_btn)

        main_layout.addWidget(toolbar)

        # --- Content: left | (editor + result/info) ---
        horiz = QSplitter(Qt.Orientation.Horizontal)
        self.left_panel = LeftPanel(self)
        self.left_panel.set_keyspaces_provider(self._get_keyspaces)
        self.left_panel.set_tables_provider(self._get_tables)
        self.left_panel.add_connection_requested.connect(self._on_add_connection)
        self.left_panel.connect_requested.connect(self._on_connect)
        self.left_panel.remove_connection_requested.connect(self._on_remove_connection)
        self.left_panel.show_connection_info_requested.connect(self._on_show_connection_info)
        self.left_panel.use_keyspace_requested.connect(self._on_use_keyspace)
        self.left_panel.drop_keyspace_requested.connect(self._on_drop_keyspace)
        self.left_panel.show_keyspace_schema_requested.connect(self._on_show_keyspace_schema)
        self.left_panel.show_table_schema_requested.connect(self._on_show_table_schema)
        self.left_panel.query_requested.connect(self._insert_query)
        horiz.addWidget(self.left_panel)

        right_split = QSplitter(Qt.Orientation.Vertical)
        self.query_editor_tabs = QueryEditorTabs(self)
        self.query_editor_tabs.tabs.currentChanged.connect(lambda: self._update_completions())
        self.result_grid = ResultGrid(self)
        right_split.addWidget(self.query_editor_tabs)
        right_split.addWidget(self.result_grid)
        right_split.setSizes([400, 300])
        horiz.addWidget(right_split)
        horiz.setSizes([220, 900])
        main_layout.addWidget(horiz)

        # --- Status bar ---
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        self._connection_label = QLabel("")
        self.status_bar.addPermanentWidget(self._connection_label)

        self._refresh_left_panel()
        self._update_completions()

        settings = QSettings("CassandraConnect", "App")
        saved_theme = settings.value("theme", THEME_LIGHT, type=str)
        self._current_theme = saved_theme if saved_theme in (THEME_LIGHT, THEME_DARK) else THEME_LIGHT
        self._apply_theme(self._current_theme)

    def _apply_theme(self, theme: str) -> None:
        self._current_theme = theme
        app = QApplication.instance()
        if app:
            app.setStyleSheet(get_app_stylesheet(theme))
        self.query_editor_tabs.set_theme(theme)
        if theme == THEME_DARK:
            self._theme_btn.setIcon(_icon("fa5s.sun", "white"))
            self._theme_btn.setToolTip("Light mode")
        else:
            self._theme_btn.setIcon(_icon("fa5s.moon"))
            self._theme_btn.setToolTip("Dark mode")
        QSettings("CassandraConnect", "App").setValue("theme", theme)

    def _on_toggle_theme(self) -> None:
        self._current_theme = THEME_DARK if self._current_theme == THEME_LIGHT else THEME_LIGHT
        self._apply_theme(self._current_theme)

    def _refresh_left_panel(self):
        connected = self.client.config if self.client.is_connected else None
        self.left_panel.reload_connections(self._connections, connected)

    def _get_keyspaces(self) -> list[str]:
        return self.client.get_keyspaces() if self.client.is_connected else []

    def _get_tables(self, keyspace: str) -> list[str]:
        return self.client.get_tables(keyspace) if self.client.is_connected else []

    def _update_completions(self):
        keyspaces = self._get_keyspaces()
        tables = []
        columns = []
        if self._current_keyspace:
            tables = self._get_tables(self._current_keyspace)
            if tables:
                for t in tables[:20]:  # limit columns source
                    meta = self.client.get_table_metadata(self._current_keyspace, t)
                    if meta:
                        columns.extend(meta.columns.keys())
        self.query_editor_tabs.set_extra_completions_on_current(
            keyspaces=keyspaces, tables=tables, columns=list(set(columns))
        )

    def _on_add_connection(self):
        dlg = ConnectionDialog(self)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        cfg = dlg.get_config()
        if not cfg:
            return
        if any(c.name == cfg.name for c in self._connections):
            QMessageBox.warning(self, "Duplicate", f"Connection '{cfg.name}' already exists.")
            return
        self._connections.append(cfg)
        save_connections(self._connections)
        self._refresh_left_panel()
        self.status_bar.showMessage(f"Added connection: {cfg.name}", 3000)

    def _on_connect(self, cfg: ConnectionConfig):
        try:
            self.client.connect(cfg)
            self._refresh_left_panel()
            keyspaces = self.client.get_keyspaces()
            self.keyspace_combo.clear()
            self.keyspace_combo.addItems([""] + keyspaces)
            self._update_completions()
            self._update_status_connection()
            self.status_bar.showMessage(f"Connected: {cfg.name}", 3000)
        except Exception as e:
            QMessageBox.critical(self, "Connection failed", str(e))

    def _on_remove_connection(self, cfg: ConnectionConfig):
        if self.client.config and self.client.config.name == cfg.name:
            self.client.disconnect()
            self.keyspace_combo.clear()
            self._current_keyspace = None
            self._update_status_connection()
        self._connections = [c for c in self._connections if c.name != cfg.name]
        save_connections(self._connections)
        self._refresh_left_panel()
        self._update_completions()

    def _on_show_connection_info(self, cfg: ConnectionConfig):
        text = f"Connection: {cfg.name}\nHost: {cfg.host}\nPort: {cfg.port}\n"
        if self.client.config and self.client.config.name == cfg.name:
            text += "Status: Connected\n"
            text += "Keyspaces: " + ", ".join(self.client.get_keyspaces())
        else:
            text += "Status: Disconnected"
        self.left_panel.info_panel.set_info(text)

    def _on_keyspace_selected(self, keyspace: str):
        if not keyspace or not self.client.is_connected:
            self._current_keyspace = None
        else:
            self.client.set_keyspace(keyspace)
            self._current_keyspace = keyspace
            self.left_panel.set_current_keyspace(keyspace)
        self._update_completions()
        self._update_status_connection()

    def _on_use_keyspace(self, keyspace: str):
        self.client.set_keyspace(keyspace)
        self._current_keyspace = keyspace
        idx = self.keyspace_combo.findText(keyspace)
        if idx >= 0:
            self.keyspace_combo.setCurrentIndex(idx)
        self.left_panel.set_current_keyspace(keyspace)
        self._update_completions()
        self._update_status_connection()

    def _on_drop_keyspace(self, keyspace: str):
        self._insert_query(f"DROP KEYSPACE IF EXISTS {keyspace};")

    def _on_show_keyspace_schema(self, keyspace: str):
        meta = self.client.get_keyspace_metadata(keyspace)
        if not meta:
            self.left_panel.info_panel.set_info(f"No metadata for keyspace: {keyspace}")
            return
        repl = getattr(meta, "replication_strategy", None) or getattr(meta, "strategy_class", "")
        lines = [f"KEYSPACE {keyspace}", f"  replication: {repl}"]
        for name in sorted(getattr(meta, "tables", {}).keys()):
            lines.append(f"  TABLE {name}")
        self.left_panel.info_panel.set_info("\n".join(lines))

    def _on_show_table_schema(self, keyspace: str, table: str):
        meta = self.client.get_table_metadata(keyspace, table)
        if not meta:
            self.left_panel.info_panel.set_info(f"No metadata for {keyspace}.{table}")
            return
        lines = [f"TABLE {keyspace}.{table}"]
        for col_name in sorted(getattr(meta, "columns", {}).keys()):
            col = meta.columns[col_name]
            cql_type = getattr(col, "cql_type", getattr(col, "data_type", str(type(col))))
            lines.append(f"  {col_name} : {cql_type}")
        self.left_panel.info_panel.set_info("\n".join(lines))

    def _insert_query(self, cql: str):
        editor = self.query_editor_tabs.get_current_editor()
        if editor:
            editor.setPlainText(editor.toPlainText() + "\n" + cql)

    def _on_execute(self):
        if not self.client.is_connected:
            self.status_bar.showMessage("Not connected to any cluster.")
            return
        editor = self.query_editor_tabs.get_current_editor()
        if not editor:
            return
        queries = editor.get_queries_to_run()
        if not queries:
            self.status_bar.showMessage("No query to run. Enter or select a CQL statement.")
            return
        self.execute_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self._runner = QueryRunner(self.client, queries[0])
        self._runner.finished.connect(self._on_query_finished)
        self._runner.start()

    def _on_query_finished(self, result):
        self.execute_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self._runner = None
        if result[0] == "error":
            self.status_bar.showMessage(f"Error: {result[1]}", 10000)
            QMessageBox.critical(self, "Query failed", result[1])
            return
        _, columns, rows = result
        self.result_grid.set_result(columns, rows)
        self.status_bar.showMessage(f"Retrieved {len(rows)} row(s)")

    def _on_stop(self):
        if self._runner:
            self._runner.cancel()
            self.status_bar.showMessage("Stopping...")

    def _on_export(self):
        cols, rows = self.result_grid.get_data_for_export()
        if not cols:
            self.status_bar.showMessage("No result to export.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export to CSV", "", "CSV (*.csv)")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(cols)
                w.writerows(rows)
            self.status_bar.showMessage(f"Exported to {path}", 3000)
        except Exception as e:
            QMessageBox.critical(self, "Export failed", str(e))

    def _on_save_query(self):
        editor = self.query_editor_tabs.get_current_editor()
        if not editor:
            return
        text = editor.toPlainText()
        if not text.strip():
            self.status_bar.showMessage("Nothing to save.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save CQL", "", "CQL (*.cql);;All (*)")
        if not path:
            return
        try:
            Path(path).write_text(text, encoding="utf-8")
            self.status_bar.showMessage(f"Saved to {path}", 3000)
        except Exception as e:
            QMessageBox.critical(self, "Save failed", str(e))

    def _update_status_connection(self):
        if self.client.is_connected and self.client.config:
            ks = self._current_keyspace or ""
            self._connection_label.setText(f"Connection: {self.client.config.name}, Keyspace: {ks}")
        else:
            self._connection_label.setText("")

    def closeEvent(self, event):
        if self._runner:
            self._runner.cancel()
        self.client.disconnect()
        event.accept()
