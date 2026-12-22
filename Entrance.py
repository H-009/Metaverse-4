import sys

from PyQt5.QtWidgets import QApplication
from qfluentwidgets import setThemeColor, setTheme, Theme
from qfluentwidgets.common import config

from LoginUI import MainUI as LG
from MainUI import MainUI as M4

class Application:
    """应用程序管理器"""

    def __init__(self):
        self.app = QApplication(sys.argv)

        # 创建窗口
        self.main_window = LG()
        self.next_window = M4()

        # 入口主题
        setTheme(Theme.LIGHT)

        # 连接信号
        self.main_window.window_closed.connect(self.show)

        # 初始隐藏下一个窗口
        self.next_window.hide()

    def show(self):
        # 显示主窗口
        self.next_window.show()
        # 程序主题
        setTheme(Theme.AUTO)

    def run(self):
        """运行应用"""
        self.main_window.show()
        return self.app.exec_()


if __name__ == "__main__":
    print("PyQt窗口关闭通知示例")
    print("主窗口关闭时会通知下一个窗口是否显示")
    #setThemeColor('#28afe9')
    app = Application()
    sys.exit(app.run())