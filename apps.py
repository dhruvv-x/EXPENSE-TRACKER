import sys, os, csv, random, math
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QListWidget, QListWidgetItem, QFrame,
    QComboBox, QMenu, QSizePolicy, QGraphicsOpacityEffect,
    QDialog, QDialogButtonBox, QFileDialog
)
from PyQt6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, QTimer, QSize, pyqtSignal
)
from PyQt6.QtGui import (
    QFont, QColor, QPainter, QPen, QBrush, QLinearGradient, QPalette
)

# ═══════════════════════════════════════════════════════════
#  2 THEMES  — Dark (Ocean) + Light (Pro Slate)
# ═══════════════════════════════════════════════════════════
THEMES = {
    "🌊 Dark": {
        "bg":             "#06101e",
        "surface":        "#0c1e35",
        "surface2":       "#102844",
        "accent":         "#38bdf8",
        "accent2":        "#818cf8",
        "success":        "#34d399",
        "danger":         "#f87171",
        "warn":           "#fbbf24",
        "text":           "#e0f2fe",
        "muted":          "#4a7a9b",
        "border":         "#1a3a55",
        "donut_bg":       "#06101e",
        "text_on_accent": "#06101e",
    },
    "☁️ Light": {
        "bg":             "#f5f0f8",
        "surface":        "#ffffff",
        "surface2":       "#ede4f5",
        "accent":         "#b04fc0",
        "accent2":        "#5ba3d4",
        "success":        "#2e9e72",
        "danger":         "#d94466",
        "warn":           "#c97d1a",
        "text":           "#2a1a35",
        "muted":          "#8a6fa0",
        "border":         "#d9c4e8",
        "donut_bg":       "#f5f0f8",
        "text_on_accent": "#ffffff",
    },
}

CATEGORIES = [
    ("🍕", "Food"), ("🚗", "Travel"), ("🛍️", "Shopping"),
    ("💊", "Health"), ("📚", "Education"), ("🎮", "Gaming"),
    ("☕", "Coffee"), ("🏠", "Rent"), ("📦", "Other"),
]
CAT_COLORS = [
    "#38bdf8","#f472b6","#4ade80","#fbbf24",
    "#a78bfa","#fb923c","#f87171","#34d399","#60a5fa",
]


# ═══════════════════════════════════════════════════════════
#  STYLESHEET
# ═══════════════════════════════════════════════════════════
def make_ss(t):
    return f"""
QWidget {{
    background: {t['bg']};
    color: {t['text']};
    font-family: 'Segoe UI', sans-serif;
}}
QLineEdit {{
    background: {t['surface']};
    color: {t['text']};
    border: 1.5px solid {t['border']};
    border-radius: 12px;
    padding: 10px 14px;
    font-size: 14px;
    selection-background-color: {t['accent']};
}}
QLineEdit:focus {{
    border: 1.5px solid {t['accent']};
    background: {t['surface2']};
}}
QComboBox {{
    background: {t['surface']};
    color: {t['text']};
    border: 1.5px solid {t['border']};
    border-radius: 12px;
    padding: 10px 14px;
    font-size: 13px;
}}
QComboBox:focus {{ border: 1.5px solid {t['accent']}; }}
QComboBox::drop-down {{ border: none; width: 20px; }}
QComboBox::down-arrow {{ width: 0; height: 0; }}
QComboBox QAbstractItemView {{
    background: {t['surface2']};
    color: {t['text']};
    border: 1px solid {t['border']};
    border-radius: 8px;
    selection-background-color: {t['accent']};
    selection-color: {t['text_on_accent']};
    padding: 4px;
    outline: 0;
}}
QListWidget {{
    background: transparent;
    border: none;
    outline: 0;
    padding: 2px;
}}
QListWidget::item {{
    background: transparent;
    border: none;
    padding: 0px;
    margin: 3px 0px;
}}
QListWidget::item:selected {{ background: transparent; }}
QScrollBar:vertical {{
    background: transparent;
    width: 4px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {t['border']};
    border-radius: 2px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QMenu {{
    background: {t['surface2']};
    color: {t['text']};
    border: 1px solid {t['border']};
    border-radius: 10px;
    padding: 6px;
    font-size: 13px;
}}
QMenu::item {{ padding: 8px 18px; border-radius: 7px; }}
QMenu::item:selected {{ background: {t['accent']}; color: {t['text_on_accent']}; }}
QDialog {{ background: {t['bg']}; color: {t['text']}; }}
QDialogButtonBox QPushButton {{
    background: {t['surface2']};
    color: {t['text']};
    border: 1.5px solid {t['border']};
    border-radius: 9px;
    padding: 8px 20px;
    font-size: 13px;
    min-width: 80px;
}}
QDialogButtonBox QPushButton:hover {{
    background: {t['accent']};
    color: {t['text_on_accent']};
    border-color: {t['accent']};
}}
"""


