"""CQL autocomplete for keyspaces, tables, and columns."""
from PyQt6.QtWidgets import QCompleter
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItemModel, QStandardItem


# CQL reserved and common keywords (Cassandra CQL)
CQL_KEYWORDS = [
    # Reserved
    "ADD", "ALLOW", "ALTER", "AND", "APPLY", "ASC", "AUTHORIZE", "BATCH", "BEGIN",
    "BY", "COLUMNFAMILY", "CREATE", "DELETE", "DESC", "DESCRIBE", "DROP", "ENTRIES",
    "EXECUTE", "FROM", "FULL", "GRANT", "IF", "IN", "INDEX", "INFINITY", "INSERT",
    "INTO", "KEYSPACE", "LIMIT", "MODIFY", "NAN", "NORECURSIVE", "NOT", "NULL",
    "OF", "ON", "OR", "ORDER", "PRIMARY", "RENAME", "REPLACE", "REVOKE", "SCHEMA",
    "SELECT", "SET", "TABLE", "TO", "TOKEN", "TRUNCATE", "UNLOGGED", "UPDATE",
    "USE", "USING", "WHERE", "WITH",
    # Common non-reserved
    "VALUES", "FILTERING", "EXISTS", "STATIC", "COMPACT", "STORAGE", "TYPE",
    "DEFAULT", "CLUSTERING", "PARTITION", "PER", "PARTITION",
    # Type names
    "MAP", "LIST", "SET", "TUPLE", "UUID", "TEXT", "ASCII", "BIGINT", "BLOB",
    "BOOLEAN", "COUNTER", "DATE", "DECIMAL", "DOUBLE", "FLOAT", "FROZEN",
    "INET", "INT", "SMALLINT", "TINYINT", "TIMESTAMP", "TIMEUUID", "VARCHAR", "VARINT",
    "DURATION", "BITSTRING", "BYTE", "COMPLEX", "ENUM", "INTERVAL", "MACADDR",
]


def build_completion_model(
    keywords: list[str],
    keyspaces: list[str],
    tables: list[str],
    columns: list[str],
) -> QStandardItemModel:
    model = QStandardItemModel()
    for kw in keywords:
        item = QStandardItem(kw)
        item.setData("keyword", Qt.ItemDataRole.UserRole)
        model.appendRow(item)
    for ks in keyspaces:
        item = QStandardItem(ks)
        item.setData("keyspace", Qt.ItemDataRole.UserRole)
        model.appendRow(item)
    for t in tables:
        item = QStandardItem(t)
        item.setData("table", Qt.ItemDataRole.UserRole)
        model.appendRow(item)
    for c in columns:
        item = QStandardItem(c)
        item.setData("column", Qt.ItemDataRole.UserRole)
        model.appendRow(item)
    return model


class CQLCompleter(QCompleter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.setModel(build_completion_model(CQL_KEYWORDS, [], [], []))

    def set_extra_completions(
        self,
        keyspaces: list[str] | None = None,
        tables: list[str] | None = None,
        columns: list[str] | None = None,
    ):
        keyspaces = keyspaces or []
        tables = tables or []
        columns = columns or []
        self.setModel(
            build_completion_model(CQL_KEYWORDS, keyspaces, tables, columns)
        )
