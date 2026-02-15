"""Light and dark theme styles and CQL highlighter colors."""
THEME_LIGHT = "light"
THEME_DARK = "dark"


def get_app_stylesheet(theme: str) -> str:
    if theme == THEME_DARK:
        return """
            QMainWindow, QWidget { background-color: #2d2d2d; color: #e0e0e0; }
            QToolBar { background-color: #3d3d3d; border: none; spacing: 8px; }
            QToolBar QToolButton, QToolBar QPushButton { background-color: #4d4d4d; color: #e0e0e0; border: 1px solid #5d5d5d; padding: 4px 8px; }
            QToolBar QToolButton:hover, QToolBar QPushButton:hover { background-color: #5d5d5d; }
            QToolBar QLabel { color: #e0e0e0; }
            QComboBox { background-color: #3d3d3d; color: #e0e0e0; border: 1px solid #5d5d5d; padding: 2px 8px; min-height: 20px; }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView { background-color: #3d3d3d; color: #e0e0e0; }
            QStatusBar { background-color: #3d3d3d; color: #b0b0b0; }
            QSplitter::handle { background-color: #4d4d4d; width: 2px; height: 2px; }
            QTreeWidget { background-color: #2d2d2d; color: #e0e0e0; border: none; }
            QTreeWidget::item { padding: 2px; }
            QTreeWidget::item:selected { background-color: #4a7ab5; color: white; }
            QTextEdit, QPlainTextEdit { background-color: #1e1e1e; color: #e0e0e0; border: 1px solid #3d3d3d; }
            QTableWidget { background-color: #2d2d2d; color: #e0e0e0; gridline-color: #4d4d4d; }
            QTableWidget::item { padding: 2px; }
            QHeaderView::section { background-color: #3d3d3d; color: #e0e0e0; padding: 4px; border: none; }
            QLabel { background-color: #3d3d3d; color: #e0e0e0; }
        """
    # Light (default)
    return """
        QMainWindow, QWidget { background-color: #f5f5f5; color: #333; }
        QToolBar { background-color: #fff; border: none; spacing: 8px; }
        QToolBar QToolButton, QToolBar QPushButton { background-color: #f0f0f0; color: #333; border: 1px solid #ccc; padding: 4px 8px; }
        QToolBar QToolButton:hover, QToolBar QPushButton:hover { background-color: #e5e5e5; }
        QToolBar QLabel { color: #333; }
        QComboBox { background-color: #fff; color: #333; border: 1px solid #ccc; padding: 2px 8px; min-height: 20px; }
        QComboBox::drop-down { border: none; }
        QComboBox QAbstractItemView { background-color: #fff; color: #333; }
        QStatusBar { background-color: #fff; color: #666; }
        QSplitter::handle { background-color: #ddd; width: 2px; height: 2px; }
        QTreeWidget { background-color: #fff; color: #333; border: 1px solid #ddd; }
        QTreeWidget::item { padding: 2px; }
        QTreeWidget::item:selected { background-color: #5B9BD5; color: white; }
        QTextEdit, QPlainTextEdit { background-color: #fff; color: #333; border: 1px solid #ccc; }
        QTableWidget { background-color: #fff; color: #333; gridline-color: #e0e0e0; }
        QTableWidget::item { padding: 2px; }
        QHeaderView::section { background-color: #f0f0f0; color: #333; padding: 4px; border: none; }
    """


def get_tab_stylesheet(theme: str) -> str:
    if theme == THEME_DARK:
        return """
            QTabWidget::pane {
                border: 1px solid #4d4d4d;
                border-top: none;
                margin-top: 0;
                padding: 0;
                background-color: #1e1e1e;
            }
            QTabWidget::tab-bar { left: 0; }
            QTabWidget::right-corner {
                subcontrol-position: top right;
                width: 32px;
                height: 30px;
            }
            QTabBar::tab:selected {
                background: #5B9BD5;
                color: white;
                font-weight: bold;
            }
            QTabBar::tab:!selected {
                background: #4d4d4d;
                color: #b0b0b0;
            }
            QTabBar::tab { margin-right: 2px; padding: 4px 8px; }
        """
    return """
        QTabWidget::pane {
            border: 1px solid #6a6a6a;
            border-top: none;
            margin-top: 0;
            padding: 0;
        }
        QTabWidget::tab-bar { left: 0; }
        QTabWidget::right-corner {
            subcontrol-position: top right;
            width: 32px;
            height: 30px;
        }
        QTabBar::tab:selected {
            background: #5B9BD5;
            color: white;
            font-weight: bold;
        }
        QTabBar::tab:!selected {
            background: #e0e0e0;
            color: #333;
        }
        QTabBar::tab { margin-right: 2px; padding: 4px 8px; }
    """


def get_tab_add_button_style(theme: str) -> str:
    if theme == THEME_DARK:
        return "QPushButton { border: 1px solid #5d5d5d; background: #4d4d4d; } QPushButton:hover { background: #5d5d5d; }"
    return "QPushButton { border: 1px solid #6a6a6a; background: #e8e8e8; } QPushButton:hover { background: #d0d0d0; }"


def get_close_button_style(theme: str) -> str:
    if theme == THEME_DARK:
        return "QToolButton { border: none; background: transparent; } QToolButton:hover { background: #5d5d5d; border-radius: 2px; }"
    return "QToolButton { border: none; background: transparent; } QToolButton:hover { background: #c0c0c0; border-radius: 2px; }"


def get_highlighter_colors(theme: str) -> dict:
    """Return dict: comment, string, keyword, literal (each as (r,g,b) or hex)."""
    if theme == THEME_DARK:
        return {
            "comment": (0x80, 0x80, 0x80),
            "string": (0xCE, 0x91, 0x7A),
            "keyword": (0x56, 0x9C, 0xD6),
            "literal": (0x6A, 0x99, 0x6A),
        }
    return {
        "comment": (0x80, 0x80, 0x80),
        "string": (0xC4, 0x8B, 0x5A),
        "keyword": (0x33, 0x99, 0xCC),
        "literal": (0x52, 0xA5, 0x52),
    }
