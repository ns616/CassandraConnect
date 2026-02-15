"""Query editor with CQL highlighting and autocomplete."""
from PyQt6.QtWidgets import QPlainTextEdit
from PyQt6.QtCore import Qt, QEvent, QTimer
from PyQt6.QtGui import QKeyEvent, QTextCursor

from .cql_highlighter import CQLHighlighter
from .cql_completer import CQLCompleter
from .theme import THEME_LIGHT


def get_word_under_cursor(editor: QPlainTextEdit) -> str:
    cursor = editor.textCursor()
    cursor.select(QTextCursor.SelectionType.WordUnderCursor)
    return cursor.selectedText().strip()


class QueryEditor(QPlainTextEdit):
    def __init__(self, parent=None, theme: str = THEME_LIGHT):
        super().__init__(parent)
        self.setPlaceholderText("Enter CQL query... (highlight one or more statements to execute only those)")
        self.setFont(self.font())
        self._highlighter = CQLHighlighter(self.document(), theme=theme)
        self._completer = CQLCompleter(self)
        self._completer.setWidget(self)
        self._completer.activated.connect(self._insert_completion)
        self._completer.popup().installEventFilter(self)

    def set_extra_completions(self, keyspaces=None, tables=None, columns=None):
        self._completer.set_extra_completions(keyspaces, tables, columns)

    def set_theme(self, theme: str) -> None:
        self._highlighter.set_theme(theme)

    def _rehighlight_after_completion(self) -> None:
        try:
            pos = self.textCursor().position()
            block = self.document().findBlock(pos)
            self._highlighter.rehighlightBlock(block)
        except Exception:
            pass
        self._highlighter.rehighlight()
        self.viewport().update()

    def _insert_completion(self, text: str):
        tc = self.textCursor()
        tc.select(QTextCursor.SelectionType.WordUnderCursor)
        tc.insertText(text)
        self.setTextCursor(tc)
        self.setFocus()
        QTimer.singleShot(0, self._rehighlight_after_completion)
        QTimer.singleShot(100, self._rehighlight_after_completion)

    def _completion_prefix(self) -> str:
        tc = self.textCursor()
        p = tc.position()
        text = self.toPlainText()[:p]
        # take last word fragment
        i = len(text) - 1
        while i >= 0 and (text[i].isalnum() or text[i] in "_.\"'"):
            i -= 1
        return text[i + 1 : p]

    def _show_completion(self):
        prefix = self._completion_prefix()
        if not prefix:
            self._completer.setCompletionPrefix("")
            self._completer.popup().hide()
            return
        self._completer.setCompletionPrefix(prefix)
        cr = self.cursorRect()
        cr.setWidth(self._completer.popup().sizeHintForColumn(0) + 20)
        self._completer.complete(cr)

    def _apply_completion_from_popup(self) -> bool:
        if not self._completer.popup().isVisible():
            return False
        popup = self._completer.popup()
        current_index = popup.currentIndex()
        if current_index.isValid():
            completion = current_index.data(Qt.ItemDataRole.DisplayRole)
        else:
            completion = self._completer.currentCompletion()
        if completion:
            self._insert_completion(str(completion))
        popup.hide()
        return True

    def eventFilter(self, obj, event):
        if obj is self._completer.popup() and event.type() == QEvent.Type.KeyPress:
            key = event.key()
            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Tab):
                if self._apply_completion_from_popup():
                    return True
        return super().eventFilter(obj, event)

    def keyPressEvent(self, e: QKeyEvent) -> None:
        if self._completer.popup().isVisible():
            if e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Tab):
                if self._apply_completion_from_popup():
                    e.accept()
                    return
            if e.key() == Qt.Key.Key_Escape:
                self._completer.popup().hide()
                e.accept()
                return
        if e.key() == Qt.Key.Key_Tab and not self._completion_prefix():
            # default tab behavior
            super().keyPressEvent(e)
            return
        super().keyPressEvent(e)
        # trigger completion on alphanumeric and dot
        if e.text() and (e.text().isalnum() or e.text() in "._\"'"):
            self._show_completion()

    def get_selected_or_all_text(self) -> str:
        tc = self.textCursor()
        if tc.hasSelection():
            return tc.selectedText()
        return self.toPlainText()

    def get_queries_to_run(self) -> list[str]:
        """Split selected or full text into individual CQL statements (semicolon-separated)."""
        text = self.get_selected_or_all_text()
        if not text.strip():
            return []
        parts = text.replace("\u2029", "\n").split(";")
        return [p.strip() for p in parts if p.strip()]
