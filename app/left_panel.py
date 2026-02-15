"""Left panel: connection list and tree of keyspaces/tables + info grid."""
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QSplitter,
    QTreeWidget,
    QTreeWidgetItem,
    QMenu,
    QHeaderView,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction, QIcon

import qtawesome as qta

from .connection_manager import ConnectionConfig, load_connections
from .info_panel import InfoPanel

# Role to store Python data on tree items
ROLE_CONNECTION = Qt.ItemDataRole.UserRole + 1
ROLE_KEYSPACE = Qt.ItemDataRole.UserRole + 2
ROLE_TABLE = Qt.ItemDataRole.UserRole + 3
ROLE_TYPE = Qt.ItemDataRole.UserRole + 4  # "connection" | "keyspace" | "table"

ICON_DB = "fa5s.database"
ICON_DOC = "fa5s.file-alt"
ICON_TABLE = "fa5s.table"


def _icon(name: str, color: str = "gray"):
    try:
        return qta.icon(name, color=color)
    except Exception:
        return qta.icon("fa5s.circle", color=color)


class LeftPanel(QWidget):
    add_connection_requested = pyqtSignal()
    connect_requested = pyqtSignal(ConnectionConfig)
    remove_connection_requested = pyqtSignal(ConnectionConfig)
    show_connection_info_requested = pyqtSignal(ConnectionConfig)
    use_keyspace_requested = pyqtSignal(str)
    drop_keyspace_requested = pyqtSignal(str)
    show_keyspace_schema_requested = pyqtSignal(str)
    show_table_schema_requested = pyqtSignal(str, str)
    query_requested = pyqtSignal(str)  # CQL to insert in editor

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        splitter = QSplitter(Qt.Orientation.Vertical)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Connections"])
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._on_context_menu)
        splitter.addWidget(self.tree)
        self.info_panel = InfoPanel(self)
        splitter.addWidget(self.info_panel)
        splitter.setSizes([280, 220])
        layout.addWidget(splitter)

    def reload_connections(self, configs: list[ConnectionConfig], connected_config: ConnectionConfig | None):
        self.tree.clear()
        for cfg in configs:
            item = QTreeWidgetItem([cfg.name])
            item.setData(0, ROLE_TYPE, "connection")
            item.setData(0, ROLE_CONNECTION, cfg)
            is_connected = connected_config and connected_config.name == cfg.name
            item.setIcon(0, _icon(ICON_DB, "green" if is_connected else "gray"))
            self.tree.addTopLevelItem(item)
            if is_connected:
                # Populate keyspaces when connected
                self._populate_keyspaces(item)

    def _populate_keyspaces(self, connection_item: QTreeWidgetItem):
        connection_item.takeChildren()
        cfg = connection_item.data(0, ROLE_CONNECTION)
        if not cfg:
            return
        keyspaces = getattr(self, "_keyspaces_for_connection", None) or []
        if callable(keyspaces):
            keyspaces = keyspaces()
        for ks in keyspaces:
            child = QTreeWidgetItem(connection_item, [ks])
            child.setData(0, ROLE_TYPE, "keyspace")
            child.setData(0, ROLE_KEYSPACE, ks)
            child.setIcon(0, _icon(ICON_DOC, "gray"))
            connection_item.addChild(child)

    def set_keyspaces_provider(self, func):
        self._keyspaces_for_connection = func

    def set_current_keyspace(self, keyspace: str):
        """Mark keyspace as 'used' (green icon) and populate tables."""
        def visit(item: QTreeWidgetItem):
            if item.data(0, ROLE_TYPE) == "keyspace":
                ks = item.data(0, ROLE_KEYSPACE)
                item.setIcon(0, _icon(ICON_DOC, "green" if ks == keyspace else "gray"))
                if ks == keyspace:
                    item.takeChildren()
                    tables = getattr(self, "_tables_for_keyspace", None)
                    if callable(tables):
                        for t in tables(ks):
                            sub = QTreeWidgetItem(item, [t])
                            sub.setData(0, ROLE_TYPE, "table")
                            sub.setData(0, ROLE_KEYSPACE, ks)
                            sub.setData(0, ROLE_TABLE, t)
                            sub.setIcon(0, _icon(ICON_TABLE))
                            item.addChild(sub)
            for i in range(item.childCount()):
                visit(item.child(i))
        for i in range(self.tree.topLevelItemCount()):
            visit(self.tree.topLevelItem(i))

    def set_tables_provider(self, func):
        self._tables_for_keyspace = func

    def _on_context_menu(self, pos):
        item = self.tree.itemAt(pos)
        if not item:
            self._menu_empty(pos)
            return
        t = item.data(0, ROLE_TYPE)
        if t == "connection":
            self._menu_connection(item, pos)
        elif t == "keyspace":
            self._menu_keyspace(item, pos)
        elif t == "table":
            self._menu_table(item, pos)

    def _menu_empty(self, pos):
        menu = QMenu(self)
        add = menu.addAction("Add connection")
        add.triggered.connect(self.add_connection_requested.emit)
        menu.exec(self.tree.mapToGlobal(pos))

    def _menu_connection(self, item: QTreeWidgetItem, pos):
        cfg = item.data(0, ROLE_CONNECTION)
        if not cfg:
            return
        menu = QMenu(self)
        conn = menu.addAction("Connect")
        conn.triggered.connect(lambda: self.connect_requested.emit(cfg))
        info = menu.addAction("Show information")
        info.triggered.connect(lambda: self.show_connection_info_requested.emit(cfg))
        rem = menu.addAction("Remove")
        rem.triggered.connect(lambda: self.remove_connection_requested.emit(cfg))
        menu.exec(self.tree.mapToGlobal(pos))

    def _menu_keyspace(self, item: QTreeWidgetItem, pos):
        ks = item.data(0, ROLE_KEYSPACE)
        if not ks:
            return
        menu = QMenu(self)
        use = menu.addAction("Use keyspace")
        use.triggered.connect(lambda: self.use_keyspace_requested.emit(ks))
        drop = menu.addAction("Drop keyspace")
        drop.triggered.connect(lambda: self.drop_keyspace_requested.emit(ks))
        schema = menu.addAction("Show schema")
        schema.triggered.connect(lambda: self.show_keyspace_schema_requested.emit(ks))
        menu.exec(self.tree.mapToGlobal(pos))

    def _menu_table(self, item: QTreeWidgetItem, pos):
        ks = item.data(0, ROLE_KEYSPACE)
        table = item.data(0, ROLE_TABLE)
        if not ks or not table:
            return
        menu = QMenu(self)
        schema = menu.addAction("Show schema")
        schema.triggered.connect(lambda: self.show_table_schema_requested.emit(ks, table))
        menu.addSeparator()
        sel = menu.addAction("SELECT")
        sel.triggered.connect(lambda: self.query_requested.emit(f"SELECT * FROM {ks}.{table} LIMIT 100;"))
        upd = menu.addAction("UPDATE")
        upd.triggered.connect(lambda: self.query_requested.emit(f"UPDATE {ks}.{table} SET ... WHERE ...;"))
        dele = menu.addAction("DELETE")
        dele.triggered.connect(lambda: self.query_requested.emit(f"DELETE FROM {ks}.{table} WHERE ...;"))
        menu.addSeparator()
        trun = menu.addAction("TRUNCATE")
        trun.triggered.connect(lambda: self.query_requested.emit(f"TRUNCATE {ks}.{table};"))
        drop = menu.addAction("DROP")
        drop.triggered.connect(lambda: self.query_requested.emit(f"DROP TABLE {ks}.{table};"))
        menu.exec(self.tree.mapToGlobal(pos))