# ═══════════════════════════════════════════════════════════
#  PARTICLE CANVAS
# ═══════════════════════════════════════════════════════════
class ParticleCanvas(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self._accent = QColor("#38bdf8")
        self._pts = [
            {
                "x": random.uniform(0, 540),
                "y": random.uniform(0, 760),
                "dx": random.uniform(-0.22, 0.22),
                "dy": random.uniform(-0.32, -0.05),
                "r":  random.uniform(1.2, 3.0),
                "a":  random.randint(18, 75),
            }
            for _ in range(48)
        ]
        t = QTimer(self)
        t.timeout.connect(self._step)
        t.start(33)

    def set_accent(self, color):
        self._accent = QColor(color)

    def _step(self):
        W = self.width() or 540
        H = self.height() or 760
        for p in self._pts:
            p["x"] += p["dx"]
            p["y"] += p["dy"]
            if p["y"] < -4:    p["y"] = H + 4
            if p["x"] < -4:    p["x"] = W + 4
            if p["x"] > W + 4: p["x"] = -4
        self.update()

    def paintEvent(self, e):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QColor(self._accent)
        for p in self._pts:
            c.setAlpha(p["a"])
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(c)
            painter.drawEllipse(int(p["x"]), int(p["y"]),
                                int(p["r"] * 2), int(p["r"] * 2))
        painter.end()


# ═══════════════════════════════════════════════════════════
#  CONFETTI OVERLAY
# ═══════════════════════════════════════════════════════════
class ConfettiOverlay(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self._pieces = []
        self._timer  = None

    def burst(self):
        cx = self.width() // 2
        cy = self.height() // 3
        cols = ["#f472b6","#38bdf8","#fbbf24","#4ade80","#a78bfa","#fb923c","#34d399"]
        self._pieces = [
            {
                "x": float(cx), "y": float(cy),
                "dx": math.cos(i / 60 * 2 * math.pi) * random.uniform(2, 9),
                "dy": math.sin(i / 60 * 2 * math.pi) * random.uniform(2, 9) - 5,
                "rot": random.randint(0, 360),
                "drot": random.uniform(-6, 6),
                "col": random.choice(cols),
                "life": 1.0,
            }
            for i in range(60)
        ]
        if self._timer:
            self._timer.stop()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._step)
        self._timer.start(16)

    def _step(self):
        alive = False
        for p in self._pieces:
            p["x"]   += p["dx"]
            p["y"]   += p["dy"]
            p["dy"]  += 0.28
            p["rot"] += p["drot"]
            p["life"] -= 0.016
            if p["life"] > 0:
                alive = True
        if not alive:
            self._timer.stop()
            self._pieces = []
        self.update()

    def paintEvent(self, e):
        if not self._pieces:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for p in self._pieces:
            if p["life"] <= 0:
                continue
            c = QColor(p["col"])
            c.setAlpha(int(p["life"] * 255))
            painter.save()
            painter.translate(p["x"], p["y"])
            painter.rotate(p["rot"])
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(c)
            painter.drawRect(-5, -4, 10, 7)
            painter.restore()
        painter.end()


# ═══════════════════════════════════════════════════════════
#  DONUT CHART
# ═══════════════════════════════════════════════════════════
class DonutChart(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(108, 108)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self._data     = {}
        self._donut_bg = "#06101e"

    def set_data(self, expenses, donut_bg):
        self._donut_bg = donut_bg
        self._data = {}
        for name, amt, cat_icon, cat_name, cat_idx in expenses:
            self._data[cat_name] = self._data.get(cat_name, 0) + amt
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        total = sum(self._data.values()) or 1
        angle = -90 * 16
        rect_area = self.rect().adjusted(6, 6, -6, -6)
        for i, (cat, val) in enumerate(self._data.items()):
            span = int(val / total * 360 * 16)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(CAT_COLORS[i % len(CAT_COLORS)]))
            p.drawPie(rect_area, angle, span)
            angle += span
        cx, cy = self.width() // 2, self.height() // 2
        r = self.width() // 4
        p.setBrush(QColor(self._donut_bg))
        p.drawEllipse(cx - r, cy - r, r * 2, r * 2)
        p.end()


# ═══════════════════════════════════════════════════════════
#  BUDGET BAR
# ═══════════════════════════════════════════════════════════
class BudgetBar(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(10)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._fill   = 0.0
        self._target = 0.0
        self.budget  = 10000.0
        self._border = "#1a3a55"
        t = QTimer(self)
        t.timeout.connect(self._tick)
        t.start(16)

    def set_spent(self, amount, border_color):
        self._target = min(1.0, amount / self.budget) if self.budget > 0 else 0
        self._border = border_color

    def _tick(self):
        diff = self._target - self._fill
        if abs(diff) > 0.001:
            self._fill += diff * 0.07
            self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(self._border))
        p.drawRoundedRect(0, 0, w, h, h // 2, h // 2)
        if self._fill > 0:
            color = "#4ade80" if self._fill < 0.6 else ("#fbbf24" if self._fill < 0.85 else "#f87171")
            p.setBrush(QColor(color))
            p.drawRoundedRect(0, 0, max(4, int(w * self._fill)), h, h // 2, h // 2)
        p.end()


# ═══════════════════════════════════════════════════════════
#  GLOW BUTTON
# ═══════════════════════════════════════════════════════════
class GlowButton(QPushButton):
    def __init__(self, text, accent, bg, parent=None):
        super().__init__(text, parent)
        self._accent = QColor(accent)
        self._bg     = QColor(bg)
        self._glow   = 55
        self._gdir   = 1
        self._hover  = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(46)
        self.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        t = QTimer(self)
        t.timeout.connect(self._pulse)
        t.start(30)

    def update_colors(self, accent, bg):
        self._accent = QColor(accent)
        self._bg     = QColor(bg)
        self.update()

    def _pulse(self):
        self._glow += self._gdir * 3
        if self._glow >= 130: self._gdir = -1
        elif self._glow <= 35: self._gdir = 1
        self.update()

    def enterEvent(self, e): self._hover = True;  self.update()
    def leaveEvent(self, e): self._hover = False; self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        r    = h // 2

        gc = QColor(self._accent)
        gc.setAlpha(self._glow + (45 if self._hover else 0))
        for i in range(3, 0, -1):
            g2 = QColor(gc)
            g2.setAlpha(gc.alpha() // (i + 1))
            p.setPen(QPen(g2, i * 2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(i, i, w - i*2, h - i*2, r - i, r - i)

        grad = QLinearGradient(0, 0, w, 0)
        c1 = QColor(self._accent).lighter(108 if not self._hover else 122)
        c2 = QColor(self._accent).lighter(118 if not self._hover else 132)
        grad.setColorAt(0, c1)
        grad.setColorAt(1, c2)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(grad))
        p.drawRoundedRect(2, 2, w - 4, h - 4, r - 2, r - 2)

        shine = QLinearGradient(0, 0, 0, h // 2)
        shine.setColorAt(0, QColor(255, 255, 255, 50))
        shine.setColorAt(1, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(shine))
        p.drawRoundedRect(2, 2, w - 4, (h - 4) // 2, r - 2, r - 2)

        p.setPen(QColor(self._bg))
        p.setFont(self.font())
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.text())
        p.end()


# ═══════════════════════════════════════════════════════════
#  GHOST BUTTON
# ═══════════════════════════════════════════════════════════
class GhostButton(QPushButton):
    def __init__(self, text, accent, parent=None):
        super().__init__(text, parent)
        self._accent = QColor(accent)
        self._hover  = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(46)
        self.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def update_colors(self, accent, bg=None):
        self._accent = QColor(accent)
        self.update()

    def enterEvent(self, e): self._hover = True;  self.update()
    def leaveEvent(self, e): self._hover = False; self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        r    = h // 2
        if self._hover:
            f = QColor(self._accent); f.setAlpha(28)
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(f)
            p.drawRoundedRect(1, 1, w - 2, h - 2, r - 1, r - 1)
        bc = QColor(self._accent)
        bc.setAlpha(210 if self._hover else 145)
        p.setPen(QPen(bc, 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(1, 1, w - 2, h - 2, r - 1, r - 1)
        p.setPen(QColor(self._accent) if self._hover else bc)
        p.setFont(self.font())
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.text())
        p.end()


# ═══════════════════════════════════════════════════════════
#  STAT CARD
# ═══════════════════════════════════════════════════════════
class StatCard(QFrame):
    def __init__(self, icon, title, value, accent, bg, surface):
        super().__init__()
        self._accent  = QColor(accent)
        self._bg      = QColor(bg)
        self._surface = QColor(surface)
        self._flash   = False
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedHeight(88)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(3)

        top = QHBoxLayout()
        self.icon_l  = QLabel(icon)
        self.icon_l.setFont(QFont("Segoe UI", 15))
        self.title_l = QLabel(title)
        self.title_l.setFont(QFont("Segoe UI", 9))
        top.addWidget(self.icon_l)
        top.addWidget(self.title_l)
        top.addStretch()

        self.val_l = QLabel(value)
        self.val_l.setFont(QFont("Consolas", 21, QFont.Weight.Bold))

        lay.addLayout(top)
        lay.addWidget(self.val_l)
        self._refresh()

    def _refresh(self):
        m = QColor(self._accent); m.setAlpha(155)
        self.title_l.setStyleSheet(
            f"color: rgba({m.red()},{m.green()},{m.blue()},155); background: transparent;"
        )
        self.val_l.setStyleSheet(f"color: {self._accent.name()}; background: transparent;")
        self.icon_l.setStyleSheet("background: transparent;")

    def set_value(self, v):
        self.val_l.setText(v)

    def update_colors(self, accent, bg, surface):
        self._accent  = QColor(accent)
        self._bg      = QColor(bg)
        self._surface = QColor(surface)
        self._refresh()
        self.update()

    def flash(self):
        self._flash = True
        self.update()
        QTimer.singleShot(340, lambda: (setattr(self, "_flash", False), self.update()))

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(self._surface))
        p.drawRoundedRect(0, 0, w, h, 14, 14)

        if self._flash:
            f = QColor(self._accent); f.setAlpha(30)
            p.setBrush(f)
            p.drawRoundedRect(0, 0, w, h, 14, 14)

        grad = QLinearGradient(0, 0, w, h)
        c1 = QColor(self._accent); c1.setAlpha(175)
        c2 = QColor(self._accent); c2.setAlpha(38)
        grad.setColorAt(0, c1); grad.setColorAt(1, c2)
        p.setPen(QPen(QBrush(grad), 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(1, 1, w - 2, h - 2, 13, 13)

        dot = QColor(self._accent); dot.setAlpha(60)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(dot)
        p.drawEllipse(w - 26, 8, 11, 11)
        p.end()


# ═══════════════════════════════════════════════════════════
#  EXPENSE ROW
# ═══════════════════════════════════════════════════════════
class ExpenseRow(QWidget):
    sig_edit   = pyqtSignal(int)
    sig_delete = pyqtSignal(int)

    def __init__(self, idx, name, amount, cat_icon, cat_name, accent, surface, text_c):
        super().__init__()
        self.idx    = idx
        self._ac    = QColor(accent)
        self._sur   = QColor(surface)
        self._tc    = QColor(text_c)
        self._hover = False
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedHeight(64)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 0, 12, 0)
        lay.setSpacing(11)

        self.icon_l = QLabel(cat_icon)
        self.icon_l.setFont(QFont("Segoe UI", 17))
        self.icon_l.setFixedSize(36, 36)
        self.icon_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_l.setStyleSheet("background: transparent;")

        info = QVBoxLayout(); info.setSpacing(2)
        self.name_l = QLabel(name)
        self.name_l.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self.cat_l  = QLabel(cat_name)
        self.cat_l.setFont(QFont("Segoe UI", 10))
        info.addWidget(self.name_l); info.addWidget(self.cat_l)

        self.amt_l = QLabel(f"\u20b9{amount:,.2f}")
        self.amt_l.setFont(QFont("Consolas", 13, QFont.Weight.Bold))
        self.amt_l.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        lay.addWidget(self.icon_l)
        lay.addLayout(info, 1)
        lay.addWidget(self.amt_l)
        self._refresh()

    def _refresh(self):
        m = QColor(self._tc); m.setAlpha(135)
        self.name_l.setStyleSheet(f"color: {self._tc.name()}; background: transparent;")
        self.cat_l.setStyleSheet(
            f"color: rgba({m.red()},{m.green()},{m.blue()},135); background: transparent;"
        )
        self.amt_l.setStyleSheet(f"color: {self._ac.name()}; background: transparent;")

    def update_colors(self, accent, surface, text_c):
        self._ac  = QColor(accent)
        self._sur = QColor(surface)
        self._tc  = QColor(text_c)
        self._refresh(); self.update()

    def update_data(self, name, amount, cat_icon, cat_name):
        self.name_l.setText(name)
        self.cat_l.setText(cat_name)
        self.icon_l.setText(cat_icon)
        self.amt_l.setText(f"\u20b9{amount:,.2f}")

    def enterEvent(self, e): self._hover = True;  self.update()
    def leaveEvent(self, e): self._hover = False; self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        bg = QColor(self._sur)
        if self._hover: bg = bg.lighter(112)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(bg)
        p.drawRoundedRect(0, 0, w, h, 12, 12)
        bar = QColor(self._ac); bar.setAlpha(200)
        p.setBrush(bar)
        p.drawRoundedRect(0, 12, 3, h - 24, 2, 2)
        p.end()

    def contextMenuEvent(self, e):
        menu = QMenu(self)
        ea = menu.addAction("✏️  Edit expense")
        da = menu.addAction("🗑️  Delete expense")
        action = menu.exec(e.globalPos())
        if action == ea: self.sig_edit.emit(self.idx)
        if action == da: self.sig_delete.emit(self.idx)


# ═══════════════════════════════════════════════════════════
#  EDIT DIALOG
# ═══════════════════════════════════════════════════════════
class EditDialog(QDialog):
    def __init__(self, name, amount, cat_idx, theme, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Expense")
        self.setFixedSize(390, 268)
        self.setStyleSheet(make_ss(theme))
        t = theme

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)

        lbl = QLabel("EDIT EXPENSE")
        lbl.setFont(QFont("Segoe UI", 9))
        lbl.setStyleSheet(f"color: {t['muted']}; letter-spacing: 1.5px;")
        lay.addWidget(lbl)

        self.name_e = QLineEdit(name)
        self.name_e.setPlaceholderText("Expense name")
        self.name_e.setFixedHeight(44)
        lay.addWidget(self.name_e)

        self.amt_e = QLineEdit(f"{amount:.2f}")
        self.amt_e.setPlaceholderText("Amount")
        self.amt_e.setFont(QFont("Consolas", 14))
        self.amt_e.setFixedHeight(44)
        lay.addWidget(self.amt_e)

        self.cat_cb = QComboBox()
        self.cat_cb.setFixedHeight(44)
        for icon, name_ in CATEGORIES:
            self.cat_cb.addItem(f"{icon} {name_}")
        self.cat_cb.setCurrentIndex(cat_idx)
        lay.addWidget(self.cat_cb)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

    def get_values(self):
        return (
            self.name_e.text().strip(),
            self.amt_e.text().strip(),
            self.cat_cb.currentIndex(),
        )


# ═══════════════════════════════════════════════════════════
#  BUDGET DIALOG  ← NEW
# ═══════════════════════════════════════════════════════════
class BudgetDialog(QDialog):
    def __init__(self, current_budget, theme, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Set Budget")
        self.setFixedSize(360, 210)
        self.setStyleSheet(make_ss(theme))
        t = theme

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(14)

        header = QHBoxLayout()
        icon_l = QLabel("🎯")
        icon_l.setFont(QFont("Segoe UI", 20))
        icon_l.setStyleSheet("background: transparent;")
        title_l = QLabel("Set Monthly Budget")
        title_l.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title_l.setStyleSheet(f"color: {t['text']}; background: transparent;")
        header.addWidget(icon_l)
        header.addWidget(title_l)
        header.addStretch()
        lay.addLayout(header)

        hint = QLabel("Enter your total spending limit for the month.")
        hint.setFont(QFont("Segoe UI", 10))
        hint.setStyleSheet(f"color: {t['muted']}; background: transparent;")
        hint.setWordWrap(True)
        lay.addWidget(hint)

        self.amt_e = QLineEdit(f"{current_budget:.0f}")
        self.amt_e.setPlaceholderText("e.g. 15000")
        self.amt_e.setFont(QFont("Consolas", 16))
        self.amt_e.setFixedHeight(50)
        self.amt_e.selectAll()
        lay.addWidget(self.amt_e)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

        self.amt_e.returnPressed.connect(self.accept)

    def get_budget(self):
        try:
            v = float(self.amt_e.text().strip().replace(",", ""))
            return v if v > 0 else None
        except ValueError:
            return None


# ═══════════════════════════════════════════════════════════
#  THEME PILL
# ═══════════════════════════════════════════════════════════
class ThemePill(QPushButton):
    def __init__(self, label, accent, active=False, parent=None):
        super().__init__(label, parent)
        self._ac     = QColor(accent)
        self._active = active
        self._hover  = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(30)
        self.setFont(QFont("Segoe UI", 10))
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def set_active(self, v): self._active = v; self.update()
    def set_accent(self, a): self._ac = QColor(a); self.update()
    def enterEvent(self, e): self._hover = True;  self.update()
    def leaveEvent(self, e): self._hover = False; self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height(); r = h // 2
        if self._active:
            grad = QLinearGradient(0, 0, w, 0)
            grad.setColorAt(0, self._ac)
            grad.setColorAt(1, self._ac.lighter(125))
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QBrush(grad))
            p.drawRoundedRect(0, 0, w, h, r, r)
            p.setPen(Qt.GlobalColor.white)
        else:
            if self._hover:
                f = QColor(self._ac); f.setAlpha(30)
                p.setPen(Qt.PenStyle.NoPen); p.setBrush(f)
                p.drawRoundedRect(0, 0, w, h, r, r)
            bc = QColor(self._ac); bc.setAlpha(120 if self._hover else 68)
            p.setPen(QPen(bc, 1.3)); p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(1, 1, w - 2, h - 2, r - 1, r - 1)
            p.setPen(QColor(self._ac) if self._hover else bc)
        p.setFont(self.font())
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.text())
        p.end()


# ═══════════════════════════════════════════════════════════
#  MAIN APP
# ═══════════════════════════════════════════════════════════
class ExpenseApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("💸 Expense Tracker")
        self.resize(550, 800)
        self.setMinimumSize(490, 660)

        self.expenses     = []
        self._anims       = []
        self._row_widgets = []
        self._milestones  = set()
        self.cur_theme    = "🌊 Dark"

        self._build_ui()
        self._apply_theme(self.cur_theme, startup=True)

    # ──────────────────────────────────────────────────────
    #  BUILD UI
    # ──────────────────────────────────────────────────────
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(11)

        self._particles = ParticleCanvas(self)
        self._particles.setGeometry(0, 0, 550, 800)
        self._particles.lower()

        self._confetti = ConfettiOverlay(self)
        self._confetti.setGeometry(0, 0, 550, 800)
        self._confetti.raise_()

        t = THEMES[self.cur_theme]

        # ── Header ──────────────────────────────────────────
        hdr = QHBoxLayout()
        self.title_lbl = QLabel("💸 Expenses")
        self.title_lbl.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        self.sub_lbl   = QLabel("track every rupee")
        self.sub_lbl.setFont(QFont("Segoe UI", 11))
        hdr.addWidget(self.title_lbl)
        hdr.addStretch()
        hdr.addWidget(self.sub_lbl)
        root.addLayout(hdr)

        # ── Theme pills + export ─────────────────────────────
        pill_row = QHBoxLayout(); pill_row.setSpacing(8)
        self._pills = {}
        for name, td in THEMES.items():
            pill = ThemePill(name, td["accent"], active=(name == self.cur_theme))
            pill.clicked.connect(lambda _, n=name: self._apply_theme(n))
            pill_row.addWidget(pill)
            self._pills[name] = pill
        pill_row.addStretch()
        self.btn_export = GhostButton("💾 Export CSV", t["accent2"])
        self.btn_export.setFixedHeight(30)
        self.btn_export.setFont(QFont("Segoe UI", 10))
        self.btn_export.clicked.connect(self._export_csv)
        pill_row.addWidget(self.btn_export)
        root.addLayout(pill_row)

        # ── Stat cards ──────────────────────────────────────
        stats_row = QHBoxLayout(); stats_row.setSpacing(10)
        self.card_total = StatCard("💰", "TOTAL",   "₹0", t["accent"],  t["bg"], t["surface"])
        self.card_count = StatCard("📊", "ITEMS",   "0",  t["accent2"], t["bg"], t["surface"])
        self.card_avg   = StatCard("📈", "AVERAGE", "₹0", t["accent"],  t["bg"], t["surface"])
        for c in [self.card_total, self.card_count, self.card_avg]:
            stats_row.addWidget(c)
        root.addLayout(stats_row)

        # ── Budget bar (with edit button) ────────────────────
        bud_row = QHBoxLayout(); bud_row.setSpacing(8)

        self.bud_lbl = QLabel("Budget  ₹10,000")
        self.bud_lbl.setFont(QFont("Segoe UI", 9))

        # Small inline edit-budget button
        self.btn_budget_edit = QPushButton("✏️")
        self.btn_budget_edit.setFixedSize(22, 22)
        self.btn_budget_edit.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_budget_edit.setFont(QFont("Segoe UI", 9))
        self.btn_budget_edit.setToolTip("Change budget")
        self.btn_budget_edit.clicked.connect(self._edit_budget)

        self.budget_bar = BudgetBar()
        self.bud_pct = QLabel("0%")
        self.bud_pct.setFont(QFont("Consolas", 9))

        bud_row.addWidget(self.bud_lbl)
        bud_row.addWidget(self.btn_budget_edit)
        bud_row.addWidget(self.budget_bar, 1)
        bud_row.addWidget(self.bud_pct)
        root.addLayout(bud_row)

        # ── Donut + input ───────────────────────────────────
        mid = QHBoxLayout(); mid.setSpacing(14)
        self.donut = DonutChart()
        mid.addWidget(self.donut, 0, Qt.AlignmentFlag.AlignTop)

        in_lay = QVBoxLayout(); in_lay.setSpacing(9)
        self.entry_name = QLineEdit()
        self.entry_name.setPlaceholderText("What did you spend on?")
        self.entry_name.setFixedHeight(44)

        row2 = QHBoxLayout(); row2.setSpacing(9)
        self.entry_amount = QLineEdit()
        self.entry_amount.setPlaceholderText("₹ Amount")
        self.entry_amount.setFont(QFont("Consolas", 14))
        self.entry_amount.setFixedHeight(44)
        self.cat_combo = QComboBox()
        self.cat_combo.setFixedHeight(44)
        self.cat_combo.setFixedWidth(150)
        for icon, name in CATEGORIES:
            self.cat_combo.addItem(f"{icon} {name}")
        row2.addWidget(self.entry_amount)
        row2.addWidget(self.cat_combo)

        btn_row = QHBoxLayout(); btn_row.setSpacing(9)
        self.btn_add = GlowButton("➕  Add", t["accent"], t["bg"])
        self.btn_del = GhostButton("🗑  Delete", t["danger"])
        btn_row.addWidget(self.btn_add, 2)
        btn_row.addWidget(self.btn_del, 1)

        in_lay.addWidget(self.entry_name)
        in_lay.addLayout(row2)
        in_lay.addLayout(btn_row)
        mid.addLayout(in_lay, 1)
        root.addLayout(mid)

        # ── Search ──────────────────────────────────────────
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("🔍  Search by name or category…")
        self.search_bar.setFixedHeight(38)
        self.search_bar.textChanged.connect(self._filter_list)
        root.addWidget(self.search_bar)

        # ── List header ─────────────────────────────────────
        lh = QHBoxLayout()
        self.list_title = QLabel("RECENT EXPENSES")
        self.list_title.setFont(QFont("Segoe UI", 9))
        self.count_lbl  = QLabel("0 items")
        self.count_lbl.setFont(QFont("Segoe UI", 9))
        lh.addWidget(self.list_title); lh.addStretch(); lh.addWidget(self.count_lbl)
        root.addLayout(lh)

        self.empty_lbl = QLabel("No expenses yet — add one above ✨")
        self.empty_lbl.setFont(QFont("Segoe UI", 12))
        self.empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.empty_lbl)

        self.list_widget = QListWidget()
        self.list_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self._list_ctx)
        root.addWidget(self.list_widget)

        # ── Tip + status ─────────────────────────────────────
        self.tip_lbl = QLabel("")
        self.tip_lbl.setFont(QFont("Segoe UI", 10))
        self.tip_lbl.setWordWrap(True)
        root.addWidget(self.tip_lbl)

        self.status_lbl = QLabel("Ready — let's track those expenses 👋")
        self.status_lbl.setFont(QFont("Segoe UI", 10))
        root.addWidget(self.status_lbl)

        # ── Connections ─────────────────────────────────────
        self.btn_add.clicked.connect(self.handle_add)
        self.btn_del.clicked.connect(self.handle_delete)
        self.entry_name.returnPressed.connect(lambda: self.entry_amount.setFocus())
        self.entry_amount.returnPressed.connect(self.handle_add)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._particles.setGeometry(0, 0, self.width(), self.height())
        self._confetti.setGeometry(0, 0, self.width(), self.height())

    # ──────────────────────────────────────────────────────
    #  THEME
    # ──────────────────────────────────────────────────────
    def _apply_theme(self, name, startup=False):
        self.cur_theme = name
        t = THEMES[name]
        self.setStyleSheet(make_ss(t))

        for n, pill in self._pills.items():
            pill.set_active(n == name)
            pill.set_accent(t["accent"])

        self.title_lbl.setStyleSheet(f"color: {t['text']};")
        self.sub_lbl.setStyleSheet(f"color: {t['muted']};")
        self.list_title.setStyleSheet(f"color: {t['muted']}; letter-spacing: 1.4px;")
        self.count_lbl.setStyleSheet(f"color: {t['muted']};")
        self.status_lbl.setStyleSheet(f"color: {t['muted']};")
        self.tip_lbl.setStyleSheet(f"color: {t['accent2']};")
        self.empty_lbl.setStyleSheet(f"color: {t['muted']}; background: transparent;")
        self.bud_lbl.setStyleSheet(f"color: {t['muted']};")
        self.bud_pct.setStyleSheet(f"color: {t['muted']};")

        # Style the budget edit button to blend in
        self.btn_budget_edit.setStyleSheet(
            f"QPushButton {{ background: transparent; border: none; color: {t['muted']}; }}"
            f"QPushButton:hover {{ color: {t['accent']}; background: transparent; }}"
        )

        self.card_total.update_colors(t["accent"],  t["bg"], t["surface"])
        self.card_count.update_colors(t["accent2"], t["bg"], t["surface"])
        self.card_avg.update_colors(  t["accent"],  t["bg"], t["surface"])

        self.btn_add.update_colors(t["accent"], t["bg"])
        self.btn_del.update_colors(t["danger"])
        self.btn_export.update_colors(t["accent2"])
        self._particles.set_accent(t["accent"])

        total = sum(a for _, a, _, _, _ in self.expenses)
        self.budget_bar.set_spent(total, t["border"])
        self.donut.set_data(self.expenses, t["donut_bg"])

        for rw in self._row_widgets:
            if rw:
                rw.update_colors(t["accent"], t["surface"], t["text"])

        if not startup:
            for c in [self.card_total, self.card_count, self.card_avg]:
                c.flash()

    # ──────────────────────────────────────────────────────
    #  EDIT BUDGET  ← NEW
    # ──────────────────────────────────────────────────────
    def _edit_budget(self):
        t   = THEMES[self.cur_theme]
        dlg = BudgetDialog(self.budget_bar.budget, t, self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        new_budget = dlg.get_budget()
        if new_budget is None:
            self._status("❌  Enter a valid positive amount", err=True)
            return
        self.budget_bar.budget = new_budget
        self._milestones.discard(new_budget)      # allow milestone re-trigger at new level
        self.bud_lbl.setText(f"Budget  ₹{new_budget:,.0f}")
        self._update_stats()
        self._status(f"✅  Budget updated to ₹{new_budget:,.0f}")

    # ──────────────────────────────────────────────────────
    #  ADD EXPENSE
    # ──────────────────────────────────────────────────────
    def handle_add(self):
        name    = self.entry_name.text().strip()
        raw_amt = self.entry_amount.text().strip()
        ci      = self.cat_combo.currentIndex()
        c_icon, c_name = CATEGORIES[ci]

        if not name:
            self._shake(self.entry_name)
            self._status("❌  Enter expense name", err=True)
            return
        if not raw_amt:
            self._shake(self.entry_amount)
            self._status("❌  Enter amount", err=True)
            return
        try:
            amount = float(raw_amt)
            if amount <= 0:
                raise ValueError
        except ValueError:
            self._shake(self.entry_amount)
            self._status("❌  Enter a valid positive amount", err=True)
            return

        self.expenses.append((name, amount, c_icon, c_name, ci))
        self._add_row(len(self.expenses) - 1, name, amount, c_icon, c_name, animate=True)

        self._press_anim(self.btn_add)
        self.entry_name.clear()
        self.entry_amount.clear()
        self.entry_name.setFocus()
        self._update_stats()
        self._update_empty()
        self._check_milestone()
        self._status(f"✅  Added {name}  ₹{amount:,.2f}")
        self.tip_lbl.setText(self._smart_tip())

    def _add_row(self, idx, name, amount, c_icon, c_name, animate=False):
        t  = THEMES[self.cur_theme]
        rw = ExpenseRow(idx, name, amount, c_icon, c_name,
                        t["accent"], t["surface"], t["text"])
        rw.sig_edit.connect(self._edit_expense)
        rw.sig_delete.connect(self._delete_by_idx)

        item = QListWidgetItem()
        item.setSizeHint(QSize(self.list_widget.width(), 70))
        self.list_widget.addItem(item)
        self.list_widget.setItemWidget(item, rw)
        self._row_widgets.append(rw)

        if animate:
            eff  = QGraphicsOpacityEffect(rw)
            rw.setGraphicsEffect(eff)
            anim = QPropertyAnimation(eff, b"opacity")
            anim.setDuration(380)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start()
            self._anims.append(anim)
            self.list_widget.scrollToBottom()

    # ──────────────────────────────────────────────────────
    #  DELETE
    # ──────────────────────────────────────────────────────
    def handle_delete(self):
        row = self.list_widget.currentRow()
        if row < 0:
            self._status("⚠️  Select an expense first", err=True)
            return
        self._delete_row(row)

    def _list_ctx(self, pos):
        row = self.list_widget.currentRow()
        if row < 0:
            return
        menu = QMenu(self)
        ea = menu.addAction("✏️  Edit expense")
        da = menu.addAction("🗑️  Delete expense")
        action = menu.exec(self.list_widget.mapToGlobal(pos))
        if action == ea: self._edit_expense(row)
        if action == da: self._delete_row(row)

    def _delete_by_idx(self, idx):
        for r in range(self.list_widget.count()):
            item = self.list_widget.item(r)
            w    = self.list_widget.itemWidget(item)
            if w and w.idx == idx:
                self._delete_row(r)
                return

    def _delete_row(self, row):
        if row >= len(self.expenses):
            return
        name = self.expenses[row][0]
        self.list_widget.takeItem(row)
        self.expenses.pop(row)
        self._row_widgets.pop(row)
        for i, rw in enumerate(self._row_widgets):
            if rw:
                rw.idx = i
        self._press_anim(self.btn_del)
        self._update_stats()
        self._update_empty()
        self._status(f"🗑️  Deleted: {name}")
        self.tip_lbl.setText(self._smart_tip())

    # ──────────────────────────────────────────────────────
    #  EDIT
    # ──────────────────────────────────────────────────────
    def _edit_expense(self, idx):
        if idx >= len(self.expenses):
            return
        name, amount, c_icon, c_name, ci = self.expenses[idx]
        t   = THEMES[self.cur_theme]
        dlg = EditDialog(name, amount, ci, t, self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        new_name, new_amt_str, new_ci = dlg.get_values()
        if not new_name:
            self._status("❌  Name cannot be empty", err=True)
            return
        try:
            new_amt = float(new_amt_str)
            if new_amt <= 0:
                raise ValueError
        except ValueError:
            self._status("❌  Invalid amount", err=True)
            return

        new_icon, new_cat = CATEGORIES[new_ci]
        self.expenses[idx] = (new_name, new_amt, new_icon, new_cat, new_ci)

        rw = self._row_widgets[idx] if idx < len(self._row_widgets) else None
        if rw:
            rw.update_data(new_name, new_amt, new_icon, new_cat)

        self._update_stats()
        self._status(f"✏️  Updated: {new_name}  ₹{new_amt:,.2f}")
        self.tip_lbl.setText(self._smart_tip())

    # ──────────────────────────────────────────────────────
    #  STATS
    # ──────────────────────────────────────────────────────
    def _update_stats(self):
        total = sum(a for _, a, _, _, _ in self.expenses)
        count = len(self.expenses)
        avg   = total / count if count else 0

        self.card_total.set_value(f"₹{total:,.0f}")
        self.card_count.set_value(str(count))
        self.card_avg.set_value(f"₹{avg:,.0f}")
        self.count_lbl.setText(f"{count} item{'s' if count != 1 else ''}")

        t = THEMES[self.cur_theme]
        self.budget_bar.set_spent(total, t["border"])
        pct = int(min(1.0, total / self.budget_bar.budget) * 100) if self.budget_bar.budget > 0 else 0
        self.bud_pct.setText(f"{pct}%")

        self.donut.set_data(self.expenses, t["donut_bg"])

        for c in [self.card_total, self.card_count, self.card_avg]:
            c.flash()

    def _update_empty(self):
        has = len(self.expenses) > 0
        self.list_widget.setVisible(has)
        self.empty_lbl.setVisible(not has)

    def _check_milestone(self):
        total = sum(a for _, a, _, _, _ in self.expenses)
        # Dynamic milestones based on current budget
        budget = self.budget_bar.budget
        milestones = [
            round(budget * 0.25),
            round(budget * 0.5),
            round(budget * 0.75),
            round(budget),
            round(budget * 1.5),
        ]
        # Also keep fixed absolute milestones
        for m in sorted(set(milestones + [1000, 5000, 10000, 25000, 50000])):
            if total >= m and m not in self._milestones:
                self._milestones.add(m)
                self._confetti.burst()
                self._status(f"🎊  Milestone! ₹{m:,} spent!")
                break

    # ──────────────────────────────────────────────────────
    #  SEARCH
    # ──────────────────────────────────────────────────────
    def _filter_list(self, query):
        q = query.lower()
        for i in range(self.list_widget.count()):
            if i >= len(self.expenses):
                continue
            name = self.expenses[i][0].lower()
            cat  = self.expenses[i][3].lower()
            self.list_widget.item(i).setHidden(
                bool(q) and q not in name and q not in cat
            )

    # ──────────────────────────────────────────────────────
    #  EXPORT
    # ──────────────────────────────────────────────────────
    def _export_csv(self):
        if not self.expenses:
            self._status("⚠️  Nothing to export yet", err=True)
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save CSV", "expenses.csv", "CSV Files (*.csv)"
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Name", "Amount (₹)", "Category"])
                for name, amt, _, cat, _ in self.expenses:
                    w.writerow([name, f"{amt:.2f}", cat])
            self._status(f"✅  Exported → {os.path.basename(path)}")
        except Exception as ex:
            self._status(f"❌  Export failed: {ex}", err=True)

    # ──────────────────────────────────────────────────────
    #  SMART TIP
    # ──────────────────────────────────────────────────────
    def _smart_tip(self):
        if not self.expenses:
            return ""
        cats  = {}
        total = 0.0
        for _, amt, _, cat, _ in self.expenses:
            cats[cat] = cats.get(cat, 0) + amt
            total += amt
        top   = max(cats, key=cats.get)
        pct   = int(cats[top] / total * 100) if total else 0
        count = len(self.expenses)
        budget = self.budget_bar.budget
        warn_threshold = budget * 0.8
        if count == 1:              return "💡 Great start! Keep adding to see insights."
        if pct >= 50:               return f"💡 {pct}% of spending goes to {top}."
        if total > warn_threshold:  return f"💡 ₹{total:,.0f} spent — nearing your ₹{budget:,.0f} budget!"
        return f"💡 {count} expenses across {len(cats)} categories."

    # ──────────────────────────────────────────────────────
    #  ANIMATIONS
    # ──────────────────────────────────────────────────────
    def _press_anim(self, btn):
        anim = QPropertyAnimation(btn, b"geometry")
        anim.setDuration(190)
        r = btn.geometry()
        anim.setKeyValueAt(0.0, r)
        anim.setKeyValueAt(0.5, r.adjusted(3, 3, -3, -3))
        anim.setKeyValueAt(1.0, r)
        anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        anim.start()
        self._anims.append(anim)

    def _shake(self, widget):
        anim = QPropertyAnimation(widget, b"geometry")
        anim.setDuration(300)
        r = widget.geometry()
        d = 7
        anim.setKeyValueAt(0.00, r)
        anim.setKeyValueAt(0.15, r.adjusted(-d, 0, -d, 0))
        anim.setKeyValueAt(0.30, r.adjusted( d, 0,  d, 0))
        anim.setKeyValueAt(0.45, r.adjusted(-d, 0, -d, 0))
        anim.setKeyValueAt(0.60, r.adjusted( d, 0,  d, 0))
        anim.setKeyValueAt(0.80, r.adjusted(-d//2, 0, -d//2, 0))
        anim.setKeyValueAt(1.00, r)
        anim.setEasingCurve(QEasingCurve.Type.Linear)
        anim.start()
        self._anims.append(anim)

    # ──────────────────────────────────────────────────────
    #  STATUS
    # ──────────────────────────────────────────────────────
    def _status(self, msg, err=False):
        t   = THEMES[self.cur_theme]
        col = t["danger"] if err else t["success"]
        self.status_lbl.setStyleSheet(f"color: {col};")
        self.status_lbl.setText(msg)
        QTimer.singleShot(3200, lambda: (
            self.status_lbl.setStyleSheet(
                f"color: {THEMES[self.cur_theme]['muted']};"
            ),
            self.status_lbl.setText("Ready"),
        ))


# ═══════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window, QColor("#06101e"))
    app.setPalette(pal)
    win = ExpenseApp()
    win.show()
    sys.exit(app.exec())