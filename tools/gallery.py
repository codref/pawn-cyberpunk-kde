#!/usr/bin/env python3
"""Widget gallery: every common Qt widget and state in one window, for checking the theme.

    python tools/gallery.py [--menu] [--quit-after SECONDS]
"""
from __future__ import annotations

import sys

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDial, QGridLayout, QGroupBox, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QListWidget, QMainWindow, QMenu, QProgressBar, QPushButton, QRadioButton,
    QScrollBar, QSlider, QSpinBox, QStatusBar, QTabWidget, QTextEdit, QToolBar, QToolButton,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)


def main() -> int:
    app = QApplication(sys.argv)
    win = QMainWindow()
    win.setWindowTitle("Pawn Cyberpunk gallery")
    menu = win.menuBar()
    file_menu = menu.addMenu("&File")
    for name in ("New", "Open…", "Save"):
        file_menu.addAction(name)
    menu.addMenu("&Edit")
    menu.addMenu("&View")

    tb = QToolBar("main")
    for name in ("Run", "Split", "Find"):
        tb.addAction(name)
    toggled = tb.addAction("Pinned")
    toggled.setCheckable(True)
    toggled.setChecked(True)
    win.addToolBar(tb)

    central = QWidget()
    grid = QGridLayout(central)

    # buttons
    g1 = QGroupBox("Buttons")
    v = QVBoxLayout(g1)
    v.addWidget(QPushButton("Execute"))
    t = QPushButton("Toggled")
    t.setCheckable(True)
    t.setChecked(True)
    v.addWidget(t)
    d = QPushButton("Disabled")
    d.setEnabled(False)
    v.addWidget(d)
    mb = QPushButton("With menu")
    m = QMenu(mb)
    m.addAction("One")
    mb.setMenu(m)
    v.addWidget(mb)
    row = QHBoxLayout()
    for txt, chk in (("Tool", False), ("On", True)):
        b = QToolButton()
        b.setText(txt)
        b.setCheckable(True)
        b.setChecked(chk)
        row.addWidget(b)
    v.addLayout(row)
    grid.addWidget(g1, 0, 0)

    # checks
    g2 = QGroupBox("Checks")
    v = QVBoxLayout(g2)
    c1 = QCheckBox("Checked")
    c1.setChecked(True)
    v.addWidget(c1)
    v.addWidget(QCheckBox("Unchecked"))
    c3 = QCheckBox("Partial")
    c3.setTristate(True)
    c3.setCheckState(Qt.CheckState.PartiallyChecked)
    v.addWidget(c3)
    r1 = QRadioButton("Selected")
    r1.setChecked(True)
    v.addWidget(r1)
    v.addWidget(QRadioButton("Other"))
    c4 = QCheckBox("Disabled")
    c4.setChecked(True)
    c4.setEnabled(False)
    v.addWidget(c4)
    grid.addWidget(g2, 0, 1)

    # inputs
    g3 = QGroupBox("Inputs")
    v = QVBoxLayout(g3)
    le = QLineEdit()
    le.setPlaceholderText("search…")
    v.addWidget(le)
    focused = QLineEdit("focused field")
    v.addWidget(focused)
    cb = QComboBox()
    cb.addItems(["Plasma (Wayland)", "Plasma (X11)"])
    v.addWidget(cb)
    ecb = QComboBox()
    ecb.setEditable(True)
    ecb.addItems(["editable"])
    v.addWidget(ecb)
    sp = QSpinBox()
    sp.setValue(42)
    v.addWidget(sp)
    grid.addWidget(g3, 0, 2)

    # ranges
    g4 = QGroupBox("Ranges")
    v = QVBoxLayout(g4)
    s = QSlider(Qt.Orientation.Horizontal)
    s.setValue(60)
    v.addWidget(s)
    p = QProgressBar()
    p.setValue(64)
    v.addWidget(p)
    p2 = QProgressBar()
    p2.setValue(30)
    p2.setTextVisible(False)
    v.addWidget(p2)
    sb = QScrollBar(Qt.Orientation.Horizontal)
    sb.setValue(30)
    v.addWidget(sb)
    dial = QDial()
    dial.setFixedHeight(60)
    v.addWidget(dial)
    grid.addWidget(g4, 1, 0)

    # views
    tabs = QTabWidget()
    tree = QTreeWidget()
    tree.setHeaderLabels(["Name", "Age"])
    for name in ("Analyses", "Captures", "Library"):
        it = QTreeWidgetItem([name, "3d"])
        for child in ("one", "two"):
            QTreeWidgetItem(it, [child, "1h"])
        tree.addTopLevelItem(it)
    tree.expandAll()
    tree.setCurrentItem(tree.topLevelItem(1))
    tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    tabs.addTab(tree, "Tree")
    lst = QListWidget()
    lst.addItems([f"Item {i}" for i in range(12)])
    lst.setCurrentRow(2)
    tabs.addTab(lst, "List")
    te = QTextEdit()
    te.setPlainText("// notes\nplain text editor")
    tabs.addTab(te, "Text")
    grid.addWidget(tabs, 1, 1, 1, 2)

    lbl = QLabel('<a href="#">a link</a> · plain label')
    grid.addWidget(lbl, 2, 0, 1, 3)

    win.setCentralWidget(central)
    st = QStatusBar()
    st.showMessage("ready")
    win.setStatusBar(st)
    win.resize(980, 720)
    win.show()
    focused.setFocus()
    focused.selectAll()

    if "--menu" in sys.argv:
        # pop a context menu on its own so it can be screenshotted
        # Dolphin-like: theme icons, shortcuts, a submenu that opens on its own
        from PySide6.QtGui import QIcon, QKeySequence
        ctx = QMenu(win)

        def add(menu, text, icon=None, keys=None):
            act = menu.addAction(QIcon.fromTheme(icon) if icon else QIcon(), text)
            if keys:
                act.setShortcut(QKeySequence(keys))
            return act

        add(ctx, "Open in New Tab", "tab-new")
        add(ctx, "Open in New Window", "window-new")
        sub = ctx.addMenu(QIcon.fromTheme("system-run"), "Open Folder With")
        for name, icon in (("Kate", "kate"), ("Filelight", "filelight"), ("Other Application…", "")):
            add(sub, name, icon)
        ctx.addSeparator()
        add(ctx, "Cut", "edit-cut", "Ctrl+X")
        add(ctx, "Copy", "edit-copy", "Ctrl+C")
        add(ctx, "Copy Location", "edit-copy-path", "Ctrl+Alt+C")
        add(ctx, "Rename…", "edit-rename", "F2")
        chk = add(ctx, "Show Hidden", None, "Ctrl+H")
        chk.setCheckable(True)
        chk.setChecked(True)
        add(ctx, "Paste", "edit-paste", "Ctrl+V").setEnabled(False)
        ctx.addSeparator()
        add(ctx, "Move to Trash", "user-trash", "Del")
        add(ctx, "Properties", "document-properties", "Alt+Return")
        QTimer.singleShot(800, lambda: ctx.popup(win.mapToGlobal(win.rect().center())))
        QTimer.singleShot(1200, lambda: ctx.setActiveAction(sub.menuAction()))
        QTimer.singleShot(1500, lambda: sub.popup(ctx.mapToGlobal(ctx.actionGeometry(sub.menuAction()).topRight())))

    if "--quit-after" in sys.argv:
        QTimer.singleShot(int(float(sys.argv[sys.argv.index("--quit-after") + 1]) * 1000), app.quit)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
