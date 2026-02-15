"""Tabbed query editor with + button to add tabs."""
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTabWidget,
    QTabBar,
    QPushButton,
    QToolButton,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon

import qtawesome as qta

from .query_editor import QueryEditor
from .theme import THEME_LIGHT, get_tab_stylesheet, get_tab_add_button_style


def _icon(name: str, color: str = "gray"):
    try:
        return qta.icon(name, color=color)
    except Exception:
        return qta.icon("fa5s.square", color=color)


def _close_icon() -> QIcon:
    try:
        return qta.icon("fa5s.times", color="#555")
    except Exception:
        return qta.icon("fa5s.times", color="gray")


class QueryEditorTabs(QWidget):
    """Tab widget: + at right of tabs, close button on each tab, no full-width band."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self._tab_count = 0
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(False)
        tab_bar = self.tabs.tabBar()
        tab_bar.setDrawBase(False)
        tab_bar.setMinimumHeight(30)
        self._current_theme = THEME_LIGHT
        self.tabs.setStyleSheet(get_tab_stylesheet(self._current_theme))
        layout.addWidget(self.tabs)
        self._add_btn = QPushButton()
        self._add_btn.setIcon(_icon("fa5s.plus"))
        self._add_btn.setToolTip("New query")
        self._add_btn.setFixedSize(30, 30)
        self._add_btn.clicked.connect(self._add_tab)
        self._add_btn.setStyleSheet(get_tab_add_button_style(self._current_theme))
        self.tabs.setCornerWidget(self._add_btn, Qt.Corner.TopRightCorner)
        self._add_tab()

    def _add_tab(self):
        self._tab_count += 1
        editor = QueryEditor(self, theme=self._current_theme)
        title = f"Query {self._tab_count}"
        idx = self.tabs.addTab(editor, title)
        self.tabs.setCurrentWidget(editor)
        close_btn = QToolButton()
        close_btn.setIcon(_close_icon())
        close_btn.setToolTip("Close")
        close_btn.setFixedSize(20, 20)
        close_btn.setStyleSheet("QToolButton { border: none; background: transparent; } QToolButton:hover { background: #c0c0c0; border-radius: 2px; }")
        close_btn.clicked.connect(self._on_close_clicked)
        self.tabs.tabBar().setTabButton(idx, QTabBar.ButtonPosition.RightSide, close_btn)

    def _on_close_clicked(self):
        sender = self.sender()
        if not isinstance(sender, QWidget):
            return
        tab_bar = self.tabs.tabBar()
        for i in range(tab_bar.count()):
            if tab_bar.tabButton(i, QTabBar.ButtonPosition.RightSide) is sender:
                self._close_tab(i)
                return

    def _close_tab(self, index: int):
        if self.tabs.count() <= 1:
            return
        self.tabs.removeTab(index)

    def get_current_editor(self) -> QueryEditor | None:
        w = self.tabs.currentWidget()
        return w if isinstance(w, QueryEditor) else None

    def set_extra_completions_on_current(self, keyspaces=None, tables=None, columns=None):
        editor = self.get_current_editor()
        if editor:
            editor.set_extra_completions(keyspaces=keyspaces, tables=tables, columns=columns)

    def set_theme(self, theme: str) -> None:
        self._current_theme = theme
        self.tabs.setStyleSheet(get_tab_stylesheet(theme))
        self._add_btn.setStyleSheet(get_tab_add_button_style(theme))
        for i in range(self.tabs.count()):
            w = self.tabs.widget(i)
            if hasattr(w, "set_theme"):
                w.set_theme(theme)
