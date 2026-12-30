import ctypes
import os
import sys

from MetaverseSDK.MetaverseTool.Config.JsonConfigPool import JCP
from MetaverseSDK.MetaverseUI.MWidgets.MStackedWidget import SimpleAnimatedStackedWidget
from PyQt5.QtGui import QIcon, QRegExpValidator
from PyQt5.QtWidgets import QApplication, QLabel, QVBoxLayout, QLineEdit, QSpacerItem, QSizePolicy, QHBoxLayout, QWidget
from qfluentwidgets import TitleLabel, SplitTitleBar, setThemeColor, LineEdit, BodyLabel, PrimaryPushButton, CheckBox, \
    HyperlinkButton, InfoBar, InfoBarPosition, MessageBox, setTheme, Theme
from qfluentwidgets.components.widgets.frameless_window import FramelessWindow
from qframelesswindow import AcrylicWindow
from PyQt5 import QtGui

from MetaverseSDK.MetaverseUI.MWidgets.MWidget import TransparentWidget
from MetaverseSDK.MetaverseTool import Adaptive, File, Treatment, FilePath

from PyQt5.QtCore import Qt, QRegExp, pyqtSignal


class MainUI(FramelessWindow):
    window_closed = pyqtSignal(bool) # 窗口信号
    def __init__(self):
        super().__init__()
        # 元境根目录
        self.metaverse_path = FilePath.get_appdata_roaming_path("Metaverse 4")
        # 用户目录
        self.user_path = os.path.join(self.metaverse_path,"User")
        # 配置文件
        self.config_file = os.path.join(self.metaverse_path,"config.json")


        # 配置入池
        JCP.load(self.config_file)

        self.init_ui() # 初始化控件
        self.init_window() # 初始化窗口

    # 初始化窗口
    def init_window(self):

        self.setTitleBar(SplitTitleBar(self))
        self.titleBar.raise_()

        # 基础属性
        self.setWindowTitle("元境 4")
        self.setWindowIcon(QIcon("Metaverse 4.ico"))
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("元境")
        self.setMinimumSize(1250,810)

        # 窗口等比例大小
        x,y = Adaptive.screen_center(QApplication.primaryScreen().availableGeometry(),1250,810)
        self.setGeometry(x,y,1250,810)

    # 初始化界面
    def init_ui(self):
        # 主布局
        self.main_Hlayout = QHBoxLayout()

        # 插画
        self.label = QLabel()
        self.label.setScaledContents(True)  # scaledContents=true
        self.label.setPixmap(QtGui.QPixmap("bg.jpg"))
        self.main_Hlayout.addWidget(self.label)

        # 初始化登录页
        self.init_log_widget()
        # 初始化注册页
        self.init_register_widget()
        # 初始化自动登录页面
        self.init_auto_log_widget()

        # 堆叠界面
        self.stacked = SimpleAnimatedStackedWidget()
        self.stacked.addWidget(self.log_widget) # 添加登录页
        self.stacked.addWidget(self.register_widget) # 添加注册页
        self.stacked.addWidget(self.auto_widget) # 添加注册页
        self.set_page() # 设置页面
        self.stacked.setFixedWidth(360) # 锁定宽度
        self.main_Hlayout.addWidget(self.stacked)
        self.setLayout(self.main_Hlayout)

    def init_log_widget(self):
        # 登录界面
        self.log_widget = QWidget()

        # 垂直布局
        self.log_Vlayout = QVBoxLayout()

        # 顶部弹簧
        self.log_Vlayout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # 图片标签
        self.log_logo_label = BodyLabel()
        self.log_logo_label.setMinimumSize(100, 100)
        self.log_logo_label.setMaximumSize(100, 100)
        self.log_logo_label.setScaledContents(True)
        self.log_logo_label.setPixmap(QtGui.QPixmap("M4.png"))
        self.log_Vlayout.addWidget(self.log_logo_label,alignment=Qt.AlignHCenter) # 居中布局

        self.user_name_label = BodyLabel()
        self.user_name_label.setText("用户名")
        self.log_Vlayout.addWidget(self.user_name_label)

        self.user_name_edit = LineEdit()
        self.user_name_edit.setPlaceholderText("输入用户名")
        self.log_Vlayout.addWidget(self.user_name_edit)

        self.key_label = BodyLabel()
        self.key_label.setText("密码")
        self.log_Vlayout.addWidget(self.key_label)

        self.key_edit = LineEdit()
        self.key_edit.setPlaceholderText("输入密码")
        self.key_edit.setEchoMode(QLineEdit.Password)
        self.log_Vlayout.addWidget(self.key_edit)

        # 记住密码勾选框
        self.remember_key = CheckBox()
        self.remember_key.setText("记住密码")
        self.log_Vlayout.addWidget(self.remember_key)

        # 登录按钮
        self.log_button = PrimaryPushButton()
        self.log_button.setText("登录")
        self.log_button.clicked.connect(lambda :self.log(self.user_name_edit.text(),self.key_edit.text()))
        self.log_Vlayout.addWidget(self.log_button)

        # 忘记密码按钮
        self.forgot_key = HyperlinkButton()
        self.forgot_key.setText("忘记密码")
        self.forgot_key.clicked.connect(self.forgot_password)
        self.log_Vlayout.addWidget(self.forgot_key)

        # 没有账户按钮
        self.no_account = HyperlinkButton()
        self.no_account.setText("没有账户?")
        self.no_account.clicked.connect(lambda :self.stacked.setCurrentIndex(1))
        self.log_Vlayout.addWidget(self.no_account)

        # 底部弹簧
        self.log_Vlayout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        self.log_widget.setLayout(self.log_Vlayout)

    def init_register_widget(self):
        # 注册界面
        self.register_widget = TransparentWidget()

        # 垂直布局
        self.register_Vlayout = QVBoxLayout()

        # 顶部弹簧
        self.register_Vlayout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # 图片标签
        self.register_logo_label = BodyLabel()
        self.register_logo_label.setMinimumSize(100, 100)
        self.register_logo_label.setMaximumSize(100, 100)
        self.register_logo_label.setScaledContents(True)
        self.register_logo_label.setPixmap(QtGui.QPixmap("M4.png"))
        self.register_Vlayout.addWidget(self.register_logo_label,alignment=Qt.AlignHCenter) # 居中布局

        self.register_user_name_label = BodyLabel()
        self.register_user_name_label.setText("用户名")
        self.register_Vlayout.addWidget(self.register_user_name_label)

        self.register_user_name_edit = LineEdit()
        self.register_user_name_edit.setPlaceholderText("输入用户名 1-16位")
        # 过滤器 不包含这些字符 至少1个字符
        validator = QRegExpValidator(QRegExp(r'[^\\/:*?"<>|]+'), self.register_user_name_edit)
        self.register_user_name_edit.setValidator(validator) # 设置验证器到输入框
        self.register_user_name_edit.setMaxLength(16) # 最大16位
        self.register_Vlayout.addWidget(self.register_user_name_edit)

        self.register_key_label = BodyLabel()
        self.register_key_label.setText("密码")
        self.register_Vlayout.addWidget(self.register_key_label)

        self.register_key_edit = LineEdit()
        self.register_key_edit.setPlaceholderText("输入密码 1-16位")
        # 过滤器 不包含这些字符 至少1个字符
        validator = QRegExpValidator(QRegExp(r'[^\\/:*?"<>|]+'), self.register_key_edit)
        self.register_key_edit.setValidator(validator) # 设置验证器到输入框
        self.register_key_edit.setMaxLength(16) # 最大16位
        self.register_key_edit.setEchoMode(QLineEdit.Password)
        self.register_Vlayout.addWidget(self.register_key_edit)

        self.register_confirm_key_label = BodyLabel()
        self.register_confirm_key_label.setText("确认密码")
        self.register_Vlayout.addWidget(self.register_confirm_key_label)

        self.again_register_key_edit = LineEdit()
        self.again_register_key_edit.setPlaceholderText("再次输入密码")
        self.again_register_key_edit.setEchoMode(QLineEdit.Password)
        self.register_Vlayout.addWidget(self.again_register_key_edit)

        # 记住密码勾选框
        self.register_remember_key = CheckBox()
        self.register_remember_key.setText("记住密码")
        self.register_Vlayout.addWidget(self.register_remember_key)

        # 登录按钮
        self.register_log_button = PrimaryPushButton()
        self.register_log_button.setText("注册并登录")
        self.register_log_button.clicked.connect(lambda :self.register(self.register_user_name_edit.text(),self.register_key_edit.text(),self.again_register_key_edit.text()))
        self.register_Vlayout.addWidget(self.register_log_button)

        # 已有账户按钮
        self.existing_accounts = HyperlinkButton()
        self.existing_accounts.setText("已有账户？")
        self.existing_accounts.clicked.connect(lambda :self.stacked.setCurrentIndex(0))
        self.register_Vlayout.addWidget(self.existing_accounts)

        # 底部弹簧
        self.register_Vlayout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        self.register_widget.setLayout(self.register_Vlayout)

    def init_auto_log_widget(self):
        # 自动登录界面
        self.auto_widget = TransparentWidget()

        # 垂直布局
        self.auto_Vlayout = QVBoxLayout()
        self.auto_Vlayout.setContentsMargins(20, 20, 20, 20)

        # 顶部弹簧
        self.auto_Vlayout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # 图片标签
        self.auto_logo_label = BodyLabel()
        self.auto_logo_label.setMinimumSize(100, 100)
        self.auto_logo_label.setMaximumSize(100, 100)
        self.auto_logo_label.setScaledContents(True)
        self.auto_logo_label.setPixmap(QtGui.QPixmap("M4.png"))
        self.auto_Vlayout.addWidget(self.auto_logo_label,alignment=Qt.AlignHCenter) # 居中布局

        # 中部小弹簧
        self.auto_Vlayout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Maximum))

        self.auto_user_name_label = TitleLabel()
        self.auto_user_name_label.setText("用户名")
        self.auto_Vlayout.addWidget(self.auto_user_name_label,alignment=Qt.AlignHCenter)

        # 中部小弹簧
        self.auto_Vlayout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Maximum))

        # 登录按钮
        self.auto_log_button = PrimaryPushButton()
        self.auto_log_button.setText("登录")
        self.auto_log_button.clicked.connect(lambda :self.login_success(self.auto_user_name_label.text()))
        self.auto_Vlayout.addWidget(self.auto_log_button)

        # 注销按钮
        self.auto_switch_cancel_button = HyperlinkButton()
        self.auto_switch_cancel_button.setText("注销")
        self.auto_switch_cancel_button.clicked.connect(self.cancel)
        self.auto_Vlayout.addWidget(self.auto_switch_cancel_button)

        # 底部弹簧
        self.auto_Vlayout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        self.auto_widget.setLayout(self.auto_Vlayout)

    # 设置页
    def set_page(self):
        config = JCP.get(self.config_file,["config","user"],None)

        # 没有用户配置
        if len(os.listdir(self.user_path)) == 0:
            self.stacked.setCurrentIndexNoAnimation(1) # 注册
        # 配置为空
        elif config is None:
            self.stacked.setCurrentIndexNoAnimation(0) # 登录
        # 有用户
        else:
            select_user = f"{File.read_json(self.config_file)['config']['user']}.json"
            # 用户入池
            self.user_file = os.path.join(self.user_path,select_user)
            JCP.load(self.user_file)
            user_name = JCP.get(self.user_file,["user_name"])
            user_image = JCP.get(self.user_file,["user_image"])
            remember_password = JCP.get(self.user_file,["remember_password"])
            if remember_password: # 是自动登录
                self.stacked.setCurrentIndexNoAnimation(2)
                self.auto_user_name_label.setText(user_name)
                # 设置头像
                if not user_image is None:
                    self.auto_logo_label.setMinimumSize(150, 150)
                    self.auto_logo_label.setMaximumSize(150, 150)
                    self.auto_logo_label.setPixmap(QtGui.QPixmap(user_image))

    # 登录
    def log(self,name,key):
        # 构建的用户文件
        user_file = os.path.join(self.user_path,f"{name}.json")

        if os.path.exists(user_file): # 用户文件存在
            if Treatment.hash_str(key) != File.read_json(user_file)["user_key"]: # 密码与用户文件中的不一致
                InfoBar.warning(
                    title='警告',
                    content='密码或用户名错误',
                    orient=Qt.Horizontal,
                    isClosable=True,
                    position=InfoBarPosition.TOP_RIGHT,
                    duration=3000,
                    parent=self
                )
            else: # 全部一致
                if self.remember_key.isChecked():  # 自动登录 记住密码
                    JCP.update(self.config_file,["config","user"],name) # 更新用户配置
                    # 用户入池
                    self.user_file = os.path.join(self.user_path, f"{name}.json")
                    JCP.load(self.user_file)
                self.login_success(name) # 登录成功
        else: # 用户文件不存在
            InfoBar.warning(
                title='警告',
                content='密码或用户名错误',
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=3000,
                parent=self
            )

    # 注册
    def register(self,name,key,key2):
        if name == '' or name == ' ': # 用户名为空
            InfoBar.warning(
                title='警告',
                content='用户名不能为空',
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=3000,
                parent=self
            )
        elif key == '' or key == ' ': # 密码为空
            InfoBar.warning(
                title='警告',
                content='密码不能为空',
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=3000,
                parent=self
            )
        elif key != key2: # 密码不一样
            InfoBar.warning(
                title='警告',
                content='两次输入的密码不对',
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=3000,
                parent=self
            )

        else: # 无异常

            # 用户入池
            self.user_file = os.path.join(self.user_path, f"{name}.json")
            JCP.load(self.user_file)
            JCP.update(self.user_file,["user_name"],name)
            JCP.update(self.user_file,["user_image"],None)
            JCP.update(self.user_file,["user_key"],Treatment.hash_str(key))
            JCP.update(self.user_file,["remember_password"],self.register_remember_key.isChecked())
            if self.register_remember_key.isChecked(): # 自动登录 记住密码
                JCP.update(self.config_file, ["config", "user"], name)  # 更新用户配置
            self.login_success(name) # 执行登录

    # 注销
    def cancel(self):
        self.stacked.setCurrentIndex(0)
        JCP.update(self.config_file, ["config", "user"], None)# 更新用户配置
        JCP.save()


    # 忘记密码
    def forgot_password(self):
        print(111)

    # 登录成功
    def login_success(self,name):
        print(f"{name} 登录成功")
        self.window_closed.emit(True)
        JCP.save()
        self.close()

if __name__ == "__main__":
    app = QApplication([])
    mainWin = MainUI()
    mainWin.show()
    sys.exit(app.exec_())

#通过 安全问题验证 生日验证LoginUI.py