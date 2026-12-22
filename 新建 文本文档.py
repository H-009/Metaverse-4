import sys
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QColorDialog, QComboBox
from qfluentwidgets import (
    setTheme, Theme, setThemeColor,
    PushButton, ComboBox, Slider, FluentWindow
)


class CustomBackgroundTheme(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("自定义背景色主题")
        self.resize(800, 600)

        # 自定义背景色配置
        self.custom_bg_color = QColor(240, 248, 255)  # 爱丽丝蓝
        self.custom_text_color = QColor(25, 25, 112)  # 深蓝色文字

        self.initUI()
        self.applyCustomBackground()

    def initUI(self):
        mainLayout = QVBoxLayout(self)
        mainLayout.setSpacing(20)

        # 标题
        title = QLabel("自定义背景色演示")
        title.setFont(QFont("微软雅黑", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        mainLayout.addWidget(title)

        # 背景色控制面板
        controlLayout = QHBoxLayout()

        # 背景色选择
        bgColorBtn = PushButton("选择背景色")
        bgColorBtn.clicked.connect(self.selectBackgroundColor)

        # 预设背景色
        bgPresets = QComboBox()
        bgPresets.addItems([
            "爱丽丝蓝", "薄荷绿", "薰衣草紫", "奶油白",
            "浅灰", "淡黄", "粉红", "天蓝"
        ])
        bgPresets.currentIndexChanged.connect(self.changeBgPreset)

        controlLayout.addWidget(QLabel("背景色:"))
        controlLayout.addWidget(bgColorBtn)
        controlLayout.addWidget(QLabel("预设:"))
        controlLayout.addWidget(bgPresets)
        controlLayout.addStretch()

        mainLayout.addLayout(controlLayout)

        # 演示区域
        demoCard = QWidget()
        demoCardLayout = QVBoxLayout(demoCard)

        demoTitle = QLabel("内容区域")
        demoTitle.setFont(QFont("微软雅黑", 16, QFont.Bold))
        demoCardLayout.addWidget(demoTitle)

        # 演示按钮
        demoButton = PushButton("主题按钮")
        demoCardLayout.addWidget(demoButton)

        # 演示滑块
        demoSlider = Slider(Qt.Horizontal)
        demoSlider.setRange(0, 100)
        demoSlider.setValue(50)
        demoCardLayout.addWidget(QLabel("滑块演示:"))
        demoCardLayout.addWidget(demoSlider)

        mainLayout.addWidget(demoCard)

    def applyCustomBackground(self):
        """应用自定义背景色到整个应用"""
        bg_color = self.custom_bg_color.name()
        text_color = self.custom_text_color.name()
        lighter_bg = self.custom_bg_color.lighter(105).name()  # 稍亮的背景
        darker_bg = self.custom_bg_color.darker(105).name()  # 稍深的背景

        # 全局 QSS 样式
        custom_qss = f"""
        /* 主窗口背景 */
        QMainWindow, QWidget {{
            background-color: {bg_color};
            color: {text_color};
        }}

        /* 卡片样式 */
        QWidget[class="card"] {{
            background-color: {lighter_bg};
            border: 1px solid {darker_bg};
            border-radius: 8px;
        }}

        /* 按钮样式 */
        QPushButton {{
            background-color: {self.getAccentColor().name()};
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: {self.getAccentColor().darker(110).name()};
        }}
        QPushButton:pressed {{
            background-color: {self.getAccentColor().darker(120).name()};
        }}

        /* 输入框样式 */
        QLineEdit, QComboBox, QSpinBox {{
            background-color: {lighter_bg};
            border: 1px solid {darker_bg};
            border-radius: 4px;
            padding: 4px 8px;
            color: {text_color};
        }}

        /* 滑块样式 */
        QSlider::groove:horizontal {{
            background: {darker_bg};
            height: 6px;
            border-radius: 3px;
        }}
        QSlider::handle:horizontal {{
            background: {self.getAccentColor().name()};
            width: 16px;
            margin: -5px 0;
            border-radius: 8px;
        }}

        /* 标签样式 */
        QLabel {{
            color: {text_color};
        }}

        /* 分组框样式 */
        QGroupBox {{
            font-weight: bold;
            border: 2px solid {darker_bg};
            border-radius: 5px;
            margin-top: 10px;
            padding-top: 10px;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }}
        """

        # 应用样式
        self.setStyleSheet(custom_qss)

        # 同时设置给应用程序（影响所有窗口）
        QApplication.instance().setStyleSheet(custom_qss)

    def selectBackgroundColor(self):
        """选择自定义背景色"""
        color = QColorDialog.getColor(
            self.custom_bg_color,
            self,
            "选择背景颜色",
            QColorDialog.ShowAlphaChannel
        )

        if color.isValid():
            self.custom_bg_color = color
            # 根据背景色亮度自动调整文字颜色
            brightness = self.calculateBrightness(color)
            if brightness > 128:
                self.custom_text_color = QColor(0, 0, 0)  # 黑色文字
            else:
                self.custom_text_color = QColor(255, 255, 255)  # 白色文字

            self.applyCustomBackground()

    def changeBgPreset(self, index):
        """切换预设背景色"""
        presets = [
            (QColor(240, 248, 255), QColor(25, 25, 112)),  # 爱丽丝蓝
            (QColor(245, 255, 250), QColor(0, 100, 0)),  # 薄荷绿
            (QColor(230, 230, 250), QColor(75, 0, 130)),  # 薰衣草紫
            (QColor(255, 253, 208), QColor(139, 69, 19)),  # 奶油白
            (QColor(248, 249, 250), QColor(33, 37, 41)),  # 浅灰
            (QColor(255, 253, 231), QColor(101, 67, 33)),  # 淡黄
            (QColor(255, 240, 245), QColor(199, 21, 133)),  # 粉红
            (QColor(225, 239, 254), QColor(0, 51, 102)),  # 天蓝
        ]

        if 0 <= index < len(presets):
            self.custom_bg_color, self.custom_text_color = presets[index]
            self.applyCustomBackground()

    def calculateBrightness(self, color):
        """计算颜色亮度，用于决定文字颜色"""
        return color.red() * 0.299 + color.green() * 0.587 + color.blue() * 0.114

    def getAccentColor(self):
        """获取强调色（可以与背景色协调）"""
        # 基于背景色生成协调的强调色
        base_hue = self.custom_bg_color.hue()
        if base_hue == -1:  # 灰度颜色
            return QColor(0, 120, 212)  # 默认蓝色

        # 调整色相创建协调的强调色
        accent_hue = (base_hue + 180) % 360  # 互补色
        return QColor.fromHsv(accent_hue, 180, 200)


class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("自定义背景色主窗口")
        self.resize(1000, 700)

        # 添加子界面
        self.homeInterface = CustomBackgroundTheme()


def main():
    app = QApplication(sys.argv)

    # 基础主题设置（仍然需要，但不使用默认背景）
    setTheme(Theme.LIGHT)
    setThemeColor(QColor(0, 120, 212))

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()