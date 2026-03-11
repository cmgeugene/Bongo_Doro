import os
import random
import time
import math
from PySide6.QtWidgets import QWidget, QApplication
from PySide6.QtGui import QPixmap, QTransform, QPainter, QColor, QPen, QCursor
from PySide6.QtCore import Qt, QPoint, QPropertyAnimation, QEasingCurve, QTimer, Property, QRect

class BongoWidget(QWidget):
    def __init__(self):
        super().__init__()
        
        self.is_move_mode = False
        self.listen_keyboard = True
        self.listen_audio = True
        self.last_random_key = None
        self.pressed_keys = set()
        self.ghosts = []
        
        self.drag_pos = None
        self.resize_edge = None
        self.resize_margin = 10
        self.initial_geometry = None

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(150, 150)
        self.resize(300, 300)
        self.setup_window_flags()

        self.char_pixmap = None
        self.char_pos = QPoint(0, 0)
        self.char_size = 130
        
        self._blur_radius = 0.0
        self.blur_anim = QPropertyAnimation(self, b"current_blur")
        self.blur_anim.setDuration(100)
        self.blur_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.assets_dir = os.path.join(self.base_dir, 'assets')
        self.pixmaps = {}
        self.load_assets()
        
        if 'base' in self.pixmaps:
            self.char_pixmap = self.pixmaps['base']
        
        self.idle_timer = QTimer(self)
        self.idle_timer.setInterval(2000)
        self.idle_timer.setSingleShot(True)
        self.idle_timer.timeout.connect(self.return_to_base)
        
        self.cleanup_timer = QTimer(self)
        self.cleanup_timer.setInterval(300)
        self.cleanup_timer.setSingleShot(True)
        self.cleanup_timer.timeout.connect(self.force_release_all)

        self.refresh_timer = QTimer(self)
        self.refresh_timer.setInterval(33)
        self.refresh_timer.timeout.connect(self.update_ghosts)
        self.refresh_timer.start()

        self.init_position()
        self.return_to_base()
        self.setMouseTracking(True)

    @Property(float)
    def current_blur(self):
        return self._blur_radius

    @current_blur.setter
    def current_blur(self, value):
        self._blur_radius = value
        self.update()

    def setup_window_flags(self):
        flags = Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
        if not self.is_move_mode:
            flags |= Qt.WindowType.WindowTransparentForInput
        curr_pos = self.pos()
        self.setWindowFlags(flags)
        self.show()
        self.move(curr_pos)

    def set_move_mode(self, enabled: bool):
        self.is_move_mode = enabled
        self.setup_window_flags()
        if not enabled: self.return_to_base()
        self.update()

    def init_position(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.width() - self.width() - 50, screen.height() - self.height() - 50)

    def load_assets(self):
        if not os.path.exists(self.assets_dir): os.makedirs(self.assets_dir)
        for file in os.listdir(self.assets_dir):
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                name = os.path.splitext(file)[0]
                pix = QPixmap(os.path.join(self.assets_dir, file))
                self.pixmaps[name] = pix.scaled(self.char_size, self.char_size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        if self.is_move_mode:
            painter.setBrush(QColor(0, 120, 215, 40))
            pen = QPen(QColor(255, 255, 255, 150))
            pen.setStyle(Qt.PenStyle.DashLine)
            pen.setWidth(2)
            painter.setPen(pen)
            painter.drawRect(self.rect().adjusted(1, 1, -1, -1))
            painter.setPen(Qt.GlobalColor.white)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, f"Size: {self.width()}x{self.height()}\nDrag edges to resize")

        current_time = time.time()
        for pix, pos, start_t, duration, start_opacity in self.ghosts:
            elapsed = (current_time - start_t) * 1000
            opacity = start_opacity * (1.0 - (elapsed / duration))
            if opacity > 0:
                painter.setOpacity(opacity)
                painter.drawPixmap(pos, pix)

        if self.char_pixmap:
            painter.setOpacity(1.0)
            if self._blur_radius > 0:
                painter.setOpacity(max(0.7, 1.0 - (self._blur_radius / 40)))
            painter.drawPixmap(self.char_pos, self.char_pixmap)

    def update_ghosts(self):
        current_time = time.time()
        self.ghosts = [g for g in self.ghosts if (current_time - g[2]) * 1000 < g[3]]
        self.update()

    def add_ghost(self, pixmap, pos, duration=200, opacity=0.5):
        if pixmap: self.ghosts.append((pixmap, pos, time.time(), duration, opacity))

    def blur_pixmap(self, pixmap, factor=1.3):
        if pixmap.isNull(): return pixmap
        size = pixmap.size()
        w, h = max(1, int(size.width() // factor)), max(1, int(size.height() // factor))
        small = pixmap.scaled(w, h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        return small.scaled(size, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)

    def add_speed_lines(self, pixmap, angle):
        canvas = pixmap.copy()
        painter = QPainter(canvas)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setOpacity(0.6)
        center = self.char_size / 2
        painter.translate(center, center)
        painter.rotate(angle)
        painter.translate(-center, -center)
        num_lines = random.randint(8, 12)
        for _ in range(num_lines):
            y = random.randint(0, self.char_size)
            x_start = random.randint(-self.char_size // 2, self.char_size // 2)
            length = random.randint(self.char_size // 2, int(self.char_size * 1.5))
            thickness = random.randint(1, 3)
            painter.setPen(QPen(Qt.GlobalColor.white, thickness))
            painter.drawLine(x_start, y, x_start + length, y)
        painter.end()
        return canvas

    def handle_sound(self):
        if self.is_move_mode or not self.listen_audio: return
        self.idle_timer.stop()
        self.teleport_and_change()
        if not self.pressed_keys: self.idle_timer.start()

    def handle_key_press(self, key):
        if self.is_move_mode or not self.listen_keyboard: return
        self.idle_timer.stop()
        self.cleanup_timer.start()
        key_id = str(key)
        if key_id not in self.pressed_keys:
            self.pressed_keys.add(key_id)
            self.teleport_and_change()

    def handle_key_release(self, key):
        key_id = str(key)
        if key_id in self.pressed_keys: self.pressed_keys.remove(key_id)
        if not self.pressed_keys: self.idle_timer.start()
        else: self.cleanup_timer.start()

    def force_release_all(self):
        if self.pressed_keys:
            self.pressed_keys.clear()
            self.idle_timer.start()

    def teleport_and_change(self):
        if not self.pixmaps or self.is_move_mode: return
        old_pos, old_pixmap = self.char_pos, self.char_pixmap
        chaos_keys = [k for k in self.pixmaps.keys() if k != 'base']
        available_keys = [k for k in chaos_keys if k != self.last_random_key]
        random_key = random.choice(available_keys) if available_keys else (random.choice(chaos_keys) if chaos_keys else 'base')
        self.last_random_key = random_key 
        pixmap = self.pixmaps[random_key]
        if random.choice([True, False]): pixmap = pixmap.transformed(QTransform().scale(-1, 1))
        
        max_x, max_y = self.width() - self.char_size, self.height() - self.char_size
        diagonal = (self.width()**2 + self.height()**2)**0.5
        min_dist, max_dist = diagonal * 0.25, diagonal * 0.75

        new_x, new_y = old_pos.x(), old_pos.y()
        for _ in range(50):
            tx, ty = random.randint(0, max_x), random.randint(0, max_y)
            dist = ((tx - old_pos.x())**2 + (ty - old_pos.y())**2)**0.5
            if min_dist <= dist <= max_dist:
                new_x, new_y = tx, ty
                break
        else:
            tx, ty = random.randint(0, max_x), random.randint(0, max_y)
            new_x, new_y = tx, ty

        new_pos = QPoint(new_x, new_y)
        dx, dy = new_pos.x() - old_pos.x(), new_pos.y() - old_pos.y()
        angle = math.degrees(math.atan2(dy, dx))
        mid_pos = QPoint(int((old_pos.x() + new_pos.x()) / 2), int((old_pos.y() + new_pos.y()) / 2))
        
        lined_ghost = self.add_speed_lines(old_pixmap, angle)
        blurred_ghost = self.blur_pixmap(lined_ghost, factor=1.3)
        self.add_ghost(blurred_ghost, mid_pos, duration=80, opacity=0.35)

        self.char_pixmap, self.char_pos = pixmap, new_pos
        self.blur_anim.stop()
        self.current_blur = 8.0
        self.blur_anim.setStartValue(8.0)
        self.blur_anim.setEndValue(0.0)
        self.blur_anim.start()

    def return_to_base(self):
        if not self.pressed_keys and not self.is_move_mode:
            old_pos, old_pixmap = self.char_pos, self.char_pixmap
            target_pos = QPoint((self.width() - self.char_size) // 2, self.height() - self.char_size)
            if old_pixmap:
                dx, dy = target_pos.x() - old_pos.x(), target_pos.y() - old_pos.y()
                angle = math.degrees(math.atan2(dy, dx))
                mid_pos = QPoint(int((old_pos.x() + target_pos.x()) / 2), int((old_pos.y() + target_pos.y()) / 2))
                lined_ghost = self.add_speed_lines(old_pixmap, angle)
                self.add_ghost(self.blur_pixmap(lined_ghost, factor=1.2), mid_pos, duration=300, opacity=0.5)
            
            if 'base' in self.pixmaps: self.char_pixmap = self.pixmaps['base']
            self.char_pos = target_pos
            self.blur_anim.stop()
            self.current_blur = 4.0
            self.blur_anim.setStartValue(4.0)
            self.blur_anim.setEndValue(0.0)
            self.blur_anim.start()

    def resizeEvent(self, event):
        if self.is_move_mode:
            self.char_pos = QPoint((self.width() - self.char_size) // 2, self.height() - self.char_size)
        super().resizeEvent(event)

    def get_resize_edge(self, pos):
        edge = 0
        if pos.x() < self.resize_margin: edge |= 1
        elif pos.x() > self.width() - self.resize_margin: edge |= 2
        if pos.y() < self.resize_margin: edge |= 4
        elif pos.y() > self.height() - self.resize_margin: edge |= 8
        return edge

    def mousePressEvent(self, event):
        if self.is_move_mode and event.button() == Qt.MouseButton.LeftButton:
            self.resize_edge = self.get_resize_edge(event.position().toPoint())
            self.drag_pos = event.globalPosition().toPoint()
            self.initial_geometry = self.geometry()
            event.accept()

    def mouseMoveEvent(self, event):
        if not self.is_move_mode: return
        pos = event.position().toPoint()
        edge = self.get_resize_edge(pos)
        if not event.buttons() & Qt.MouseButton.LeftButton:
            if edge in (1, 2): self.setCursor(Qt.CursorShape.SizeHorCursor)
            elif edge in (4, 8): self.setCursor(Qt.CursorShape.SizeVerCursor)
            elif edge in (5, 10): self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif edge in (6, 9): self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            else: self.setCursor(Qt.CursorShape.SizeAllCursor)
            return
        if self.drag_pos:
            delta = event.globalPosition().toPoint() - self.drag_pos
            new_geo = QRect(self.initial_geometry)
            if self.resize_edge == 0:
                self.move(self.initial_geometry.topLeft() + delta)
                return
            if self.resize_edge & 1: new_geo.setLeft(self.initial_geometry.left() + delta.x())
            elif self.resize_edge & 2: new_geo.setRight(self.initial_geometry.right() + delta.x())
            if self.resize_edge & 4: new_geo.setTop(self.initial_geometry.top() + delta.y())
            elif self.resize_edge & 8: new_geo.setBottom(self.initial_geometry.bottom() + delta.y())
            if new_geo.width() >= self.minimumWidth() and new_geo.height() >= self.minimumHeight():
                self.setGeometry(new_geo)

    def mouseReleaseEvent(self, event):
        self.drag_pos = None
        self.resize_edge = None
        self.setCursor(Qt.CursorShape.ArrowCursor)
