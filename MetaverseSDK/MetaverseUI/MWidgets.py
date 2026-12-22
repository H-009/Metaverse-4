from typing import Optional, Dict

from PyQt5.QtCore import QPropertyAnimation, QEasingCurve, pyqtProperty, Qt, QParallelAnimationGroup, QPoint, \
    pyqtSignal, QTimer, QRectF, QSize
from PyQt5.QtGui import QColor, QFont, QMouseEvent, QPainter, QIcon, QCursor, QImage, QPixmap
from PyQt5.QtMultimediaWidgets import QVideoWidget
from PyQt5.QtWidgets import QPushButton, QSizePolicy, QStackedWidget, QGraphicsOpacityEffect, QScrollArea, QWidget, \
    QFrame, QHBoxLayout, QVBoxLayout, QApplication


# 元境水平布局
class MHLayout(QHBoxLayout):
    def __init__(self, parent=None):
        super().__init__(parent)
        # 设置上下左右空间
        self.setContentsMargins(0, 0, 0, 0)
        # 设置间隔
        self.setSpacing(0)

# 元境垂直布局
class MVLayout(QVBoxLayout):
    def __init__(self, parent=None):
        super().__init__(parent)
        # 设置上下左右空间
        self.setContentsMargins(0, 0, 0, 0)
        # 设置间隔
        self.setSpacing(0)

# 元境界面
class MWidget(QWidget):
    """自定义的MWidget，支持样式表继承"""

    def __init__(self, parent=None):
        super().__init__(parent)
        # 确保背景可绘制
        self.setAttribute(Qt.WA_StyledBackground, True)

    def setTheme(self,model):
        if model:
            self.setStyleSheet("background-color: #fdfcff") # 明
        else:
            self.setStyleSheet("background-color: #1a1c1e") # 暗

