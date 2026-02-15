"""CQL syntax highlighter: theme-aware (light/dark) colors."""
from PyQt6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor
from PyQt6.QtCore import QRegularExpression

from .theme import THEME_LIGHT, get_highlighter_colors


class CQLHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None, theme: str = THEME_LIGHT):
        super().__init__(parent)
        self._rules: list[tuple] = []
        colors = get_highlighter_colors(theme)

        # Comments
        self._comment_format = QTextCharFormat()
        self._comment_format.setForeground(QColor(*colors["comment"]))
        self._comment_format.setFontItalic(True)
        self._rules.append((QRegularExpression(r"--[^\n]*"), self._comment_format))
        self._rules.append((QRegularExpression(r"//[^\n]*"), self._comment_format))
        self._comment_start = QRegularExpression(r"/\*")
        self._comment_end = QRegularExpression(r"\*/")

        # Strings
        self._string_fmt = QTextCharFormat()
        self._string_fmt.setForeground(QColor(*colors["string"]))
        self._rules.append((QRegularExpression(r"'[^']*'"), self._string_fmt))
        self._rules.append((QRegularExpression(r'"[^"]*"'), self._string_fmt))

        # Keywords
        self._keyword_fmt = QTextCharFormat()
        self._keyword_fmt.setForeground(QColor(*colors["keyword"]))
        self._keyword_fmt.setFontWeight(700)
        keywords = [
            "add", "allow", "alter", "and", "apply", "asc", "authorize", "batch", "begin",
            "by", "columnfamily", "create", "delete", "desc", "describe", "drop", "entries",
            "execute", "from", "full", "grant", "if", "in", "index", "infinity", "insert",
            "into", "keyspace", "limit", "modify", "nan", "norecursive", "not", "null",
            "of", "on", "or", "order", "primary", "rename", "replace", "revoke", "schema",
            "select", "set", "table", "to", "token", "truncate", "unlogged", "update",
            "use", "using", "where", "with",
            "values", "filtering", "exists", "static", "compact", "storage", "type",
            "default", "clustering", "partition", "per",
            "map", "list", "tuple", "uuid", "text", "ascii", "bigint", "blob",
            "boolean", "counter", "date", "decimal", "double", "float", "frozen",
            "inet", "int", "smallint", "tinyint", "timestamp", "timeuuid", "varchar", "varint",
            "duration", "bitstring", "byte", "complex", "enum", "interval", "macaddr",
        ]
        _ci = QRegularExpression.PatternOption.CaseInsensitiveOption
        for kw in keywords:
            self._rules.append((QRegularExpression(rf"\b{kw}\b", _ci), self._keyword_fmt))

        # Literals (case-insensitive: TRUE, true, etc.)
        self._literal_fmt = QTextCharFormat()
        self._literal_fmt.setForeground(QColor(*colors["literal"]))
        self._rules.append((QRegularExpression(r"\b(true|false)\b", _ci), self._literal_fmt))
        self._rules.append((QRegularExpression(r"\b\d+\b"), self._literal_fmt))
        self._rules.append((QRegularExpression(r"\bnull\b", _ci), self._literal_fmt))

    def set_theme(self, theme: str) -> None:
        colors = get_highlighter_colors(theme)
        self._comment_format.setForeground(QColor(*colors["comment"]))
        self._string_fmt.setForeground(QColor(*colors["string"]))
        self._keyword_fmt.setForeground(QColor(*colors["keyword"]))
        self._literal_fmt.setForeground(QColor(*colors["literal"]))
        self.rehighlight()

    def highlightBlock(self, text: str) -> None:
        for pattern, fmt in self._rules:
            it = pattern.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)

        self.setCurrentBlockState(0)
        start = self._comment_start.match(text, 0)
        if start.hasMatch():
            end = self._comment_end.match(text, start.capturedStart())
            if end.hasMatch():
                self.setFormat(
                    start.capturedStart(),
                    end.capturedEnd() - start.capturedStart(),
                    self._comment_format,
                )
            else:
                self.setFormat(start.capturedStart(), len(text) - start.capturedStart(), self._comment_format)
                self.setCurrentBlockState(1)
        elif self.previousBlockState() == 1:
            end = self._comment_end.match(text, 0)
            if end.hasMatch():
                self.setFormat(0, end.capturedEnd(), self._comment_format)
                self.setCurrentBlockState(0)
            else:
                self.setFormat(0, len(text), self._comment_format)
                self.setCurrentBlockState(1)