# 导航栏按钮
class MNavigationBarButton(QFrame):
    """带下边框动画的按钮"""
    clicked = pyqtSignal()  # 点击事件信号

    def __init__(self, text="按钮", parent=None):
        super().__init__(parent)        # 设置固定最大最小策略
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        # 设置最小/最大尺寸
        self.setMinimumSize(QSize(90, 50))  # 最小尺寸
        self.setMaximumSize(QSize(90, 50))  # 最大尺寸

        self.text = str(text) if text is not None else "按钮"

        # 基本属性
        self._border_width = 0
        self._border_x = 0
        self._is_pressed = False
        self._hovered = False
        self._enabled = True
        self._is_locked = False

        # 动画参数
        self._hover_max_width = 120
        self._default_width = 30
        self._exit_duration = 300
        self._interrupt_duration = 150
        self._press_duration = 100
        self._lock_duration = 200

        # 动画状态
        self._pending_animations = []
        self._is_unlocking = False
        self._is_lock_animating = False
        self._is_in_press_sequence = False
        self._press_sequence_step = 0
        self._border_width_before_disable = 0
        self._was_hovered_before_disable = False
        self._unlock_complete = False
        self._unlock_complete_time = 0

        # 动画对象
        self.width_anim = QPropertyAnimation(self, b"borderWidth")
        self.pos_anim = QPropertyAnimation(self, b"borderX")
        self.setupAnimations()

        # 鼠标设置
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)

        # 定时器
        self._mouse_leave_timer = QTimer()
        self._mouse_leave_timer.setSingleShot(True)
        self._mouse_leave_timer.timeout.connect(self.check_mouse_really_left)

        # 启用状态恢复定时器
        self._enable_restore_timer = QTimer()
        self._enable_restore_timer.setSingleShot(True)
        self._enable_restore_timer.timeout.connect(self.perform_enable_animation)

        # 解锁完成后禁用悬停的定时器
        self._unlock_grace_timer = QTimer()
        self._unlock_grace_timer.setSingleShot(True)
        self._unlock_grace_timer.timeout.connect(self.clear_unlock_grace)

        # 动画完成回调
        self.width_anim.finished.connect(self.on_width_animation_finished)
        self.pos_anim.finished.connect(self.on_position_animation_finished)

    def setupAnimations(self):
        """设置动画参数"""
        self.width_anim.setDuration(250)
        self.width_anim.setEasingCurve(QEasingCurve.OutCubic)
        self.pos_anim.setDuration(300)
        self.pos_anim.setEasingCurve(QEasingCurve.InOutQuad)

    def interrupt_animations(self):
        """中断所有动画"""
        if self.width_anim.state() == QPropertyAnimation.Running:
            self.width_anim.stop()
        if self.pos_anim.state() == QPropertyAnimation.Running:
            self.pos_anim.stop()

    def clear_pending_animations(self):
        """清空待处理动画队列"""
        self._pending_animations.clear()

    def add_pending_animation(self, anim_type, start_value, end_value, duration):
        """添加待处理动画"""
        self._pending_animations.append({
            'type': anim_type,
            'start_value': start_value,
            'end_value': end_value,
            'duration': duration
        })

    def process_pending_animations(self):
        """处理待处理动画"""
        if not self._pending_animations or not self._enabled:
            return

        if self._pending_animations:
            anim_data = self._pending_animations.pop(0)
            if anim_data['type'] == 'width':
                self.animate_width_change(anim_data['start_value'], anim_data['end_value'], anim_data['duration'])

    def animate_position_change(self, start_value, end_value, duration=None):
        """位置动画"""
        self.interrupt_animations()
        actual_duration = duration or 300
        self.pos_anim.setDuration(actual_duration)
        self.pos_anim.setStartValue(max(-(self.width() // 2), min(start_value, self.width() // 2)))
        self.pos_anim.setEndValue(max(-(self.width() // 2), min(end_value, self.width() // 2)))
        self.pos_anim.start()

    def animate_border_to_center_fast(self):
        """快速居中边框"""
        target_x = 0
        if abs(self._border_x - target_x) > 1:
            self.animate_position_change(self._border_x, target_x, 80)
        else:
            self._border_x = target_x
            self.update()

    def on_width_animation_finished(self):
        """宽度动画完成处理"""
        if self._pending_animations and self._enabled and not self._is_unlocking:
            QTimer.singleShot(10, self.process_pending_animations)

        # 处理按下序列完成
        if self._is_in_press_sequence and not self._is_unlocking:
            self.handle_press_sequence_completion()
        elif self._is_in_press_sequence and self._is_unlocking:
            # 解锁过程中重置按下序列
            self._is_in_press_sequence = False
            self._press_sequence_step = 0

        # 锁定动画结束后清空动画队列
        if self._is_lock_animating and not self._is_unlocking:
            self.clear_pending_animations()

        self._is_lock_animating = False

    def on_position_animation_finished(self):
        """位置动画完成处理"""
        pass

    def handle_press_sequence_completion(self):
        """处理按下序列完成"""
        if not self._is_in_press_sequence:
            return

        # 如果在解锁过程中，不处理按下序列
        if self._is_unlocking:
            return

        self._press_sequence_step += 1

        if self._press_sequence_step == 1:
            # 按下动画完成
            pass
        elif self._press_sequence_step == 2:
            # 释放动画完成
            self._is_in_press_sequence = False
            self._press_sequence_step = 0

            # 只有在锁定状态下才调整到默认宽度
            if self._is_locked and self._border_width != self._default_width:
                self.animate_width_change(self._border_width, self._default_width, 150)

    def unlock_with_animation(self):
        """解锁动画"""
        if not self._is_locked or not self._enabled:
            return

        self._is_unlocking = True
        self._unlock_complete = False
        # 解锁过程中重置按下序列
        self._is_in_press_sequence = False
        self._press_sequence_step = 0

        cursor_pos = self.mapFromGlobal(self.cursor().pos())
        mouse_inside = self.rect().contains(cursor_pos)

        # 解锁前清空动画队列
        self.clear_pending_animations()
        self._pending_animations.clear()

        # 窄边框淡出到0
        self.animate_width_change(self._border_width, 0, 500)

        # 延迟后执行解锁完成逻辑
        QTimer.singleShot(600, lambda: self.execute_after_unlock(mouse_inside))

    def execute_after_unlock(self, mouse_inside):
        """解锁后动画"""
        if not self._is_unlocking:
            return

        self._is_locked = False
        self._is_unlocking = False
        self._unlock_complete = True
        self._hovered = False
        self._is_pressed = False
        self._unlock_complete_time = 0

        # 确保边框为0
        if self._border_width > 0:
            self._border_width = 0

        # 立即更新显示
        self.update()

        # 设置解锁完成后的宽容期（300ms内不响应悬停）
        self._unlock_grace_timer.start(300)

    def clear_unlock_grace(self):
        """清除解锁宽容期"""
        self._unlock_complete = False

    def perform_lock_transition(self, start_width, target_width):
        """执行锁定过渡"""
        self._is_lock_animating = True

        # 锁定前清空动画队列
        self.clear_pending_animations()

        if self._is_in_press_sequence:
            self._is_in_press_sequence = False

        self.animate_width_change(start_width, target_width, self._lock_duration)

    def perform_enable_animation(self):
        """执行启用动画"""
        if not self._enabled:
            return

        if self._border_width_before_disable > 0:
            # 从0淡入到禁用前的宽度
            self.animate_border_to_center_fast()
            self.animate_width_change(0, self._border_width_before_disable, 400)
            # 重置禁用前的宽度记录
            self._border_width_before_disable = 0

    # ==================== 公共方法 ====================
    def setLocked(self, locked):
        """设置锁定状态"""
        if locked == self._is_locked:
            return

        if locked and (self.width_anim.state() == QPropertyAnimation.Running or
                       self.pos_anim.state() == QPropertyAnimation.Running):
            # 动画完成后锁定
            self._is_locked = True
        else:
            if locked:
                self._is_locked = True
                self._is_pressed = False
                self._hovered = False
                self._unlock_complete = False

                # 锁定状态下清空动画队列
                self.clear_pending_animations()

                if self._border_width != self._default_width:
                    self.perform_lock_transition(self._border_width, self._default_width)
            else:
                self.unlock_with_animation()

        self.update()

    def is_locked(self):
        """获取锁定状态"""
        return self._is_locked

    def is_enabled(self):
        """获取启用状态"""
        return self._enabled

    def setEnabled(self, enabled):
        """设置启用状态"""
        if enabled is None:
            enabled = True

        old_enabled = self._enabled
        self._enabled = bool(enabled)
        super().setEnabled(self._enabled)

        if old_enabled and not self._enabled:
            # 启用变禁用：记录当前状态
            self._was_hovered_before_disable = self._hovered
            self._border_width_before_disable = self._border_width

            # 如果有边框，执行禁用动画
            if self._border_width > 0:
                self.animate_width_change(self._border_width, 0, 300)

            # 禁用时清空动画队列
            self.clear_pending_animations()

        elif not old_enabled and self._enabled:
            # 禁用变启用：延迟启动恢复动画
            self.interrupt_animations()
            self._hovered = False
            self._is_pressed = False
            self._unlock_complete = False

            # 启用时清空动画队列
            self.clear_pending_animations()

            # 延迟执行启用动画
            self._enable_restore_timer.start(100)

        self.update()

    # ==================== 属性定义 ====================
    @pyqtProperty(int)
    def borderWidth(self):
        return self._border_width

    @borderWidth.setter
    def borderWidth(self, value):
        if value is None:
            return
        width_val = self.width() or 1
        self._border_width = max(0, min(int(value), width_val))
        self.update()

    @pyqtProperty(int)
    def borderX(self):
        return self._border_x

    @borderX.setter
    def borderX(self, value):
        if value is None:
            return
        width_val = self.width() or 1
        max_offset = max(1, width_val // 2)
        self._border_x = max(-max_offset, min(int(value), max_offset))
        self.update()

    def get_border_rect(self):
        """获取边框矩形"""
        total_width = max(1, self.width() or 1)
        if total_width <= 0:
            return QRectF(0, 0, 0, 0)

        button_center = total_width // 2
        border_center = button_center + self._border_x
        half_border = max(1, self._border_width // 2)
        left_pos = max(0, min(int(border_center - half_border), int(total_width - self._border_width)))
        height_val = max(1, self.height() or 1)

        return QRectF(
            left_pos,
            max(0, height_val - 8),
            0 if self._border_width <= 0 else self._border_width,
            max(1, 4)
        )

    # ==================== 鼠标事件 ====================
    def enterEvent(self, event):
        if event:
            self._mouse_leave_timer.stop()

        # 解锁过程中或解锁完成后的宽容期内，不处理悬停事件
        if self._is_unlocking or self._unlock_complete or self._is_lock_animating:
            if event:
                super().enterEvent(event)
            return

        if self._enabled and not self._is_pressed and not self._is_locked:
            self._hovered = True
            if self._pending_animations:
                self.process_pending_animations()
            else:
                # 只在非锁定状态下显示宽边框
                target_width = self._hover_max_width
                self.animate_width_change(self._border_width, target_width, 200)

        if event:
            super().enterEvent(event)

    def leaveEvent(self, event):
        if event:
            self._mouse_leave_timer.stop()

        if self._is_unlocking or self._is_lock_animating:
            if event:
                super().leaveEvent(event)
            return

        if self._enabled and (self._hovered or self._border_width > 0):
            if self._is_locked:
                self._hovered = False
                self._is_pressed = False
            else:
                self.interrupt_and_exit_animation()

        self._mouse_leave_timer.start(30)
        if event:
            super().leaveEvent(event)

    def check_mouse_really_left(self):
        """检查鼠标是否真的离开"""
        if not self._enabled or self._is_unlocking or self._is_lock_animating:
            return

        cursor_pos = self.mapFromGlobal(self.cursor().pos())
        if not self.rect().contains(cursor_pos):
            self._hovered = False
            self._is_pressed = False

            if not self._is_locked and self._border_width > 0:
                self.animate_border_to_center()
                self.animate_width_change(self._border_width, 0, self._exit_duration)

    def mouseMoveEvent(self, event: QMouseEvent):
        # 解锁过程中或解锁完成后的宽容期内，不处理鼠标移动事件
        if self._is_unlocking or self._unlock_complete or self._is_lock_animating:
            super().mouseMoveEvent(event)
            return

        if self.rect().contains(event.pos()) and not self._hovered and self._enabled and not self._is_locked:
            self._hovered = True
            self._is_pressed = False
            if self._pending_animations:
                self.process_pending_animations()
            else:
                # 只在非锁定状态下显示宽边框
                target_width = self._hover_max_width
                self.animate_width_change(self._border_width, target_width, 200)
        elif not self.rect().contains(event.pos()) and self._hovered:
            self.leaveEvent(None)

        super().mouseMoveEvent(event)

    def mousePressEvent(self, event: QMouseEvent):
        if self._is_unlocking or self._unlock_complete or self._is_lock_animating:
            super().mousePressEvent(event)
            return

        if event and event.button() == Qt.LeftButton and self._enabled:
            self._is_pressed = True
            self._hovered = True
            self._is_in_press_sequence = True
            self._press_sequence_step = 0

            # 计算目标宽度
            if self._is_locked:
                target_width = max(10, self._default_width - 5)
            else:
                target_width = self._default_width

            if self._pending_animations:
                self.add_pending_animation('width', self._border_width, target_width, self._press_duration)
            else:
                self.animate_width_change(self._border_width, target_width, self._press_duration)

        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if self._is_unlocking or self._unlock_complete or self._is_lock_animating:
            super().mouseReleaseEvent(event)
            return

        if event and event.button() == Qt.LeftButton and self._is_pressed and self._enabled:
            self._is_pressed = False
            if self.rect().contains(event.pos()):
                if not self._is_locked:
                    self.clicked.emit()

                if self._hovered and self._is_in_press_sequence:
                    if self._pending_animations:
                        self._pending_animations.clear()

                    if self._is_locked:
                        target_width = self._default_width
                    else:
                        target_width = self._hover_max_width

                    self.animate_border_to_center()
                    self.animate_width_change(self._border_width, target_width, 250)
                else:
                    self._is_in_press_sequence = False

        super().mouseReleaseEvent(event)

    # ==================== 动画方法 ====================
    def animate_width_change(self, start_value, end_value, duration=None):
        """宽度动画"""
        if start_value is None or end_value is None:
            return

        if not self._enabled:
            self.add_pending_animation('width', start_value, end_value, duration or 250)
            return

        self.interrupt_animations()

        actual_duration = duration or 250
        self.width_anim.setDuration(actual_duration)
        self.width_anim.setStartValue(max(0, int(start_value)))
        self.width_anim.setEndValue(max(0, int(end_value)))

        if end_value > start_value:
            self.width_anim.setEasingCurve(QEasingCurve.OutBack)
        else:
            self.width_anim.setEasingCurve(QEasingCurve.OutCubic)

        self.width_anim.start()

    def animate_border_to_center(self):
        """边框居中"""
        target_x = 0
        if abs(self._border_x - target_x) > 1:
            if not self._enabled:
                self.add_pending_animation('position', self._border_x, target_x, 150)
                return
            self.animate_position_change(self._border_x, target_x, 150)
        else:
            self._border_x = target_x
            self.update()

    def interrupt_and_exit_animation(self):
        """中断并退出动画"""
        self.interrupt_animations()

        if self._border_width > 0:
            if not self._enabled:
                self.add_pending_animation('position', self._border_x, 0, 80)
                self.add_pending_animation('width', self._border_width, 0, self._interrupt_duration)
                return

            self.animate_border_to_center_fast()
            self.animate_width_change(self._border_width, 0, self._interrupt_duration)

    # ==================== 绘制方法 ====================
    def paintEvent(self, event):
        """绘制按钮"""
        if self.width() <= 0 or self.height() <= 0:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # 绘制背景
        if self._enabled:
            if self._is_pressed or self._is_in_press_sequence:
                bg_color = QColor(34, 34, 34)
            elif self._hovered:
                bg_color = QColor(54, 54, 54)
            elif self._is_locked and not self._is_unlocking and not self._is_in_press_sequence:
                bg_color = QColor(40, 40, 40)
            else:
                bg_color = QColor(44, 44, 44)
            painter.fillRect(self.rect(), bg_color)

        # 绘制文字
        if not self._enabled:
            text_color = QColor(150, 150, 150)
        else:
            if self._is_unlocking or self._is_in_press_sequence:
                text_color = QColor(255, 255, 255)
            else:
                text_color = QColor(255, 255, 255) if not self._is_locked else QColor(200, 200, 200)
        painter.setPen(text_color)
        painter.drawText(self.rect(), Qt.AlignCenter, self.text)

        # 绘制边框
        if self._enabled:
            if self._is_locked and not self._is_unlocking and not self._is_in_press_sequence:
                self.draw_locked_border(painter)
            elif self._hovered or self._is_pressed or self._border_width > 0 or self._is_unlocking or self._is_in_press_sequence:
                self.draw_border(painter)

    def draw_border(self, painter):
        """绘制正常边框"""
        border_rect = self.get_border_rect()

        if self._is_pressed or self._is_in_press_sequence:
            border_color = QColor(0, 150, 210)
        elif self._hovered or self._border_width > 0 or self._is_unlocking:
            if self._is_unlocking:
                border_color = QColor(0, 200, 255)
            else:
                border_color = QColor(0, 190, 240)
        else:
            return

        painter.setPen(Qt.NoPen)
        painter.setBrush(border_color)
        corner_radius = max(2, border_rect.height() // 2)
        painter.drawRoundedRect(border_rect, corner_radius, corner_radius)

    def draw_locked_border(self, painter):
        """绘制锁定边框"""
        border_width = self._default_width
        total_width = max(1, self.width() or 1)
        left_pos = (total_width - border_width) // 2
        height_val = max(1, self.height() or 1)

        border_rect = QRectF(
            left_pos,
            max(0, height_val - 8),
            border_width,
            max(1, 4)
        )

        border_color = QColor(0, 150, 210)
        painter.setPen(Qt.NoPen)
        painter.setBrush(border_color)
        corner_radius = max(2, border_rect.height() // 2)
        painter.drawRoundedRect(border_rect, corner_radius, corner_radius)

    # ==================== 公共方法 ====================
    def reset_to_default(self):
        """重置到默认状态"""
        if not self._enabled:
            return
        self.interrupt_animations()
        self._hovered = False
        self._is_pressed = False
        self._is_unlocking = False
        self._is_in_press_sequence = False
        self._unlock_complete = False
        self._border_width_before_disable = 0
        self._was_hovered_before_disable = False
        self._pending_animations.clear()
        self.animate_width_change(self._border_width, 0, 250)

# 图标按钮
class AnimatedIconButton(QPushButton):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 初始化状态变量
        self._state = "normal"
        self._mouse_pressed_on_button = False
        self._current_opacity = 1.0
        self._current_darken_factor = 0.0

        # 动画状态跟踪
        self._pending_animation = None
        self._animation_in_progress = False
        self._last_mouse_position = None

        # 创建延迟状态检查定时器
        self._state_check_timer = QTimer()
        self._state_check_timer.setSingleShot(True)
        self._state_check_timer.timeout.connect(self._check_final_state)

        # 保存原始图标
        self._original_icon = self.icon()

        # 创建动画对象
        self._create_animations()

        # 初始化设置
        self.update_button_appearance()

    def _create_animations(self):
        """创建动画对象"""
        # 创建透明度动画
        self.opacity_animation = QPropertyAnimation(self, b"currentOpacity")
        self.opacity_animation.setDuration(200)
        self.opacity_animation.setEasingCurve(QEasingCurve.OutCubic)

        # 创建变暗因子动画
        self.darken_animation = QPropertyAnimation(self, b"currentDarkenFactor")
        self.darken_animation.setDuration(150)
        self.darken_animation.setEasingCurve(QEasingCurve.OutCubic)

        # 连接动画完成信号
        self.darken_animation.finished.connect(self._on_darken_animation_finished)
        self.opacity_animation.finished.connect(self._on_opacity_animation_finished)

    def _on_darken_animation_finished(self):
        """变暗动画完成后的处理"""
        self._animation_in_progress = False

        # 动画完成后检查最终状态
        self._state_check_timer.start(50)

        # 检查是否有待执行的动画
        if self._pending_animation is not None:
            target_state, target_darken = self._pending_animation
            self._pending_animation = None
            self._state = target_state
            self.start_darken_animation(target_darken)
        else:
            self.update_button_appearance()

    def _on_opacity_animation_finished(self):
        """透明度动画完成后的处理"""
        self.update_button_appearance()

    def _check_final_state(self):
        """检查并应用最终状态，确保状态同步"""
        # 如果鼠标不在按钮上且没有按下，应该是normal状态
        if (not self._mouse_pressed_on_button and
                not self._is_mouse_over_button() and
                self._state != "normal"):
            self._state = "normal"
            target_darken = self.get_target_darken_factor()
            if abs(self._current_darken_factor - target_darken) > 0.01:
                self.start_darken_animation(target_darken)

    def _is_mouse_over_button(self):
        """更可靠的鼠标位置检测"""
        try:
            global_pos = QCursor.pos()
            local_pos = self.mapFromGlobal(global_pos)
            return self.rect().contains(local_pos)
        except:
            return self.underMouse()

    def enterEvent(self, event):
        """重写鼠标进入事件"""
        if self._state == "disabled":
            super().enterEvent(event)
            return

        # 取消状态检查定时器
        self._state_check_timer.stop()

        # 如果当前是normal状态，才切换到hover状态
        if self._state == "normal" and not self._mouse_pressed_on_button:
            self._state = "hover"
            target_darken = self.get_target_darken_factor()
            self.start_darken_animation(target_darken)
            if self._current_opacity < 1.0:
                self.start_opacity_animation(1.0)

        super().enterEvent(event)

    def leaveEvent(self, event):
        """重写鼠标离开事件"""
        if self._state == "disabled":
            super().leaveEvent(event)
            return

        # 只有在hover或pressed状态且没有按下时才计划切换到normal状态
        if (self._state in ["hover", "pressed"] and
                not self._mouse_pressed_on_button):
            self._state_check_timer.start(10)

        super().leaveEvent(event)

    def mousePressEvent(self, event):
        """重写鼠标按下事件"""
        if self._state == "disabled":
            super().mousePressEvent(event)
            return

        # 取消状态检查定时器
        self._state_check_timer.stop()

        if event.button() == Qt.LeftButton:
            self._state = "pressed"
            self._mouse_pressed_on_button = True
            target_darken = self.get_target_darken_factor()
            self.start_darken_animation(target_darken)
            if self._current_opacity < 1.0:
                self.start_opacity_animation(1.0)

        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        """重写鼠标释放事件"""
        if self._state == "disabled":
            super().mouseReleaseEvent(event)
            return

        # 取消状态检查定时器
        self._state_check_timer.stop()

        if event.button() == Qt.LeftButton:
            self._mouse_pressed_on_button = False

            # 立即检查鼠标位置来确定状态
            if self._is_mouse_over_button():
                self._state = "hover"
            else:
                self._state = "normal"

            target_darken = self.get_target_darken_factor()
            self.start_darken_animation(target_darken)

        super().mouseReleaseEvent(event)

    def setEnabled(self, enabled):
        """重写setEnabled方法"""
        super().setEnabled(enabled)
        self.set_disabled_state(not enabled)

    def setIcon(self, icon):
        """重写setIcon方法"""
        self._original_icon = icon
        super().setIcon(icon)
        # 立即更新外观
        self.update_button_appearance()

    @pyqtProperty(float)
    def currentOpacity(self):
        return self._current_opacity

    @currentOpacity.setter
    def currentOpacity(self, value):
        self._current_opacity = max(0.0, min(1.0, value))
        self.update_button_appearance()

    @pyqtProperty(float)
    def currentDarkenFactor(self):
        return self._current_darken_factor

    @currentDarkenFactor.setter
    def currentDarkenFactor(self, value):
        self._current_darken_factor = max(0.0, min(1.0, value))
        self.update_button_appearance()

    def update_button_appearance(self):
        """更新按钮的外观"""
        icon = self._original_icon
        if icon.isNull():
            super().setIcon(QIcon())
            return

        self.apply_icon_animation(icon)

    def apply_icon_animation(self, icon):
        """对图标应用动画效果"""
        icon_size = self.iconSize()
        if icon_size.isEmpty():
            icon_size = QSize(16, 16)

        try:
            pixmap = icon.pixmap(icon_size)
            if pixmap.isNull():
                pixmap = icon.pixmap(QSize(16, 16))
                if pixmap.isNull():
                    return

            # 应用变暗效果
            if self._current_darken_factor > 0:
                pixmap = self.darken_pixmap(pixmap, self._current_darken_factor)

            # 应用透明度效果
            if self._current_opacity < 1.0:
                pixmap = self.apply_opacity_to_pixmap(pixmap, self._current_opacity)

            new_icon = QIcon(pixmap)
            super().setIcon(new_icon)
            self.setIconSize(icon_size)

        except Exception as e:
            print(f"应用图标动画时出错: {e}")
            super().setIcon(icon)

    def get_target_darken_factor(self):
        """根据当前状态返回目标变暗因子"""
        if self._state == "disabled":
            return 0.6
        elif self._state == "pressed":
            return 0.3
        elif self._state == "hover":
            return 0.15
        else:
            return 0.0

    def start_darken_animation(self, target_darken_factor):
        """启动变暗因子动画"""
        if abs(self._current_darken_factor - target_darken_factor) < 0.01:
            return

        if self._animation_in_progress:
            self._pending_animation = (self._state, target_darken_factor)
            return

        self._animation_in_progress = True
        self.darken_animation.stop()
        self.darken_animation.setStartValue(self._current_darken_factor)
        self.darken_animation.setEndValue(target_darken_factor)
        self.darken_animation.start()

    def start_opacity_animation(self, target_opacity):
        """启动透明度动画"""
        if abs(self._current_opacity - target_opacity) < 0.01:
            return

        self.opacity_animation.stop()
        self.opacity_animation.setStartValue(self._current_opacity)
        self.opacity_animation.setEndValue(target_opacity)
        self.opacity_animation.start()

    def set_disabled_state(self, disabled):
        """设置按钮的禁用状态"""
        self._state_check_timer.stop()

        if disabled:
            self._state = "disabled"
            self.start_darken_animation(0.6)
            self.start_opacity_animation(0.7)
        else:
            if self._is_mouse_over_button():
                self._state = "hover"
            else:
                self._state = "normal"

            target_darken = self.get_target_darken_factor()
            self.start_darken_animation(target_darken)
            self.start_opacity_animation(1.0)

    def darken_pixmap(self, pixmap, factor):
        """对QPixmap应用变暗效果"""
        if factor <= 0:
            return pixmap
        if factor >= 1.0:
            factor = 0.9

        image = pixmap.toImage()
        result_image = QImage(image.size(), QImage.Format_ARGB32_Premultiplied)

        for x in range(image.width()):
            for y in range(image.height()):
                color = image.pixelColor(x, y)
                if color.alpha() > 0:
                    r = int(color.red() * (1 - factor))
                    g = int(color.green() * (1 - factor))
                    b = int(color.blue() * (1 - factor))
                    a = color.alpha()

                    darkened_color = QColor(r, g, b, a)
                    result_image.setPixelColor(x, y, darkened_color)
                else:
                    result_image.setPixelColor(x, y, color)

        return QPixmap.fromImage(result_image)

    def apply_opacity_to_pixmap(self, pixmap, opacity):
        """对QPixmap应用透明度效果"""
        if opacity >= 1.0:
            return pixmap

        result_pixmap = QPixmap(pixmap.size())
        result_pixmap.fill(Qt.transparent)

        painter = QPainter(result_pixmap)
        painter.setOpacity(opacity)
        painter.drawPixmap(0, 0, pixmap)
        painter.end()

        return result_pixmap

    def darken_hex_color(self, hex_color, factor):
        """对十六进制颜色应用变暗效果"""
        if factor == 0:
            return hex_color

        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join(c * 2 for c in hex_color)

        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)

        r = max(0, int(r * (1 - factor)))
        g = max(0, int(g * (1 - factor)))
        b = max(0, int(b * (1 - factor)))

        return f"#{r:02x}{g:02x}{b:02x}"

    def lighten_hex_color(self, hex_color, factor):
        """对十六进制颜色应用变亮效果"""
        if factor == 0:
            return hex_color

        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join(c * 2 for c in hex_color)

        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)

        r = min(255, int(r + (255 - r) * factor))
        g = min(255, int(g + (255 - g) * factor))
        b = min(255, int(b + (255 - b) * factor))

        return f"#{r:02x}{g:02x}{b:02x}"

# 动画按钮
class MAnimatedButton(QPushButton):
    """
    单类实现的动画按钮
    特性：
    1. 悬停/按下/禁用状态平滑颜色过渡
    2. 传入颜色参数 自定义圆角 动画时长
    """

    def __init__(self, text="",
                 normal_color=QColor(52, 152, 219),
                 hover_color=QColor(41, 128, 185),
                 pressed_color=QColor(28, 110, 164),
                 disabled_color=QColor(189, 195, 199),
                 corner_radius=4,
                 parent=None):
        super().__init__(text, parent)

        # 基础配置
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(40)

        # 颜色配置
        self._normal_color = normal_color
        self._hover_color = hover_color
        self._pressed_color = pressed_color
        self._disabled_color = disabled_color
        self._border_radius = corner_radius

        # 状态变量
        self._current_color = self._normal_color
        self._current_opacity = 1.0
        self._state = "normal"
        self._mouse_pressed_on_button = False

        # 保存原始方法
        self._original_enter = self.enterEvent
        self._original_leave = self.leaveEvent
        self._original_press = self.mousePressEvent
        self._original_release = self.mouseReleaseEvent
        self._original_set_enabled = self.setEnabled

        # 初始化
        self._init_animations()
        self._connect_events()
        self.set_button_style()

    def _init_animations(self):
        """初始化动画对象"""
        # 颜色动画
        self.color_animation = QPropertyAnimation(self, b"currentColor")
        self.color_animation.setDuration(200)
        self.color_animation.setEasingCurve(QEasingCurve.InOutQuad)

        self._hover_color_animation = QPropertyAnimation(self, b"currentColor")
        self._hover_color_animation.setDuration(25)
        self._hover_color_animation.setEasingCurve(QEasingCurve.InOutQuad)

        self._pressed_color_animation = QPropertyAnimation(self, b"currentColor")
        self._pressed_color_animation.setDuration(50)
        self._pressed_color_animation.setEasingCurve(QEasingCurve.InOutQuad)

        self._pressed_release_color_animation = QPropertyAnimation(self, b"currentColor")
        self._pressed_release_color_animation.setDuration(150)
        self._pressed_release_color_animation.setEasingCurve(QEasingCurve.InOutQuad)

        # 透明度动画
        self.opacity_animation = QPropertyAnimation(self, b"currentOpacity")
        self.opacity_animation.setDuration(100)
        self.opacity_animation.setEasingCurve(QEasingCurve.InOutQuad)

    def _connect_events(self):
        """连接事件处理"""
        # 重写事件方法
        self.enterEvent = self.handle_enter
        self.leaveEvent = self.handle_leave
        self.mousePressEvent = self.handle_press
        self.mouseReleaseEvent = self.handle_release

        # 覆盖setEnabled方法
        def wrapped_set_enabled(enabled):
            self._original_set_enabled(enabled)
            self.set_disabled_state(not enabled)

        self.setEnabled = wrapped_set_enabled

    # ========== 属性绑定 ==========
    @pyqtProperty(QColor)
    def currentColor(self):
        return self._current_color

    @currentColor.setter
    def currentColor(self, value):
        self._current_color = value
        self.set_button_style()

    @pyqtProperty(float)
    def currentOpacity(self):
        return self._current_opacity

    @currentOpacity.setter
    def currentOpacity(self, value):
        self._current_opacity = value
        self.set_button_style()

    # ========== 公开接口 ==========
    def set_animation_duration(self, normal=200, hover=25, pressed=50, release=150):
        """设置各状态动画时长"""
        self.color_animation.setDuration(normal)
        self._hover_color_animation.setDuration(hover)
        self._pressed_color_animation.setDuration(pressed)
        self._pressed_release_color_animation.setDuration(release)

    def set_corner_radius(self, radius):
        """设置圆角半径"""
        self._border_radius = radius
        self.set_button_style()

    def set_disabled_state(self, disabled):
        """设置禁用状态"""
        if disabled:
            self._state = "disabled"
            self.color_animation.stop()
            self.color_animation.setStartValue(self._current_color)
            self.color_animation.setEndValue(self._disabled_color)
            self.color_animation.start()
        else:
            # 恢复到对应状态
            if self._mouse_pressed_on_button:
                target = self._pressed_color
                self._state = "pressed"
            elif self.underMouse():
                target = self._hover_color
                self._state = "hover"
            else:
                target = self._normal_color
                self._state = "normal"

            self.color_animation.stop()
            self.color_animation.setStartValue(self._current_color)
            self.color_animation.setEndValue(target)
            self.color_animation.start()

    # ========== 样式设置 ==========
    def set_button_style(self):
        """设置按钮样式"""
        r, g, b, a = self._current_color.getRgb()
        combined_alpha = (a / 255.0) * self._current_opacity

        qss = f"""
        QPushButton {{
            background-color: rgba({r}, {g}, {b}, {combined_alpha});
            border-radius: {self._border_radius}px;
            border: none;
            color: white;
            padding: 8px 16px;
        }}
        QPushButton:disabled {{
            color: #888888;
        }}
        """
        self.setStyleSheet(qss)

    # ========== 事件处理 ==========
    def handle_enter(self, event):
        if self._state == "disabled":
            self._original_enter(event)
            return

        if not self._mouse_pressed_on_button and self._state != "hover":
            self._state = "hover"
            self._hover_color_animation.stop()
            self._hover_color_animation.setStartValue(self._current_color)
            self._hover_color_animation.setEndValue(self._hover_color)
            self._hover_color_animation.start()
        self._original_enter(event)

    def handle_leave(self, event):
        if self._state == "disabled":
            self._original_leave(event)
            return

        if not self._mouse_pressed_on_button and self._state != "normal":
            self._state = "normal"
            self.color_animation.stop()
            self.color_animation.setStartValue(self._current_color)
            self.color_animation.setEndValue(self._normal_color)
            self.color_animation.start()
        self._original_leave(event)

    def handle_press(self, event):
        if self._state == "disabled" or event.button() != Qt.LeftButton:
            self._original_press(event)
            return

        self._state = "pressed"
        self._mouse_pressed_on_button = True
        self._pressed_color_animation.stop()
        self._pressed_color_animation.setStartValue(self._current_color)
        self._pressed_color_animation.setEndValue(self._pressed_color)
        self._pressed_color_animation.start()
        self._original_press(event)

    def handle_release(self, event):
        if self._state == "disabled" or event.button() != Qt.LeftButton:
            self._original_release(event)
            return

        self._mouse_pressed_on_button = False
        if self.underMouse():
            self._state = "hover"
            self._pressed_release_color_animation.stop()
            self._pressed_release_color_animation.setStartValue(self._current_color)
            self._pressed_release_color_animation.setEndValue(self._hover_color)
            self._pressed_release_color_animation.start()
        else:
            self._state = "normal"
            self.color_animation.stop()
            self.color_animation.setStartValue(self._current_color)
            self.color_animation.setEndValue(self._normal_color)
            self.color_animation.start()
        self._original_release(event)

# 动画堆叠窗口
class MAnimatedStackedWidget(QStackedWidget):
    # 方向枚举作为类属性
    class Direction:
        HORIZONTAL = "horizontal"
        VERTICAL = "vertical"

    class AnimationDirection:
        LEFT = "left"
        RIGHT = "right"
        UP = "up"
        DOWN = "down"

    # 信号定义
    animationStarted = pyqtSignal(int, int)  # current_index, target_index
    animationFinished = pyqtSignal(int, int)  # old_index, new_index

    def __init__(self, parent=None, animation_duration: int = 300,
                 slide_direction: str = None):
        """
        :param parent: 父控件
        :param animation_duration: 动画时长（毫秒），默认 300ms
        :param slide_direction: 滑动方向，可选 'horizontal' 或 'vertical'
        """
        super().__init__(parent)

        # ---------- 基本属性 ----------
        self.slide_direction = slide_direction or self.Direction.HORIZONTAL
        self.animation_duration = animation_duration
        self.current_animation: Optional[QParallelAnimationGroup] = None
        self.pending_index: Optional[int] = None
        self.fast_response_enabled: bool = True

        # ---------- 滚动区域状态 ----------
        self._saved_hscroll = 0
        self._saved_vscroll = 0
        self._orig_hpolicy = None
        self._orig_vpolicy = None

        # ---------- 透明度效果管理 ----------
        self._active_effects: dict = {}  # widget -> QGraphicsOpacityEffect

    # ----------------------------------------------------------------------
    # 公共 API
    # ----------------------------------------------------------------------
    def setAnimationDuration(self, ms: int):
        """运行时修改动画时长"""
        self.animation_duration = ms

    def enableFastResponse(self, enabled: bool = True):
        """开启/关闭快速响应模式"""
        self.fast_response_enabled = enabled

    def setSlideDirection(self, direction: str):
        """
        设置滑动方向
        :param direction: self.Direction.HORIZONTAL 或 self.Direction.VERTICAL
        """
        if direction in [self.Direction.HORIZONTAL, self.Direction.VERTICAL]:
            self.slide_direction = direction
        else:
            raise ValueError("direction must be 'horizontal' or 'vertical'")

    def getSlideDirection(self) -> str:
        """获取当前滑动方向"""
        return self.slide_direction

    def addPage(self, widget: QWidget, title: str = ""):
        """便捷方法：添加页面"""
        self.addWidget(widget)
        return self.count() - 1

    def getCurrentPageIndex(self) -> int:
        """获取当前页面索引"""
        return self.currentIndex()

    def getPageCount(self) -> int:
        """获取页面总数"""
        return self.count()

    # ----------------------------------------------------------------------
    # 重写 QStackedWidget 的切换入口
    # ----------------------------------------------------------------------
    def setCurrentIndex(self, index: int):
        """
        重写父类方法，使所有切换都走动画路径。
        若当前已有动画且开启快速响应，则重置动画并直接切换。
        """
        if index == self.currentIndex():
            return

        # 快速响应：已有动画时直接重置
        if self.fast_response_enabled and self.current_animation is not None:
            self.current_animation.setCurrentTime(0)
            self.current_animation = None
            self._cleanup_effects()
            direction = self._calculate_direction(index)
            self._start_animation(index, direction)
            return

        # 正常情况：若已有动画则排队
        if self.current_animation is not None:
            if self.pending_index is None:
                self.pending_index = index
            return

        direction = self._calculate_direction(index)
        self._start_animation(index, direction)

    def setCurrentWidget(self, widget: QWidget):
        """通过widget设置当前页"""
        index = self.indexOf(widget)
        if index != -1:
            self.setCurrentIndex(index)

    # ----------------------------------------------------------------------
    # 动画实现
    # ----------------------------------------------------------------------
    def _calculate_direction(self, target_index: int) -> str:
        """计算滑动方向"""
        current_idx = self.currentIndex()

        if self.slide_direction == self.Direction.HORIZONTAL:
            return self.AnimationDirection.RIGHT if target_index > current_idx else self.AnimationDirection.LEFT
        else:  # VERTICAL
            return self.AnimationDirection.DOWN if target_index > current_idx else self.AnimationDirection.UP

    def _start_animation(self, target_index: int, slide_direction: str):
        """创建并启动页面切换动画"""
        if not (0 <= target_index < self.count()):
            # 越界直接切换
            super().setCurrentIndex(target_index)
            self._check_pending()
            return

        cur_widget = self.currentWidget()
        next_widget = self.widget(target_index)

        # 保存滚动区域状态（如果有的话）
        scroll_area = self._find_scroll_area()
        self._save_scroll_state(scroll_area)

        # 为动画准备环境
        self._prepare_environment(scroll_area, cur_widget, next_widget)

        # 根据方向初始化位置
        size = self.size()
        if self.slide_direction == self.Direction.HORIZONTAL:
            if slide_direction == self.AnimationDirection.RIGHT:
                next_widget.move(size.width(), 0)
            else:  # LEFT
                next_widget.move(-size.width(), 0)
        else:  # VERTICAL
            if slide_direction == self.AnimationDirection.DOWN:
                next_widget.move(0, size.height())
            else:  # UP
                next_widget.move(0, -size.height())

        # ---------- 透明度 ----------
        next_opacity = QGraphicsOpacityEffect(next_widget)
        next_widget.setGraphicsEffect(next_opacity)
        self._active_effects[next_widget] = next_opacity
        next_opacity.setOpacity(0.0)

        cur_opacity = QGraphicsOpacityEffect(cur_widget)
        cur_widget.setGraphicsEffect(cur_opacity)
        self._active_effects[cur_widget] = cur_opacity
        cur_opacity.setOpacity(1.0)

        # ---------- 位置动画 ----------
        pos_anim_next = QPropertyAnimation(next_widget, b"pos")
        pos_anim_next.setDuration(self.animation_duration)
        pos_anim_next.setEasingCurve(QEasingCurve.OutCubic)

        pos_anim_cur = QPropertyAnimation(cur_widget, b"pos")
        pos_anim_cur.setDuration(self.animation_duration)
        pos_anim_cur.setEasingCurve(QEasingCurve.OutCubic)

        # 设置起始和结束位置
        start_pos_next, end_pos_next = self._get_position_values(
            next_widget, slide_direction, "next")
        start_pos_cur, end_pos_cur = self._get_position_values(
            cur_widget, slide_direction, "current")

        pos_anim_next.setStartValue(start_pos_next)
        pos_anim_next.setEndValue(end_pos_next)
        pos_anim_cur.setStartValue(start_pos_cur)
        pos_anim_cur.setEndValue(end_pos_cur)

        # ---------- 透明度动画 ----------
        fade_out = QPropertyAnimation(cur_opacity, b"opacity")
        fade_out.setDuration(self.animation_duration)
        fade_out.setStartValue(1.0)
        fade_out.setEndValue(0.0)

        fade_in = QPropertyAnimation(next_opacity, b"opacity")
        fade_in.setDuration(self.animation_duration)
        fade_in.setStartValue(0.0)
        fade_in.setEndValue(1.0)

        # ---------- 合并 ----------
        group = QParallelAnimationGroup()
        group.addAnimation(pos_anim_next)
        group.addAnimation(pos_anim_cur)
        group.addAnimation(fade_in)
        group.addAnimation(fade_out)

        # 发射开始信号
        self.animationStarted.emit(self.currentIndex(), target_index)

        # 动画结束回调
        def on_finished():
            self._animation_finished(target_index, cur_widget, next_widget, scroll_area)

        group.finished.connect(on_finished)
        self.current_animation = group
        group.start()

    def _get_position_values(self, widget: QWidget, slide_direction: str, role: str):
        """根据方向和角色获取位置值"""
        size = self.size()
        pos = widget.pos()

        if self.slide_direction == self.Direction.HORIZONTAL:
            if role == "next":
                if slide_direction == self.AnimationDirection.RIGHT:
                    return QPoint(size.width(), 0), QPoint(0, 0)
                else:  # LEFT
                    return QPoint(-size.width(), 0), QPoint(0, 0)
            else:  # current
                if slide_direction == self.AnimationDirection.RIGHT:
                    return QPoint(0, 0), QPoint(-size.width(), 0)
                else:  # LEFT
                    return QPoint(0, 0), QPoint(size.width(), 0)
        else:  # VERTICAL
            if role == "next":
                if slide_direction == self.AnimationDirection.DOWN:
                    return QPoint(0, size.height()), QPoint(0, 0)
                else:  # UP
                    return QPoint(0, -size.height()), QPoint(0, 0)
            else:  # current
                if slide_direction == self.AnimationDirection.DOWN:
                    return QPoint(0, 0), QPoint(0, -size.height())
                else:  # UP
                    return QPoint(0, 0), QPoint(0, size.height())

    # ----------------------------------------------------------------------
    # 动画结束后的清理工作
    # ----------------------------------------------------------------------
    def _animation_finished(self, target_index, old_widget, new_widget, scroll_area):
        # 清理透明度效果
        for w in (old_widget, new_widget):
            if w in self._active_effects:
                w.setGraphicsEffect(None)
                del self._active_effects[w]

        # 恢复位置
        old_widget.move(0, 0)
        new_widget.move(0, 0)

        # 正式切换索引
        super().setCurrentIndex(target_index)

        # 恢复滚动区域状态
        if scroll_area:
            scroll_area.setHorizontalScrollBarPolicy(self._orig_hpolicy)
            scroll_area.setVerticalScrollBarPolicy(self._orig_vpolicy)
            scroll_area.horizontalScrollBar().setValue(self._saved_hscroll)
            scroll_area.verticalScrollBar().setValue(self._saved_vscroll)
            # 解除尺寸限制
            scroll_area.setMinimumSize(0, 0)
            scroll_area.setMaximumSize(16777215, 16777215)
            self._update_scroll_area(scroll_area)

        # 发射完成信号
        self.animationFinished.emit(old_widget, new_widget)

        # 重置动画对象并检查是否有排队的切换请求
        self.current_animation = None
        self._check_pending()

    # ----------------------------------------------------------------------
    # 排队请求检查
    # ----------------------------------------------------------------------
    def _check_pending(self):
        if self.pending_index is not None:
            idx = self.pending_index
            self.pending_index = None
            self._start_animation(idx, self._calculate_direction(idx))

    # ----------------------------------------------------------------------
    # 辅助工具
    # ----------------------------------------------------------------------
    def _find_scroll_area(self):
        """向上遍历父控件，寻找最近的 QScrollArea（如果有）"""
        p = self.parent()
        while p:
            if isinstance(p, QScrollArea):
                return p
            p = p.parent()
        return None

    def _save_scroll_state(self, scroll_area):
        if scroll_area:
            self._saved_hscroll = scroll_area.horizontalScrollBar().value()
            self._saved_vscroll = scroll_area.verticalScrollBar().value()
            self._orig_hpolicy = scroll_area.horizontalScrollBarPolicy()
            self._orig_vpolicy = scroll_area.verticalScrollBarPolicy()

    def _prepare_environment(self, scroll_area, cur_widget, next_widget):
        """确保动画期间布局不受干扰"""
        # 统一尺寸
        next_widget.setFixedSize(cur_widget.size())
        next_widget.show()
        next_widget.raise_()

        if scroll_area:
            scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            scroll_area.setFixedSize(scroll_area.size())
            self._update_scroll_area(scroll_area)

    def _update_scroll_area(self, scroll_area):
        """强制刷新滚动区域的布局与几何信息"""
        if not scroll_area:
            return
        scroll_area.viewport().update()
        scroll_area.updateGeometry()
        scroll_area.adjustSize()
        content = scroll_area.widget()
        if content:
            content.updateGeometry()
            content.adjustSize()
            layout = content.layout()
            if layout:
                layout.update()

    def _cleanup_effects(self):
        """在快速响应时清除残留的透明度效果"""
        for w, eff in list(self._active_effects.items()):
            if w.graphicsEffect() == eff:
                w.setGraphicsEffect(None)
        self._active_effects.clear()

    # ----------------------------------------------------------------------
    # 重写尺寸变化处理
    # ----------------------------------------------------------------------
    def resizeEvent(self, event):
        """窗口大小改变时重新调整子控件大小"""
        super().resizeEvent(event)
        # 如果当前有动画，可能需要更新动画参数
        if self.current_animation and self.count() > 0:
            current_widget = self.currentWidget()
            if current_widget:
                for child in self.children():
                    if isinstance(child, QPropertyAnimation):
                        # 这里可以添加动态调整逻辑
                        pass

    # ----------------------------------------------------------------------
    # 便捷工厂方法
    # ----------------------------------------------------------------------
    @classmethod
    def createHorizontal(cls, parent=None, duration=300):
        """创建水平滑动的实例"""
        return cls(parent, duration, cls.Direction.HORIZONTAL)

    @classmethod
    def createVertical(cls, parent=None, duration=300):
        """创建垂直滑动的实例"""
        return cls(parent, duration, cls.Direction.VERTICAL)

# 动画简单堆叠窗口
class MSimpleAnimatedStackedWidget(QStackedWidget):
    animationStarted = pyqtSignal(int, int)
    animationFinished = pyqtSignal(int, int)

    class Direction:
        HORIZONTAL = "horizontal"
        VERTICAL = "vertical"

    def __init__(self, parent=None, animation_duration: int = 300, direction: str = Direction.HORIZONTAL):
        super().__init__(parent)
        self.direction = direction
        self.duration = animation_duration
        self.current_animation = None
        self.pending_index = None
        self.effects = {}
        self._initialized = False
        self._pending_operations = []
        self._layout_validated = False  # 新增：布局验证标志

    def showEvent(self, event):
        """确保控件完全初始化后再允许动画"""
        super().showEvent(event)
        # 延迟初始化，确保所有子控件布局完成
        QTimer.singleShot(50, self._on_initialized)

    def _on_initialized(self):
        """初始化完成后的回调"""
        self._initialized = True
        self._layout_validated = True
        self._validate_all_layouts()
        # 处理待执行的操作
        self._process_pending_operations()

    def _validate_all_layouts(self):
        """验证并激活所有子控件的布局"""
        for i in range(self.count()):
            widget = self.widget(i)
            if widget:
                # 强制更新几何信息
                widget.updateGeometry()
                # 激活布局
                if widget.layout():
                    widget.layout().activate()
                # 强制重绘
                widget.repaint()

        # 处理父级布局
        self.updateGeometry()
        if self.layout():
            self.layout().activate()

        # 强制自身重绘
        self.repaint()

    def resizeEvent(self, event):
        """窗口大小改变时确保控件正确布局"""
        super().resizeEvent(event)
        # 标记布局需要重新验证
        self._layout_validated = False
        # 延迟重新验证布局
        QTimer.singleShot(10, self._delayed_layout_validation)

    def _delayed_layout_validation(self):
        """延迟的布局验证"""
        if not self._layout_validated and self._initialized:
            self._validate_all_layouts()
            self._layout_validated = True

    def setCurrentIndex(self, index: int, animated: bool = True):
        """设置当前页面索引"""
        if index == self.currentIndex():
            return

        operation = ('set_index', index, animated)
        if not self._can_execute_operation():
            self._pending_operations.append(operation)
            return

        if not animated:
            self._direct_set_current_index(index)
            return

        # 处理动画冲突
        if self.current_animation:
            if self.pending_index is None:
                self.pending_index = index
            return

        self._start_animation(index)

    def setCurrentWidget(self, widget: QWidget, animated: bool = True):
        """通过widget设置当前页"""
        self.setCurrentIndex(self.indexOf(widget), animated)

    def setCurrentIndexNoAnimation(self, index: int):
        """无动画设置当前页面"""
        self.setCurrentIndex(index, animated=False)

    def setCurrentWidgetNoAnimation(self, widget: QWidget):
        """无动画设置当前widget - 这是您需要的方法"""
        self.setCurrentIndexNoAnimation(self.indexOf(widget))

    def _can_execute_operation(self):
        """检查是否可以执行操作"""
        # 确保控件已初始化且有子控件
        if not self._initialized or self.count() == 0:
            return False

        # 确保布局已验证
        if not self._layout_validated:
            return False

        # 确保当前控件有效且可见
        current_widget = self.currentWidget()
        if not current_widget or not current_widget.isVisible():
            return False

        # 确保尺寸有效
        size = self.size()
        if size.width() <= 0 or size.height() <= 0:
            return False

        return True

    def _process_pending_operations(self):
        """处理待执行的操作"""
        if not self._pending_operations:
            return

        # 复制列表避免在迭代时修改
        operations = self._pending_operations.copy()
        self._pending_operations.clear()

        for operation in operations:
            op_type, *args = operation
            if op_type == 'set_index':
                index, animated = args
                # 延迟执行，确保布局完成
                QTimer.singleShot(10, lambda idx=index, anim=animated:
                self._execute_set_index(idx, anim))

    def _execute_set_index(self, index: int, animated: bool):
        """实际执行设置索引的操作"""
        if not self._can_execute_operation():
            # 如果还不能执行，重新加入队列
            self._pending_operations.append(('set_index', index, animated))
            return

        if not animated:
            self._direct_set_current_index(index)
        else:
            self._start_animation(index)

    def _ensure_widget_ready(self, widget: QWidget):
        """确保控件准备好进行动画 - 增强版本"""
        if not widget:
            return False

        # 确保控件可见
        widget.setVisible(True)

        # 如果布局未验证，先验证布局
        if not self._layout_validated:
            self._validate_all_layouts()
            self._layout_validated = True

        # 强制更新几何信息和布局
        widget.updateGeometry()
        if widget.layout():
            widget.layout().activate()

        # 确保控件有正确的尺寸（基于当前堆叠窗口的实际尺寸）
        stack_size = self.size()
        if widget.size() != stack_size:
            widget.resize(stack_size)

        # 强制重绘
        widget.repaint()

        # 短暂延迟确保渲染完成
        QApplication.processEvents()

        return True

    def _direct_set_current_index(self, index: int):
        """直接设置当前索引，无动画"""
        if not (0 <= index < self.count()):
            return

        self._cleanup()

        # 确保新控件准备好
        new_widget = self.widget(index)
        if new_widget and self._ensure_widget_ready(new_widget):
            super().setCurrentIndex(index)
            new_widget.move(0, 0)
            new_widget.setGraphicsEffect(None)
        else:
            # 如果控件未准备好，使用默认方法
            super().setCurrentIndex(index)

    def _start_animation(self, target_index: int):
        """开始动画 - 修复尺寸获取时机"""
        if not (0 <= target_index < self.count()):
            self._direct_set_current_index(target_index)
            self._check_pending()
            return

        # 在执行动画前再次验证布局
        if not self._layout_validated:
            self._validate_all_layouts()
            self._layout_validated = True

        old_widget = self.currentWidget()
        new_widget = self.widget(target_index)

        # 确保控件准备好
        if not self._ensure_widget_ready(old_widget) or not self._ensure_widget_ready(new_widget):
            # 如果控件仍未准备好，延迟重试
            QTimer.singleShot(20, lambda: self._start_animation(target_index))
            return

        # 获取准确的尺寸（在布局验证后）
        size = self.size()

        # 准备控件层级
        old_widget.show()
        new_widget.show()
        new_widget.raise_()

        # 计算动画方向
        current_idx = self.currentIndex()
        if self.direction == self.Direction.HORIZONTAL:
            if target_index > current_idx:
                new_start = QPoint(size.width(), 0)
                new_end = QPoint(0, 0)
                old_end = QPoint(-size.width(), 0)
            else:
                new_start = QPoint(-size.width(), 0)
                new_end = QPoint(0, 0)
                old_end = QPoint(size.width(), 0)
        else:
            if target_index > current_idx:
                new_start = QPoint(0, size.height())
                new_end = QPoint(0, 0)
                old_end = QPoint(0, -size.height())
            else:
                new_start = QPoint(0, -size.height())
                new_end = QPoint(0, 0)
                old_end = QPoint(0, size.height())

        # 设置初始位置
        try:
            new_widget.move(new_start)
            old_widget.move(0, 0)
        except:
            self._direct_set_current_index(target_index)
            return

        # 设置透明度效果
        self._setup_opacity_effects(old_widget, new_widget)

        # 创建动画组
        self.current_animation = QParallelAnimationGroup()

        # 新页面位置动画
        new_pos_anim = QPropertyAnimation(new_widget, b"pos")
        new_pos_anim.setDuration(self.duration)
        new_pos_anim.setEasingCurve(QEasingCurve.OutCubic)
        new_pos_anim.setStartValue(new_start)
        new_pos_anim.setEndValue(new_end)

        # 旧页面位置动画
        old_pos_anim = QPropertyAnimation(old_widget, b"pos")
        old_pos_anim.setDuration(self.duration)
        old_pos_anim.setEasingCurve(QEasingCurve.OutCubic)
        old_pos_anim.setStartValue(QPoint(0, 0))
        old_pos_anim.setEndValue(old_end)

        # 透明度动画
        new_opacity_anim = QPropertyAnimation(self.effects[new_widget], b"opacity")
        new_opacity_anim.setDuration(self.duration)
        new_opacity_anim.setStartValue(0.0)
        new_opacity_anim.setEndValue(1.0)

        old_opacity_anim = QPropertyAnimation(self.effects[old_widget], b"opacity")
        old_opacity_anim.setDuration(self.duration)
        old_opacity_anim.setStartValue(1.0)
        old_opacity_anim.setEndValue(0.0)

        # 添加到动画组
        self.current_animation.addAnimation(new_pos_anim)
        self.current_animation.addAnimation(old_pos_anim)
        self.current_animation.addAnimation(new_opacity_anim)
        self.current_animation.addAnimation(old_opacity_anim)

        # 连接信号
        self.animationStarted.emit(current_idx, target_index)
        self.current_animation.finished.connect(lambda: self._animation_finished(target_index))
        self.current_animation.start()

    def _setup_opacity_effects(self, old_widget, new_widget):
        """设置透明度效果"""
        self._cleanup_effects()

        try:
            new_effect = QGraphicsOpacityEffect(new_widget)
            new_effect.setOpacity(0.0)
            new_widget.setGraphicsEffect(new_effect)
            self.effects[new_widget] = new_effect

            old_effect = QGraphicsOpacityEffect(old_widget)
            old_effect.setOpacity(1.0)
            old_widget.setGraphicsEffect(old_effect)
            self.effects[old_widget] = old_effect
        except:
            # 如果设置效果失败，继续无透明度动画
            pass

    def _animation_finished(self, target_index):
        """动画完成处理"""
        try:
            old_widget = self.currentWidget()
            self._cleanup()
            super().setCurrentIndex(target_index)
            self.animationFinished.emit(old_widget, self.widget(target_index))
            self._check_pending()
        except:
            # 如果动画完成处理失败，确保直接切换
            self._direct_set_current_index(target_index)

    def _cleanup(self):
        """清理动画资源"""
        try:
            if self.current_animation:
                self.current_animation.stop()
                self.current_animation = None
            self._cleanup_effects()
        except:
            pass

    def _cleanup_effects(self):
        """清理透明度效果"""
        try:
            for widget, effect in self.effects.items():
                try:
                    if widget and widget.graphicsEffect() == effect:
                        widget.setGraphicsEffect(None)
                except:
                    continue
            self.effects.clear()
        except:
            pass

    def _check_pending(self):
        """检查待处理的页面切换"""
        if self.pending_index is not None:
            idx = self.pending_index
            self.pending_index = None
            # 延迟执行，确保状态稳定
            QTimer.singleShot(10, lambda: self.setCurrentIndex(idx))

    # 便捷方法
    def setAnimationDuration(self, duration: int):
        self.duration = duration

    def setSlideDirection(self, direction: str):
        if direction in [self.Direction.HORIZONTAL, self.Direction.VERTICAL]:
            self.direction = direction

    @classmethod
    def horizontal(cls, parent=None, duration=300):
        return cls(parent, duration, cls.Direction.HORIZONTAL)

    @classmethod
    def vertical(cls, parent=None, duration=300):
        return cls(parent, duration, cls.Direction.VERTICAL)

    def force_refresh(self):
        """强制刷新控件状态"""
        self._initialized = False
        self._layout_validated = False
        QTimer.singleShot(100, self._force_refresh_delayed)

    def _force_refresh_delayed(self):
        """延迟刷新"""
        self._initialized = True
        self._layout_validated = True
        self._process_pending_operations()
        # 强制更新所有子控件
        for i in range(self.count()):
            widget = self.widget(i)
            if widget:
                widget.updateGeometry()
                widget.update()