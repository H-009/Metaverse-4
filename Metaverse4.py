import ctypes
import os
import sys
import datetime

from MetaverseSDK.MetaverseAPI.Url import UrlBuilder
from MetaverseSDK.MetaverseAPI.UrlKey import ContributorKey, RepoKey
from MetaverseSDK.MetaverseResource.MetaverseFluentIcon import MetaverseFluentIcon
from MetaverseSDK.MetaverseUI.MFluentWidgets.MLayoutSettingCard import LayoutComboBoxSettingCard, \
    LayoutSwitchButtonSettingCard, LayoutSettingCard, LayoutHyperlinkButtonSettingCard, LayoutPrimaryButtonSettingCard, \
    LayoutDangerButtonSettingCard
from MetaverseSDK.MetaverseUI.MWidgets.MApplication import SingleApplication
from MetaverseSDK.MetaverseUI.MWidgets.MStackedWidget import SimpleAnimatedStackedWidget
from MetaverseSDK.MetaverseUI.MWidgets.MWidget import TransparentWidget
from PyQt5 import QtGui
from lunar_python import Solar

import requests
from MetaverseSDK.MetaverseTool.Config.JsonConfigPool import JCP
from MetaverseSDK.MetaverseUI.MCore.MPool.MBasePixmapPool import BPP
from PyQt5.QtGui import QIcon, QPixmap, QColor, QDesktopServices, QRegExpValidator
from PyQt5.QtSvg import QSvgWidget
from PyQt5.QtWidgets import QApplication, QLabel, QVBoxLayout, QHBoxLayout, QSpacerItem, QSizePolicy, QWidget, QLineEdit
from PyQt5.QtCore import Qt, QEasingCurve, QUrl, QLocale, pyqtSignal, QRegExp
from qfluentwidgets import FluentWindow, FluentIcon, PopUpAniStackedWidget, NavigationItemPosition, \
    TitleLabel, ProgressRing, SingleDirectionScrollArea, SimpleCardWidget, \
    BodyLabel, ComboBox, IconWidget, PushButton, CaptionLabel, StrongBodyLabel, SubtitleLabel, Pivot, \
    InfoBar, InfoBarPosition, Dialog, FlowLayout, TransparentToolButton, RoundMenu, Action, ToolButton, ImageLabel, \
    setTheme, Theme, setThemeColor, AdaptiveFlowLayout, SwitchButton, FluentTranslator, SplitTitleBar, LineEdit, \
    CheckBox, PrimaryPushButton, HyperlinkButton
from MetaverseSDK.MetaverseTool import FilePath, Adaptive, File, Treatment
from MetaverseSDK.MetaverseResource import MetaverseWeatherPNG
from qfluentwidgets.components.widgets.frameless_window import FramelessWindow


def is_spring_festival(target_date=None):
    """
    判断指定日期是否为春节（农历正月初一）
    :param target_date: datetime.date 对象，默认为今天
    :return: bool
    """
    if target_date is None:
        target_date = datetime.date.today()

    # 将公历日期转换为农历对象
    solar = Solar.fromYmd(target_date.year, target_date.month, target_date.day)
    lunar = solar.getLunar()

    # 判断农历月份是否为1月，日期是否为1日
    return lunar.getMonth() == 1 and lunar.getDay() == 1

class LoginUI(FramelessWindow):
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
                    self.auto_logo_label.setMinimumSize(100, 100)
                    self.auto_logo_label.setMaximumSize(100, 100)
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

class MainUI(FluentWindow):
    def __init__(self):
        super().__init__()

        # 元境根目录
        self.metaverse_path = FilePath.get_appdata_roaming_path("Metaverse 4")
        # 用户目录
        self.user_path = os.path.join(self.metaverse_path,"User")
        # 配置文件
        self.config_file = os.path.join(self.metaverse_path,"config.json")


        # API密钥

        # 加入池
        JCP.load(self.config_file)

        # 资源入池
        BPP.load("Sunny",MetaverseWeatherPNG.Sunny)
        BPP.load("Night",MetaverseWeatherPNG.Night)
        BPP.load("Cloudy",MetaverseWeatherPNG.Cloudy)
        BPP.load("SunnyCloudy",MetaverseWeatherPNG.SunnyCloudy)
        BPP.load("NightCloudy",MetaverseWeatherPNG.NightCloudy)
        BPP.load("Overcast",MetaverseWeatherPNG.Overcast)
        BPP.load("Shower",MetaverseWeatherPNG.Shower)
        BPP.load("ThunderShower",MetaverseWeatherPNG.ThunderShower)
        BPP.load("ThunderShowerHail",MetaverseWeatherPNG.ThunderShowerHail)
        BPP.load("LightRain",MetaverseWeatherPNG.LightRain)
        BPP.load("ModerateRain",MetaverseWeatherPNG.ModerateRain)
        BPP.load("HeavyRain",MetaverseWeatherPNG.HeavyRain)
        BPP.load("Storm",MetaverseWeatherPNG.Storm)
        BPP.load("HeavyStorm",MetaverseWeatherPNG.HeavyStorm)
        BPP.load("IceRain",MetaverseWeatherPNG.IceRain)
        BPP.load("Sleet",MetaverseWeatherPNG.Sleet)
        BPP.load("SnowFlurry",MetaverseWeatherPNG.SnowFlurry)
        BPP.load("LightSnow",MetaverseWeatherPNG.LightSnow)
        BPP.load("ModerateSnow",MetaverseWeatherPNG.ModerateSnow)
        BPP.load("HeavySnow",MetaverseWeatherPNG.HeavySnow)
        BPP.load("SnowStorm",MetaverseWeatherPNG.SnowStorm)
        BPP.load("Dust",MetaverseWeatherPNG.Dust)
        BPP.load("DustStorm",MetaverseWeatherPNG.DustStorm)
        BPP.load("Foggy",MetaverseWeatherPNG.Foggy)
        BPP.load("Haze",MetaverseWeatherPNG.Haze)
        BPP.load("Windy",MetaverseWeatherPNG.Windy)
        BPP.load("Hurricane",MetaverseWeatherPNG.Hurricane)
        BPP.load("Tornado",MetaverseWeatherPNG.Tornado)
        BPP.load("Cold",MetaverseWeatherPNG.Cold)
        BPP.load("Unknown",MetaverseWeatherPNG.Unknown)

        # 天气映射表
        self.weather_map = {
            "0": "Sunny",
            "1": "Night",
            "2": "Sunny",
            "3": "Night",
            "4": "Cloudy",
            "5": "SunnyCloudy",
            "6": "NightCloudy",
            "7": "SunnyCloudy",
            "8": "NightCloudy",
            "9": "Overcast",
            "10": "Shower",
            "11": "ThunderShower",
            "12": "ThunderShowerHail",
            "13": "LightRain",
            "14": "ModerateRain",
            "15": "HeavyRain",
            "16": "Storm",
            "17": "HeavyStorm",
            "18": "HeavyStorm",
            "19": "IceRain",
            "20": "Sleet",
            "21": "SnowFlurry",
            "22": "LightSnow",
            "23": "ModerateSnow",
            "24": "HeavySnow",
            "25": "SnowStorm",
            "26": "Dust",
            "27": "Dust",
            "28": "DustStorm",
            "29": "DustStorm",
            "30": "Foggy",
            "31": "Haze",
            "32": "Windy",
            "33": "Windy",
            "34": "Hurricane",
            "35": "Hurricane",
            "36": "Tornado",
            "37": "Cold",
            "38": "Sunny",
            "99": "Unknown",
        }

        self.init_window() # 初始化窗口
        self.init_navigationInterface() # 初始化导航栏

        #if is_spring_festival(datetime.date(2027,2,6)):
        if is_spring_festival():
            print("今天是春节")
            setThemeColor(QColor("#E60012"))
            self.setCustomBackgroundColor(QColor("#6E0F14"), QColor("#6E0F14"))
            bar = InfoBar(
                icon=FluentIcon.INFO,
                title="🎉",
                content="今天是春节",
                duration=-1,  # 不自动消失
                position=InfoBarPosition.TOP,
                parent=self
            )
            bar.setCustomBackgroundColor(QColor("#6E0F14"),QColor("#6E0F14"))

    # 初始化窗口
    def init_window(self):
        # 基础属性
        self.setWindowTitle("元境 4")
        self.setWindowIcon(QIcon("Metaverse 4.ico"))
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("元境")

        # 系统缩放
        screen_size = QApplication.primaryScreen().availableGeometry()
        # 中心坐标
        h = 1600
        w = 900
        x = (screen_size.width() - h) // 2
        y = (screen_size.height() - w) // 2
        self.setGeometry(x, y, h, w)  # 窗口大小 还原

    # 初始化导航栏
    def init_navigationInterface(self):
        # 主页
        self.Home = QWidget(self)
        self.Home.setObjectName("Home")
        self.init_homepage()# 初始化主页
        self.addSubInterface(
            self.Home,
            FluentIcon.HOME,
            "主页"
        )

        # 仪表盘
        self.DashBoard = QWidget(self)
        self.DashBoard.setObjectName("DashBoard")
        self.init_dashboard()  # 初始化仪表盘
        self.addSubInterface(
            self.DashBoard,
            FluentIcon.SPEED_HIGH,
            "仪表盘"
        )

        # 天气
        self.Weather = QWidget(self)
        self.Weather.setObjectName("Weather")
        self.init_weather() # 初始化天气
        self.addSubInterface(
            self.Weather,
            FluentIcon.BRIGHTNESS,
            "天气"
        )

        # 库
        self.Library = QWidget(self)
        self.Library.setObjectName("Library")
        self.init_library() # 初始化库
        self.addSubInterface(
            self.Library,
            FluentIcon.LIBRARY,
            "库"
        )

        # 账户
        self.Accounts = QWidget(self)
        self.Accounts.setObjectName("Accounts")
        self.addSubInterface(
            self.Accounts,
            "M4.png",
            "User",
            NavigationItemPosition.BOTTOM
        )

        # 设置
        self.Setting = QWidget(self)
        self.Setting.setObjectName("Setting")
        self.init_setting() # 初始化设置
        self.addSubInterface(
            self.Setting,
            FluentIcon.SETTING,
            "设置",
            position=NavigationItemPosition.BOTTOM
        )

    # 初始化主页
    def init_homepage(self):
        layout = QVBoxLayout(self.Home) # 布局

        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
        self.welcome_label = TitleLabel(f"欢迎,")
        self.text_label = BodyLabel("欢迎回到元境")
        self.text_label.setAlignment(Qt.AlignCenter)
        self.welcome_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.welcome_label)
        layout.addWidget(self.text_label)
        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))


    # 初始化仪表盘
    def init_dashboard(self):
        # 嵌入垂直布局
        self.dashboard_vlayout = QVBoxLayout(self.DashBoard)

        self.progress_ring1 = ProgressRing()
        self.progress_ring1.setTextVisible(True)
        self.progress_ring1.setFormat("111")
        self.progress_ring1.setFixedSize(150, 150)
        self.dashboard_vlayout.addWidget(self.progress_ring1)

        self.progress_ring = ProgressRing()
        self.progress_ring.setFixedSize(150, 150)
        self.dashboard_vlayout.addWidget(self.progress_ring)

        self.progress_ring1.setValue(100)

        self.progress_ring.setValue(75)

    # 初始化天气
    def init_weather(self):
        # 天气实况卡片
        def weather_today_card():
            weather_today_card = SimpleCardWidget()
            weather_today_card.setFixedHeight(100)
            weather_today_card_layout = QHBoxLayout()  # 卡片布局
            weather_today_card_layout.setSpacing(10)
            weather_today_card_layout.setContentsMargins(20, 10, 20, 10)
            weather_today_card.setLayout(weather_today_card_layout)
            self.weather_today_image_label = ImageLabel(BPP.get("Unknown"))  # 天气图标
            self.weather_today_image_label.scaledToHeight(60)
            weather_today_card_layout.addWidget(self.weather_today_image_label)
            self.weather_city_label = TitleLabel("临沂")  # 城市文本
            weather_today_card_layout.addWidget(self.weather_city_label)
            self.weather_today_temperature_label = TitleLabel("0℃")  # 温度文本
            weather_today_card_layout.addWidget(self.weather_today_temperature_label)
            self.weather_today_text_label = TitleLabel("晴")  # 天气文本
            weather_today_card_layout.addWidget(self.weather_today_text_label)
            weather_today_card_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            update_layout = QVBoxLayout()  # 更新文本布局
            update_layout.setSpacing(0)
            self.weather_Last_update_button = ToolButton(FluentIcon.SYNC)
            self.weather_Last_update_button.setFixedSize(35,30)
            self.weather_Last_update_button.clicked.connect(self.update_weather)
            update_layout.addWidget(self.weather_Last_update_button,alignment=Qt.AlignRight)
            self.weather_Last_update_text_label = BodyLabel("最后更新")  # 最后更新文本
            self.weather_Last_update_text_label.setFixedHeight(20)
            self.weather_Last_update_time_label = BodyLabel("15:17")  # 最后更新时间
            self.weather_Last_update_time_label.setFixedHeight(20)
            update_layout.addWidget(self.weather_Last_update_text_label)
            update_layout.addWidget(self.weather_Last_update_time_label, alignment=Qt.AlignRight)
            weather_today_card_layout.addLayout(update_layout)
            self.weather_view_layout.addWidget(weather_today_card)

        # 未来3天天气预报卡片
        def weather_future_card():
            # 未来3天天气预报布局
            self.weather_future_hlayout = QHBoxLayout()
            # 第一天卡片
            self.weather_future_card_1 = SimpleCardWidget()
            self.weather_future_card_1.setFixedHeight(110)
            main_layout = QVBoxLayout()
            main_layout.addWidget(BodyLabel("今天"))
            layout_1 = QHBoxLayout()
            main_layout.addLayout(layout_1)
            self.weather_future_card_1.setLayout(main_layout)
            self.weather_future_image_label_1_1 = ImageLabel(BPP.get("Unknown"))  # 白天天气图标
            self.weather_future_image_label_1_1.scaledToHeight(60)
            layout_1.addWidget(self.weather_future_image_label_1_1)
            self.weather_future_image_label_1_2 = ImageLabel(BPP.get("Unknown"))  # 黑天天气图标
            self.weather_future_image_label_1_2.scaledToHeight(60)
            layout_1.addWidget(self.weather_future_image_label_1_2)
            layout_temperature = QVBoxLayout()
            self.max_temperature_1 = BodyLabel("10℃")  # 最高气温
            self.max_temperature_1.setFixedHeight(20)
            self.min_temperature_1 = BodyLabel("0℃")  # 最低气温
            self.min_temperature_1.setFixedHeight(20)
            layout_temperature.addWidget(self.max_temperature_1, alignment=Qt.AlignRight)
            layout_temperature.addWidget(self.min_temperature_1, alignment=Qt.AlignRight)
            layout_1.addLayout(layout_temperature)
            layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            self.weather_future_hlayout.addWidget(self.weather_future_card_1)
            # 第二天卡片
            self.weather_future_card_2 = SimpleCardWidget()
            self.weather_future_card_2.setFixedHeight(110)
            main_layout = QVBoxLayout()
            main_layout.addWidget(BodyLabel("明天"))
            layout_2 = QHBoxLayout()
            main_layout.addLayout(layout_2)
            self.weather_future_card_2.setLayout(main_layout)
            self.weather_future_image_label_2_1 = ImageLabel(BPP.get("Unknown"))  # 白天天气图标
            self.weather_future_image_label_2_1.scaledToHeight(60)
            layout_2.addWidget(self.weather_future_image_label_2_1)
            self.weather_future_image_label_2_2 = ImageLabel(BPP.get("Unknown"))  # 黑天天气图标
            self.weather_future_image_label_2_2.scaledToHeight(60)
            layout_2.addWidget(self.weather_future_image_label_2_2)
            layout_temperature = QVBoxLayout()
            self.max_temperature_2 = BodyLabel("7℃")  # 最高气温
            self.max_temperature_2.setFixedHeight(20)
            self.min_temperature_2 = BodyLabel("-2℃")  # 最低气温
            self.min_temperature_2.setFixedHeight(20)
            layout_temperature.addWidget(self.max_temperature_2, alignment=Qt.AlignRight)
            layout_temperature.addWidget(self.min_temperature_2, alignment=Qt.AlignRight)
            layout_2.addLayout(layout_temperature)
            layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            self.weather_future_hlayout.addWidget(self.weather_future_card_2)
            # 第三天卡片
            self.weather_future_card_3 = SimpleCardWidget()
            self.weather_future_card_3.setFixedHeight(110)
            main_layout = QVBoxLayout()
            main_layout.addWidget(BodyLabel("后天"))
            layout_3 = QHBoxLayout()
            main_layout.addLayout(layout_3)
            self.weather_future_card_3.setLayout(main_layout)
            self.weather_future_image_label_3_1 = ImageLabel(BPP.get("Unknown"))  # 白天天气图标
            self.weather_future_image_label_3_1.scaledToHeight(60)
            layout_3.addWidget(self.weather_future_image_label_3_1)
            self.weather_future_image_label_3_2 = ImageLabel(BPP.get("Unknown"))  # 黑天天气图标
            self.weather_future_image_label_3_2.scaledToHeight(60)
            layout_3.addWidget(self.weather_future_image_label_3_2)
            layout_temperature = QVBoxLayout()
            self.max_temperature_3 = BodyLabel("0℃")  # 最高气温
            self.max_temperature_3.setFixedHeight(20)
            self.min_temperature_3 = BodyLabel("-5℃")  # 最低气温
            self.min_temperature_3.setFixedHeight(20)
            layout_temperature.addWidget(self.max_temperature_3, alignment=Qt.AlignRight)
            layout_temperature.addWidget(self.min_temperature_3, alignment=Qt.AlignRight)
            layout_3.addLayout(layout_temperature)
            layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            self.weather_future_hlayout.addWidget(self.weather_future_card_3)
            self.weather_view_layout.addLayout(self.weather_future_hlayout)

        # 天气详情堆叠卡片
        def weather_details_stacked_card():
            # 天气详情卡片
            weather_details_card = SimpleCardWidget()
            weather_details_card.setFixedHeight(250)
            details_layout = QVBoxLayout()  # 详情布局
            weather_details_card.setLayout(details_layout)
            details_layout.addWidget(SubtitleLabel("天气详情"))  # 详情文本
            self.details_pivot = Pivot()
            self.details_pivot.setFixedWidth(100)
            self.details_pivot.addItem(routeKey="today", text="今天",onClick=lambda: self.details_stackedwidget.setCurrentIndex(0))
            self.details_pivot.addItem(routeKey="tomorrow", text="明天",onClick=lambda: self.details_stackedwidget.setCurrentIndex(1))
            self.details_pivot.addItem(routeKey="dayaftertomorrow", text="后天",onClick=lambda: self.details_stackedwidget.setCurrentIndex(2))
            self.details_pivot.setCurrentItem("today")  # 默认页
            details_layout.addWidget(self.details_pivot)  # 顶部导航栏
            self.details_stackedwidget = PopUpAniStackedWidget()
            # 详情界面1
            self.details_widget_1 = QWidget()
            self.details_layout_1 = QHBoxLayout()
            self.details_widget_1.setLayout(self.details_layout_1)
            precipitation_card_1 = SimpleCardWidget()  # 降水卡片1
            precipitation_layout_1 = QVBoxLayout()  # 降水布局1
            precipitation_layout_1.addWidget(SubtitleLabel("降水"))
            self.precipitation_1 = BodyLabel("降水量 0.20 mm")
            self.precipitation_probability_1 = BodyLabel("降水概率 0.45 %")
            precipitation_layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            precipitation_layout_1.addWidget(self.precipitation_1)
            precipitation_layout_1.addWidget(self.precipitation_probability_1)
            precipitation_layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            precipitation_card_1.setLayout(precipitation_layout_1)
            wind_card_1 = SimpleCardWidget()  # 风向卡片1
            wind_layout_1 = QVBoxLayout()  # 风向布局1
            wind_layout_1.addWidget(SubtitleLabel("风向"))
            self.qind_direction_1 = BodyLabel("风向 东")
            self.wind_direction_angle_1 = BodyLabel("风向角度 90")
            wind_layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            wind_layout_1.addWidget(self.qind_direction_1)
            wind_layout_1.addWidget(self.wind_direction_angle_1)
            wind_layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            wind_card_1.setLayout(wind_layout_1)
            speed_card_1 = SimpleCardWidget()  # 风速卡片1
            speed_layout_1 = QVBoxLayout()  # 风速布局1
            speed_layout_1.addWidget(SubtitleLabel("风速"))
            self.wind_speed_1 = BodyLabel("风速 15.3 km/h")
            self.wind_rating_1 = BodyLabel("风力等级 3")
            speed_layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            speed_layout_1.addWidget(self.wind_speed_1)
            speed_layout_1.addWidget(self.wind_rating_1)
            speed_layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            speed_card_1.setLayout(speed_layout_1)
            humidity_card_1 = SimpleCardWidget()  # 湿度卡片1
            humidity_layout_1 = QVBoxLayout()  # 湿度布局1
            humidity_layout_1.addWidget(SubtitleLabel("湿度"))
            self.relative_humidity_1 = BodyLabel("相对湿度 45 %")
            humidity_layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            humidity_layout_1.addWidget(self.relative_humidity_1)
            humidity_layout_1.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            humidity_card_1.setLayout(humidity_layout_1)
            # 详情界面1添加卡片并添加堆叠窗口
            self.details_layout_1.addWidget(precipitation_card_1)
            self.details_layout_1.addWidget(wind_card_1)
            self.details_layout_1.addWidget(speed_card_1)
            self.details_layout_1.addWidget(humidity_card_1)
            self.details_stackedwidget.addWidget(self.details_widget_1)
            # 详情界面2
            self.details_widget_2 = QWidget()
            self.details_layout_2 = QHBoxLayout()
            self.details_widget_2.setLayout(self.details_layout_2)
            precipitation_card_2 = SimpleCardWidget()  # 降水卡片1
            precipitation_layout_2 = QVBoxLayout()  # 降水布局1
            precipitation_layout_2.addWidget(SubtitleLabel("降水"))
            self.precipitation_2 = BodyLabel("降水量 0.00 mm")
            self.precipitation_probability_2 = BodyLabel("降水概率 0.10 %")
            precipitation_layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            precipitation_layout_2.addWidget(self.precipitation_2)
            precipitation_layout_2.addWidget(self.precipitation_probability_2)
            precipitation_layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            precipitation_card_2.setLayout(precipitation_layout_2)
            wind_card_2 = SimpleCardWidget()  # 风向卡片1
            wind_layout_2 = QVBoxLayout()  # 风向布局1
            wind_layout_2.addWidget(SubtitleLabel("风向"))
            self.qind_direction_2 = BodyLabel("风向 西北")
            self.wind_direction_angle_2 = BodyLabel("风向角度 180")
            wind_layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            wind_layout_2.addWidget(self.qind_direction_2)
            wind_layout_2.addWidget(self.wind_direction_angle_2)
            wind_layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            wind_card_2.setLayout(wind_layout_2)
            speed_card_2 = SimpleCardWidget()  # 风速卡片1
            speed_layout_2 = QVBoxLayout()  # 风速布局1
            speed_layout_2.addWidget(SubtitleLabel("风速"))
            self.wind_speed_2 = BodyLabel("风速 5.2 km/h")
            self.wind_rating_2 = BodyLabel("风力等级 1")
            speed_layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            speed_layout_2.addWidget(self.wind_speed_2)
            speed_layout_2.addWidget(self.wind_rating_2)
            speed_layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            speed_card_2.setLayout(speed_layout_2)
            humidity_card_2 = SimpleCardWidget()  # 湿度卡片1
            humidity_layout_2 = QVBoxLayout()  # 湿度布局1
            humidity_layout_2.addWidget(SubtitleLabel("湿度"))
            self.relative_humidity_2 = BodyLabel("相对湿度 15 %")
            humidity_layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            humidity_layout_2.addWidget(self.relative_humidity_2)
            humidity_layout_2.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            humidity_card_2.setLayout(humidity_layout_2)
            # 详情界面2添加卡片并添加堆叠窗口
            self.details_layout_2.addWidget(precipitation_card_2)
            self.details_layout_2.addWidget(wind_card_2)
            self.details_layout_2.addWidget(speed_card_2)
            self.details_layout_2.addWidget(humidity_card_2)
            self.details_stackedwidget.addWidget(self.details_widget_2)
            # 详情界面3
            self.details_widget_3 = QWidget()
            self.details_layout_3 = QHBoxLayout()
            self.details_widget_3.setLayout(self.details_layout_3)
            precipitation_card_3 = SimpleCardWidget()  # 降水卡片1
            precipitation_layout_3 = QVBoxLayout()  # 降水布局1
            precipitation_layout_3.addWidget(SubtitleLabel("降水"))
            self.precipitation_3 = BodyLabel("降水量 0.00 mm")
            self.precipitation_probability_3 = BodyLabel("降水概率 0.00 %")
            precipitation_layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            precipitation_layout_3.addWidget(self.precipitation_3)
            precipitation_layout_3.addWidget(self.precipitation_probability_3)
            precipitation_layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            precipitation_card_3.setLayout(precipitation_layout_3)
            wind_card_3 = SimpleCardWidget()  # 风向卡片1
            wind_layout_3 = QVBoxLayout()  # 风向布局1
            wind_layout_3.addWidget(SubtitleLabel("风向"))
            self.qind_direction_3 = BodyLabel("风向 南")
            self.wind_direction_angle_3 = BodyLabel("风向角度 270")
            wind_layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            wind_layout_3.addWidget(self.qind_direction_3)
            wind_layout_3.addWidget(self.wind_direction_angle_3)
            wind_layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            wind_card_3.setLayout(wind_layout_3)
            speed_card_3 = SimpleCardWidget()  # 风速卡片1
            speed_layout_3 = QVBoxLayout()  # 风速布局1
            speed_layout_3.addWidget(SubtitleLabel("风速"))
            self.wind_speed_3 = BodyLabel("风速 1.2 km/h")
            self.wind_rating_3 = BodyLabel("风力等级 0")
            speed_layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            speed_layout_3.addWidget(self.wind_speed_3)
            speed_layout_3.addWidget(self.wind_rating_3)
            speed_layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            speed_card_3.setLayout(speed_layout_3)
            humidity_card_3 = SimpleCardWidget()  # 湿度卡片1
            humidity_layout_3 = QVBoxLayout()  # 湿度布局1
            humidity_layout_3.addWidget(SubtitleLabel("湿度"))
            self.relative_humidity_3 = BodyLabel("相对湿度 35 %")
            humidity_layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            humidity_layout_3.addWidget(self.relative_humidity_3)
            humidity_layout_3.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            humidity_card_3.setLayout(humidity_layout_3)
            # 详情界面3添加卡片并添加堆叠窗口
            self.details_layout_3.addWidget(precipitation_card_3)
            self.details_layout_3.addWidget(wind_card_3)
            self.details_layout_3.addWidget(speed_card_3)
            self.details_layout_3.addWidget(humidity_card_3)
            self.details_stackedwidget.addWidget(self.details_widget_3)
            # 详情布局添加堆叠窗口
            details_layout.addWidget(self.details_stackedwidget)
            self.weather_view_layout.addWidget(weather_details_card)

        # 生活指数堆叠卡片
        def weather_life_stacked_card():
            # 第一天
            def day_1():
                # 第一天
                life_widget = QWidget()
                life_layout = QVBoxLayout()
                life_widget.setLayout(life_layout)
                # 空调开启卡片
                air_conditioning_card = SimpleCardWidget()
                air_conditioning_layout = QVBoxLayout()  # 空调开启布局
                air_conditioning_layout.addWidget(SubtitleLabel("空调开启"))
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_conditioning_title_1 = BodyLabel("开启制暖空调")
                air_conditioning_layout.addWidget(self.air_conditioning_title_1)
                self.air_conditioning_text_1 = BodyLabel("暂缺")
                air_conditioning_layout.addWidget(self.air_conditioning_text_1)
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                air_conditioning_card.setLayout(air_conditioning_layout)
                life_layout.addWidget(air_conditioning_card)  # 嵌入天气详情布局
                # 空气污染扩散条件卡片
                air_pollution_diffusion_conditions_card = SimpleCardWidget()
                air_pollution_diffusion_conditions_layout = QVBoxLayout()
                air_pollution_diffusion_conditions_layout.addWidget(SubtitleLabel("空气污染扩散条件"))
                air_pollution_diffusion_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_pollution_diffusion_conditions_title_1 = BodyLabel("良")
                air_pollution_diffusion_conditions_layout.addWidget(self.air_pollution_diffusion_conditions_title_1)
                self.air_pollution_diffusion_conditions_text_1 = BodyLabel("暂缺")
                air_pollution_diffusion_conditions_layout.addWidget(self.air_pollution_diffusion_conditions_text_1)
                air_pollution_diffusion_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                air_pollution_diffusion_conditions_card.setLayout(air_pollution_diffusion_conditions_layout)
                life_layout.addWidget(air_pollution_diffusion_conditions_card)  # 嵌入天气详情布局
                # 晾晒卡片
                dry_card = SimpleCardWidget()
                dry_layout = QVBoxLayout()
                dry_layout.addWidget(SubtitleLabel("晾晒"))
                dry_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.dry_title_1 = BodyLabel("不宜")
                dry_layout.addWidget(self.dry_title_1)
                self.dry_text_1 = BodyLabel("暂缺")
                dry_layout.addWidget(self.dry_text_1)
                dry_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                dry_card.setLayout(dry_layout)
                life_layout.addWidget(dry_card)  # 嵌入天气详情布局
                # 过敏卡片
                allergies_card = SimpleCardWidget()
                allergies_layout = QVBoxLayout()
                allergies_layout.addWidget(SubtitleLabel("过敏"))
                allergies_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.allergies_title_1 = BodyLabel("极不易发")
                allergies_layout.addWidget(self.allergies_title_1)
                self.allergies_text_1 = BodyLabel("暂缺")
                allergies_layout.addWidget(self.allergies_text_1)
                allergies_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                allergies_card.setLayout(allergies_layout)
                life_layout.addWidget(allergies_card)  # 嵌入天气详情布局
                # 啤酒卡片
                beer_card = SimpleCardWidget()
                beer_layout = QVBoxLayout()
                beer_layout.addWidget(SubtitleLabel("啤酒"))
                beer_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.beer_title_1 = BodyLabel("不适宜")
                beer_layout.addWidget(self.beer_title_1)
                self.beer_text_1 = BodyLabel("暂缺")
                beer_layout.addWidget(self.beer_text_1)
                beer_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                beer_card.setLayout(beer_layout)
                life_layout.addWidget(beer_card)  # 嵌入天气详情布局
                # 划船卡片
                boating_card = SimpleCardWidget()
                boating_layout = QVBoxLayout()
                boating_layout.addWidget(SubtitleLabel("划船"))
                boating_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.boating_title_1 = BodyLabel("不适宜")
                boating_layout.addWidget(self.boating_title_1)
                self.boating_text_1 = BodyLabel("暂缺")
                boating_layout.addWidget(self.boating_text_1)
                boating_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                boating_card.setLayout(boating_layout)
                life_layout.addWidget(boating_card)  # 嵌入天气详情布局
                # 洗车卡片
                car_wash_card = SimpleCardWidget()
                car_wash_layout = QVBoxLayout()
                car_wash_layout.addWidget(SubtitleLabel("洗车"))
                car_wash_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.car_wash_title_1 = BodyLabel("不宜")
                car_wash_layout.addWidget(self.car_wash_title_1)
                self.car_wash_text_1 = BodyLabel("暂缺")
                car_wash_layout.addWidget(self.car_wash_text_1)
                car_wash_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                car_wash_card.setLayout(car_wash_layout)
                life_layout.addWidget(car_wash_card)  # 嵌入天气详情布局
                # 舒适度卡片
                comfort_card = SimpleCardWidget()
                comfort_layout = QVBoxLayout()
                comfort_layout.addWidget(SubtitleLabel("舒适度"))
                comfort_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.comfort_title_1 = BodyLabel("较不舒适")
                comfort_layout.addWidget(self.comfort_title_1)
                self.comfort_text_1 = BodyLabel("暂缺")
                comfort_layout.addWidget(self.comfort_text_1)
                comfort_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                comfort_card.setLayout(comfort_layout)
                life_layout.addWidget(comfort_card)  # 嵌入天气详情布局
                # 穿衣卡片
                dressing_card = SimpleCardWidget()
                dressing_layout = QVBoxLayout()
                dressing_layout.addWidget(SubtitleLabel("穿衣"))
                dressing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.dressing_title_1 = BodyLabel("冷")
                dressing_layout.addWidget(self.dressing_title_1)
                self.dressing_text_1 = BodyLabel("暂缺")
                dressing_layout.addWidget(self.dressing_text_1)
                dressing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                dressing_card.setLayout(dressing_layout)
                life_layout.addWidget(dressing_card)  # 嵌入天气详情布局
                # 钓鱼卡片
                fishing_card = SimpleCardWidget()
                fishing_layout = QVBoxLayout()
                fishing_layout.addWidget(SubtitleLabel("钓鱼"))
                fishing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.fishing_title_1 = BodyLabel("不宜")
                fishing_layout.addWidget(self.fishing_title_1)
                self.fishing_text_1 = BodyLabel("暂缺")
                fishing_layout.addWidget(self.fishing_text_1)
                fishing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                fishing_card.setLayout(fishing_layout)
                life_layout.addWidget(fishing_card)  # 嵌入天气详情布局
                # 感冒卡片
                cold_card = SimpleCardWidget()
                cold_layout = QVBoxLayout()
                cold_layout.addWidget(SubtitleLabel("感冒"))
                cold_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.cold_title_1 = BodyLabel("易发")
                cold_layout.addWidget(self.cold_title_1)
                self.cold_text_1 = BodyLabel("暂缺")
                cold_layout.addWidget(self.cold_text_1)
                cold_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                cold_card.setLayout(cold_layout)
                life_layout.addWidget(cold_card)  # 嵌入天气详情布局
                # 放风筝卡片
                fly_kite_card = SimpleCardWidget()
                fly_kite_layout = QVBoxLayout()
                fly_kite_layout.addWidget(SubtitleLabel("放风筝"))
                fly_kite_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.fly_kite_title_1 = BodyLabel("不宜")
                fly_kite_layout.addWidget(self.fly_kite_title_1)
                self.fly_kite_text_1 = BodyLabel("暂缺")
                fly_kite_layout.addWidget(self.fly_kite_text_1)
                fly_kite_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                fly_kite_card.setLayout(fly_kite_layout)
                life_layout.addWidget(fly_kite_card)  # 嵌入天气详情布局
                # 化妆卡片
                makeup_card = SimpleCardWidget()
                makeup_layout = QVBoxLayout()
                makeup_layout.addWidget(SubtitleLabel("化妆"))
                makeup_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.makeup_title_1 = BodyLabel("保湿")
                makeup_layout.addWidget(self.makeup_title_1)
                self.makeup_text_1 = BodyLabel("暂缺")
                makeup_layout.addWidget(self.makeup_text_1)
                makeup_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                makeup_card.setLayout(makeup_layout)
                life_layout.addWidget(makeup_card)  # 嵌入天气详情布局
                # 心情卡片
                mood_card = SimpleCardWidget()
                mood_layout = QVBoxLayout()
                mood_layout.addWidget(SubtitleLabel("心情"))
                mood_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.mood_title_1 = BodyLabel("差")
                mood_layout.addWidget(self.mood_title_1)
                self.mood_text_1 = BodyLabel("暂缺")
                mood_layout.addWidget(self.mood_text_1)
                mood_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                mood_card.setLayout(mood_layout)
                life_layout.addWidget(mood_card)  # 嵌入天气详情布局
                # 晨练卡片
                morning_exercise_card = SimpleCardWidget()
                morning_exercise_layout = QVBoxLayout()
                morning_exercise_layout.addWidget(SubtitleLabel("晨练"))
                morning_exercise_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.morning_exercise_title_1 = BodyLabel("不宜")
                morning_exercise_layout.addWidget(self.morning_exercise_title_1)
                self.morning_exercise_text_1 = BodyLabel("暂缺")
                morning_exercise_layout.addWidget(self.morning_exercise_text_1)
                morning_exercise_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                morning_exercise_card.setLayout(morning_exercise_layout)
                life_layout.addWidget(morning_exercise_card)  # 嵌入天气详情布局
                # 路况卡片
                road_conditions_card = SimpleCardWidget()
                road_conditions_layout = QVBoxLayout()
                road_conditions_layout.addWidget(SubtitleLabel("路况"))
                road_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.road_conditions_title_1 = BodyLabel("潮湿")
                road_conditions_layout.addWidget(self.road_conditions_title_1)
                self.road_conditions_text_1 = BodyLabel("暂缺")
                road_conditions_layout.addWidget(self.road_conditions_text_1)
                road_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                road_conditions_card.setLayout(road_conditions_layout)
                life_layout.addWidget(road_conditions_card)  # 嵌入天气详情布局
                # 购物卡片
                shopping_card = SimpleCardWidget()
                shopping_layout = QVBoxLayout()
                shopping_layout.addWidget(SubtitleLabel("购物"))
                shopping_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.shopping_title_1 = BodyLabel("较适宜")
                shopping_layout.addWidget(self.shopping_title_1)
                self.shopping_text_1 = BodyLabel("暂缺")
                shopping_layout.addWidget(self.shopping_text_1)
                shopping_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                shopping_card.setLayout(shopping_layout)
                life_layout.addWidget(shopping_card)  # 嵌入天气详情布局
                # 运动卡片
                movement_card = SimpleCardWidget()
                movement_layout = QVBoxLayout()
                movement_layout.addWidget(SubtitleLabel("运动"))
                movement_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.movement_title_1 = BodyLabel("较不宜")
                movement_layout.addWidget(self.movement_title_1)
                self.movement_text_1 = BodyLabel("暂缺")
                movement_layout.addWidget(self.movement_text_1)
                movement_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                movement_card.setLayout(movement_layout)
                life_layout.addWidget(movement_card)  # 嵌入天气详情布局
                # 防晒卡片
                sun_protection_card = SimpleCardWidget()
                sun_protection_layout = QVBoxLayout()
                sun_protection_layout.addWidget(SubtitleLabel("防晒"))
                sun_protection_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.sun_protection_title_1 = BodyLabel("弱")
                sun_protection_layout.addWidget(self.sun_protection_title_1)
                self.sun_protection_text_1 = BodyLabel("暂缺")
                sun_protection_layout.addWidget(self.sun_protection_text_1)
                sun_protection_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                sun_protection_card.setLayout(sun_protection_layout)
                life_layout.addWidget(sun_protection_card)  # 嵌入天气详情布局
                # 交通卡片
                transportation_card = SimpleCardWidget()
                transportation_layout = QVBoxLayout()
                transportation_layout.addWidget(SubtitleLabel("交通"))
                transportation_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.transportation_title_1 = BodyLabel("较好")
                transportation_layout.addWidget(self.transportation_title_1)
                self.transportation_text_1 = BodyLabel("暂缺")
                transportation_layout.addWidget(self.transportation_text_1)
                transportation_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                transportation_card.setLayout(transportation_layout)
                life_layout.addWidget(transportation_card)  # 嵌入天气详情布局
                # 雨伞卡片
                umbrella_card = SimpleCardWidget()
                umbrella_layout = QVBoxLayout()
                umbrella_layout.addWidget(SubtitleLabel("雨伞"))
                umbrella_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.umbrella_title_1 = BodyLabel("带伞")
                umbrella_layout.addWidget(self.umbrella_title_1)
                self.umbrella_text_1 = BodyLabel("暂缺")
                umbrella_layout.addWidget(self.umbrella_text_1)
                umbrella_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                umbrella_card.setLayout(umbrella_layout)
                life_layout.addWidget(umbrella_card)  # 嵌入天气详情布局
                # 紫外线卡片
                uv_card = SimpleCardWidget()
                uv_layout = QVBoxLayout()
                uv_layout.addWidget(SubtitleLabel("紫外线"))
                uv_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.uv_title_1 = BodyLabel("最弱")
                uv_layout.addWidget(self.uv_title_1)
                self.uv_text_1 = BodyLabel("暂缺")
                uv_layout.addWidget(self.uv_text_1)
                uv_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                uv_card.setLayout(uv_layout)
                life_layout.addWidget(uv_card)  # 嵌入天气详情布局
                self.life_stacked_widget.addWidget(life_widget)  # 嵌入天气详情布局

            # 第二天
            def day_2():
                # 第一天
                life_widget = QWidget()
                life_layout = QVBoxLayout()
                life_widget.setLayout(life_layout)
                # 空调开启卡片
                air_conditioning_card = SimpleCardWidget()
                air_conditioning_layout = QVBoxLayout()  # 空调开启布局
                air_conditioning_layout.addWidget(SubtitleLabel("空调开启"))
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_conditioning_title_2 = BodyLabel("较少开启")
                air_conditioning_layout.addWidget(self.air_conditioning_title_2)
                self.air_conditioning_text_2 = BodyLabel("暂缺")
                air_conditioning_layout.addWidget(self.air_conditioning_text_2)
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                air_conditioning_card.setLayout(air_conditioning_layout)
                life_layout.addWidget(air_conditioning_card)  # 嵌入天气详情布局
                # 空气污染扩散条件卡片
                air_pollution_diffusion_conditions_card = SimpleCardWidget()
                air_pollution_diffusion_conditions_layout = QVBoxLayout()
                air_pollution_diffusion_conditions_layout.addWidget(SubtitleLabel("空气污染扩散条件"))
                air_pollution_diffusion_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_pollution_diffusion_conditions_title_2 = BodyLabel("中")
                air_pollution_diffusion_conditions_layout.addWidget(self.air_pollution_diffusion_conditions_title_2)
                self.air_pollution_diffusion_conditions_text_2 = BodyLabel("暂缺")
                air_pollution_diffusion_conditions_layout.addWidget(self.air_pollution_diffusion_conditions_text_2)
                air_pollution_diffusion_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                air_pollution_diffusion_conditions_card.setLayout(air_pollution_diffusion_conditions_layout)
                life_layout.addWidget(air_pollution_diffusion_conditions_card)  # 嵌入天气详情布局
                # 晾晒卡片
                dry_card = SimpleCardWidget()
                dry_layout = QVBoxLayout()
                dry_layout.addWidget(SubtitleLabel("晾晒"))
                dry_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.dry_title_2 = BodyLabel("基本适宜")
                dry_layout.addWidget(self.dry_title_2)
                self.dry_text_2 = BodyLabel("暂缺")
                dry_layout.addWidget(self.dry_text_2)
                dry_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                dry_card.setLayout(dry_layout)
                life_layout.addWidget(dry_card)  # 嵌入天气详情布局
                # 过敏卡片
                allergies_card = SimpleCardWidget()
                allergies_layout = QVBoxLayout()
                allergies_layout.addWidget(SubtitleLabel("过敏"))
                allergies_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.allergies_title_2 = BodyLabel("极不易发")
                allergies_layout.addWidget(self.allergies_title_2)
                self.allergies_text_2 = BodyLabel("暂缺")
                allergies_layout.addWidget(self.allergies_text_2)
                allergies_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                allergies_card.setLayout(allergies_layout)
                life_layout.addWidget(allergies_card)  # 嵌入天气详情布局
                # 啤酒卡片
                beer_card = SimpleCardWidget()
                beer_layout = QVBoxLayout()
                beer_layout.addWidget(SubtitleLabel("啤酒"))
                beer_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.beer_title_2 = BodyLabel("较不适宜")
                beer_layout.addWidget(self.beer_title_2)
                self.beer_text_2 = BodyLabel("暂缺")
                beer_layout.addWidget(self.beer_text_2)
                beer_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                beer_card.setLayout(beer_layout)
                life_layout.addWidget(beer_card)  # 嵌入天气详情布局
                # 划船卡片
                boating_card = SimpleCardWidget()
                boating_layout = QVBoxLayout()
                boating_layout.addWidget(SubtitleLabel("划船"))
                boating_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.boating_title_2 = BodyLabel("较适宜")
                boating_layout.addWidget(self.boating_title_2)
                self.boating_text_2 = BodyLabel("暂缺")
                boating_layout.addWidget(self.boating_text_2)
                boating_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                boating_card.setLayout(boating_layout)
                life_layout.addWidget(boating_card)  # 嵌入天气详情布局
                # 洗车卡片
                car_wash_card = SimpleCardWidget()
                car_wash_layout = QVBoxLayout()
                car_wash_layout.addWidget(SubtitleLabel("洗车"))
                car_wash_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.car_wash_title_2 = BodyLabel("较适宜")
                car_wash_layout.addWidget(self.car_wash_title_2)
                self.car_wash_text_2 = BodyLabel("暂缺")
                car_wash_layout.addWidget(self.car_wash_text_2)
                car_wash_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                car_wash_card.setLayout(car_wash_layout)
                life_layout.addWidget(car_wash_card)  # 嵌入天气详情布局
                # 舒适度卡片
                comfort_card = SimpleCardWidget()
                comfort_layout = QVBoxLayout()
                comfort_layout.addWidget(SubtitleLabel("舒适度"))
                comfort_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.comfort_title_2 = BodyLabel("较舒适")
                comfort_layout.addWidget(self.comfort_title_2)
                self.comfort_text_2 = BodyLabel("暂缺")
                comfort_layout.addWidget(self.comfort_text_2)
                comfort_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                comfort_card.setLayout(comfort_layout)
                life_layout.addWidget(comfort_card)  # 嵌入天气详情布局
                # 穿衣卡片
                dressing_card = SimpleCardWidget()
                dressing_layout = QVBoxLayout()
                dressing_layout.addWidget(SubtitleLabel("穿衣"))
                dressing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.dressing_title_2 = BodyLabel("较冷")
                dressing_layout.addWidget(self.dressing_title_2)
                self.dressing_text_2 = BodyLabel("暂缺")
                dressing_layout.addWidget(self.dressing_text_2)
                dressing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                dressing_card.setLayout(dressing_layout)
                life_layout.addWidget(dressing_card)  # 嵌入天气详情布局
                # 钓鱼卡片
                fishing_card = SimpleCardWidget()
                fishing_layout = QVBoxLayout()
                fishing_layout.addWidget(SubtitleLabel("钓鱼"))
                fishing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.fishing_title_2 = BodyLabel("较适宜")
                fishing_layout.addWidget(self.fishing_title_2)
                self.fishing_text_2 = BodyLabel("暂缺")
                fishing_layout.addWidget(self.fishing_text_2)
                fishing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                fishing_card.setLayout(fishing_layout)
                life_layout.addWidget(fishing_card)  # 嵌入天气详情布局
                # 感冒卡片
                cold_card = SimpleCardWidget()
                cold_layout = QVBoxLayout()
                cold_layout.addWidget(SubtitleLabel("感冒"))
                cold_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.cold_title_2 = BodyLabel("较易发")
                cold_layout.addWidget(self.cold_title_2)
                self.cold_text_2 = BodyLabel("暂缺")
                cold_layout.addWidget(self.cold_text_2)
                cold_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                cold_card.setLayout(cold_layout)
                life_layout.addWidget(cold_card)  # 嵌入天气详情布局
                # 放风筝卡片
                fly_kite_card = SimpleCardWidget()
                fly_kite_layout = QVBoxLayout()
                fly_kite_layout.addWidget(SubtitleLabel("放风筝"))
                fly_kite_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.fly_kite_title_2 = BodyLabel("较适宜")
                fly_kite_layout.addWidget(self.fly_kite_title_2)
                self.fly_kite_text_2 = BodyLabel("暂缺")
                fly_kite_layout.addWidget(self.fly_kite_text_2)
                fly_kite_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                fly_kite_card.setLayout(fly_kite_layout)
                life_layout.addWidget(fly_kite_card)  # 嵌入天气详情布局
                # 化妆卡片
                makeup_card = SimpleCardWidget()
                makeup_layout = QVBoxLayout()
                makeup_layout.addWidget(SubtitleLabel("化妆"))
                makeup_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.makeup_title_2 = BodyLabel("保湿防晒")
                makeup_layout.addWidget(self.makeup_title_2)
                self.makeup_text_2 = BodyLabel("暂缺")
                makeup_layout.addWidget(self.makeup_text_2)
                makeup_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                makeup_card.setLayout(makeup_layout)
                life_layout.addWidget(makeup_card)  # 嵌入天气详情布局
                # 心情卡片
                mood_card = SimpleCardWidget()
                mood_layout = QVBoxLayout()
                mood_layout.addWidget(SubtitleLabel("心情"))
                mood_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.mood_title_2 = BodyLabel("好")
                mood_layout.addWidget(self.mood_title_2)
                self.mood_text_2 = BodyLabel("暂缺")
                mood_layout.addWidget(self.mood_text_2)
                mood_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                mood_card.setLayout(mood_layout)
                life_layout.addWidget(mood_card)  # 嵌入天气详情布局
                # 晨练卡片
                morning_exercise_card = SimpleCardWidget()
                morning_exercise_layout = QVBoxLayout()
                morning_exercise_layout.addWidget(SubtitleLabel("晨练"))
                morning_exercise_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.morning_exercise_title_2 = BodyLabel("不宜")
                morning_exercise_layout.addWidget(self.morning_exercise_title_2)
                self.morning_exercise_text_2 = BodyLabel("暂缺")
                morning_exercise_layout.addWidget(self.morning_exercise_text_2)
                morning_exercise_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                morning_exercise_card.setLayout(morning_exercise_layout)
                life_layout.addWidget(morning_exercise_card)  # 嵌入天气详情布局
                # 路况卡片
                road_conditions_card = SimpleCardWidget()
                road_conditions_layout = QVBoxLayout()
                road_conditions_layout.addWidget(SubtitleLabel("路况"))
                road_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.road_conditions_title_2 = BodyLabel("干燥")
                road_conditions_layout.addWidget(self.road_conditions_title_2)
                self.road_conditions_text_2 = BodyLabel("暂缺")
                road_conditions_layout.addWidget(self.road_conditions_text_2)
                road_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                road_conditions_card.setLayout(road_conditions_layout)
                life_layout.addWidget(road_conditions_card)  # 嵌入天气详情布局
                # 购物卡片
                shopping_card = SimpleCardWidget()
                shopping_layout = QVBoxLayout()
                shopping_layout.addWidget(SubtitleLabel("购物"))
                shopping_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.shopping_title_2 = BodyLabel("适宜")
                shopping_layout.addWidget(self.shopping_title_2)
                self.shopping_text_2 = BodyLabel("暂缺")
                shopping_layout.addWidget(self.shopping_text_2)
                shopping_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                shopping_card.setLayout(shopping_layout)
                life_layout.addWidget(shopping_card)  # 嵌入天气详情布局
                # 运动卡片
                movement_card = SimpleCardWidget()
                movement_layout = QVBoxLayout()
                movement_layout.addWidget(SubtitleLabel("运动"))
                movement_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.movement_title_2 = BodyLabel("较适宜")
                movement_layout.addWidget(self.movement_title_2)
                self.movement_text_2 = BodyLabel("暂缺")
                movement_layout.addWidget(self.movement_text_2)
                movement_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                movement_card.setLayout(movement_layout)
                life_layout.addWidget(movement_card)  # 嵌入天气详情布局
                # 防晒卡片
                sun_protection_card = SimpleCardWidget()
                sun_protection_layout = QVBoxLayout()
                sun_protection_layout.addWidget(SubtitleLabel("防晒"))
                sun_protection_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.sun_protection_title_2 = BodyLabel("中等")
                sun_protection_layout.addWidget(self.sun_protection_title_2)
                self.sun_protection_text_2 = BodyLabel("暂缺")
                sun_protection_layout.addWidget(self.sun_protection_text_2)
                sun_protection_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                sun_protection_card.setLayout(sun_protection_layout)
                life_layout.addWidget(sun_protection_card)  # 嵌入天气详情布局
                # 交通卡片
                transportation_card = SimpleCardWidget()
                transportation_layout = QVBoxLayout()
                transportation_layout.addWidget(SubtitleLabel("交通"))
                transportation_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.transportation_title_2 = BodyLabel("良好")
                transportation_layout.addWidget(self.transportation_title_2)
                self.transportation_text_2 = BodyLabel("暂缺")
                transportation_layout.addWidget(self.transportation_text_2)
                transportation_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                transportation_card.setLayout(transportation_layout)
                life_layout.addWidget(transportation_card)  # 嵌入天气详情布局
                # 雨伞卡片
                umbrella_card = SimpleCardWidget()
                umbrella_layout = QVBoxLayout()
                umbrella_layout.addWidget(SubtitleLabel("雨伞"))
                umbrella_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.umbrella_title_2 = BodyLabel("不带伞")
                umbrella_layout.addWidget(self.umbrella_title_2)
                self.umbrella_text_2 = BodyLabel("暂缺")
                umbrella_layout.addWidget(self.umbrella_text_2)
                umbrella_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                umbrella_card.setLayout(umbrella_layout)
                life_layout.addWidget(umbrella_card)  # 嵌入天气详情布局
                # 紫外线卡片
                uv_card = SimpleCardWidget()
                uv_layout = QVBoxLayout()
                uv_layout.addWidget(SubtitleLabel("紫外线"))
                uv_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.uv_title_2 = BodyLabel("中等")
                uv_layout.addWidget(self.uv_title_2)
                self.uv_text_2 = BodyLabel("暂缺")
                uv_layout.addWidget(self.uv_text_2)
                uv_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                uv_card.setLayout(uv_layout)
                life_layout.addWidget(uv_card)  # 嵌入天气详情布局
                self.life_stacked_widget.addWidget(life_widget)  # 嵌入天气详情布局

            # 第三天
            def day_3():
                # 第一天
                life_widget = QWidget()
                life_layout = QVBoxLayout()
                life_widget.setLayout(life_layout)
                # 空调开启卡片
                air_conditioning_card = SimpleCardWidget()
                air_conditioning_layout = QVBoxLayout()  # 空调开启布局
                air_conditioning_layout.addWidget(SubtitleLabel("空调开启"))
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_conditioning_title_3 = BodyLabel("开启制暖空调")
                air_conditioning_layout.addWidget(self.air_conditioning_title_3)
                self.air_conditioning_text_3 = BodyLabel("暂缺")
                air_conditioning_layout.addWidget(self.air_conditioning_text_3)
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                air_conditioning_card.setLayout(air_conditioning_layout)
                life_layout.addWidget(air_conditioning_card)  # 嵌入天气详情布局
                # 空气污染扩散条件卡片
                air_pollution_diffusion_conditions_card = SimpleCardWidget()
                air_pollution_diffusion_conditions_layout = QVBoxLayout()
                air_pollution_diffusion_conditions_layout.addWidget(SubtitleLabel("空气污染扩散条件"))
                air_pollution_diffusion_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_pollution_diffusion_conditions_title_3 = BodyLabel("中")
                air_pollution_diffusion_conditions_layout.addWidget(self.air_pollution_diffusion_conditions_title_3)
                self.air_pollution_diffusion_conditions_text_3 = BodyLabel("暂缺")
                air_pollution_diffusion_conditions_layout.addWidget(self.air_pollution_diffusion_conditions_text_3)
                air_pollution_diffusion_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                air_pollution_diffusion_conditions_card.setLayout(air_pollution_diffusion_conditions_layout)
                life_layout.addWidget(air_pollution_diffusion_conditions_card)  # 嵌入天气详情布局
                # 晾晒卡片
                dry_card = SimpleCardWidget()
                dry_layout = QVBoxLayout()
                dry_layout.addWidget(SubtitleLabel("晾晒"))
                dry_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.dry_title_3 = BodyLabel("基本适宜")
                dry_layout.addWidget(self.dry_title_3)
                self.dry_text_3 = BodyLabel("暂缺")
                dry_layout.addWidget(self.dry_text_3)
                dry_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                dry_card.setLayout(dry_layout)
                life_layout.addWidget(dry_card)  # 嵌入天气详情布局
                # 过敏卡片
                allergies_card = SimpleCardWidget()
                allergies_layout = QVBoxLayout()
                allergies_layout.addWidget(SubtitleLabel("过敏"))
                allergies_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.allergies_title_3 = BodyLabel("极不易发")
                allergies_layout.addWidget(self.allergies_title_3)
                self.allergies_text_3 = BodyLabel("暂缺")
                allergies_layout.addWidget(self.allergies_text_3)
                allergies_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                allergies_card.setLayout(allergies_layout)
                life_layout.addWidget(allergies_card)  # 嵌入天气详情布局
                # 啤酒卡片
                beer_card = SimpleCardWidget()
                beer_layout = QVBoxLayout()
                beer_layout.addWidget(SubtitleLabel("啤酒"))
                beer_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.beer_title_3 = BodyLabel("不适宜")
                beer_layout.addWidget(self.beer_title_3)
                self.beer_text_3 = BodyLabel("暂缺")
                beer_layout.addWidget(self.beer_text_3)
                beer_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                beer_card.setLayout(beer_layout)
                life_layout.addWidget(beer_card)  # 嵌入天气详情布局
                # 划船卡片
                boating_card = SimpleCardWidget()
                boating_layout = QVBoxLayout()
                boating_layout.addWidget(SubtitleLabel("划船"))
                boating_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.boating_title_3 = BodyLabel("不适宜")
                boating_layout.addWidget(self.boating_title_3)
                self.boating_text_3 = BodyLabel("暂缺")
                boating_layout.addWidget(self.boating_text_3)
                boating_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                boating_card.setLayout(boating_layout)
                life_layout.addWidget(boating_card)  # 嵌入天气详情布局
                # 洗车卡片
                car_wash_card = SimpleCardWidget()
                car_wash_layout = QVBoxLayout()
                car_wash_layout.addWidget(SubtitleLabel("洗车"))
                car_wash_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.car_wash_title_3 = BodyLabel("较适宜")
                car_wash_layout.addWidget(self.car_wash_title_3)
                self.car_wash_text_3 = BodyLabel("暂缺")
                car_wash_layout.addWidget(self.car_wash_text_3)
                car_wash_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                car_wash_card.setLayout(car_wash_layout)
                life_layout.addWidget(car_wash_card)  # 嵌入天气详情布局
                # 舒适度卡片
                comfort_card = SimpleCardWidget()
                comfort_layout = QVBoxLayout()
                comfort_layout.addWidget(SubtitleLabel("舒适度"))
                comfort_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.comfort_title_3 = BodyLabel("较不舒适")
                comfort_layout.addWidget(self.comfort_title_3)
                self.comfort_text_3 = BodyLabel("暂缺")
                comfort_layout.addWidget(self.comfort_text_3)
                comfort_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                comfort_card.setLayout(comfort_layout)
                life_layout.addWidget(comfort_card)  # 嵌入天气详情布局
                # 穿衣卡片
                dressing_card = SimpleCardWidget()
                dressing_layout = QVBoxLayout()
                dressing_layout.addWidget(SubtitleLabel("穿衣"))
                dressing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.dressing_title_3 = BodyLabel("冷")
                dressing_layout.addWidget(self.dressing_title_3)
                self.dressing_text_3 = BodyLabel("暂缺")
                dressing_layout.addWidget(self.dressing_text_3)
                dressing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                dressing_card.setLayout(dressing_layout)
                life_layout.addWidget(dressing_card)  # 嵌入天气详情布局
                # 钓鱼卡片
                fishing_card = SimpleCardWidget()
                fishing_layout = QVBoxLayout()
                fishing_layout.addWidget(SubtitleLabel("钓鱼"))
                fishing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.fishing_title_3 = BodyLabel("不宜")
                fishing_layout.addWidget(self.fishing_title_3)
                self.fishing_text_3 = BodyLabel("暂缺")
                fishing_layout.addWidget(self.fishing_text_3)
                fishing_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                fishing_card.setLayout(fishing_layout)
                life_layout.addWidget(fishing_card)  # 嵌入天气详情布局
                # 感冒卡片
                cold_card = SimpleCardWidget()
                cold_layout = QVBoxLayout()
                cold_layout.addWidget(SubtitleLabel("感冒"))
                cold_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.cold_title_3 = BodyLabel("易发")
                cold_layout.addWidget(self.cold_title_3)
                self.cold_text_3 = BodyLabel("暂缺")
                cold_layout.addWidget(self.cold_text_3)
                cold_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                cold_card.setLayout(cold_layout)
                life_layout.addWidget(cold_card)  # 嵌入天气详情布局
                # 放风筝卡片
                fly_kite_card = SimpleCardWidget()
                fly_kite_layout = QVBoxLayout()
                fly_kite_layout.addWidget(SubtitleLabel("放风筝"))
                fly_kite_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.fly_kite_title_3 = BodyLabel("不宜")
                fly_kite_layout.addWidget(self.fly_kite_title_3)
                self.fly_kite_text_3 = BodyLabel("暂缺")
                fly_kite_layout.addWidget(self.fly_kite_text_3)
                fly_kite_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                fly_kite_card.setLayout(fly_kite_layout)
                life_layout.addWidget(fly_kite_card)  # 嵌入天气详情布局
                # 化妆卡片
                makeup_card = SimpleCardWidget()
                makeup_layout = QVBoxLayout()
                makeup_layout.addWidget(SubtitleLabel("化妆"))
                makeup_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.makeup_title_3 = BodyLabel("保湿")
                makeup_layout.addWidget(self.makeup_title_3)
                self.makeup_text_3 = BodyLabel("暂缺")
                makeup_layout.addWidget(self.makeup_text_3)
                makeup_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                makeup_card.setLayout(makeup_layout)
                life_layout.addWidget(makeup_card)  # 嵌入天气详情布局
                # 心情卡片
                mood_card = SimpleCardWidget()
                mood_layout = QVBoxLayout()
                mood_layout.addWidget(SubtitleLabel("心情"))
                mood_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.mood_title_3 = BodyLabel("较好")
                mood_layout.addWidget(self.mood_title_3)
                self.mood_text_3 = BodyLabel("暂缺")
                mood_layout.addWidget(self.mood_text_3)
                mood_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                mood_card.setLayout(mood_layout)
                life_layout.addWidget(mood_card)  # 嵌入天气详情布局
                # 晨练卡片
                morning_exercise_card = SimpleCardWidget()
                morning_exercise_layout = QVBoxLayout()
                morning_exercise_layout.addWidget(SubtitleLabel("晨练"))
                morning_exercise_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.morning_exercise_title_3 = BodyLabel("不宜")
                morning_exercise_layout.addWidget(self.morning_exercise_title_3)
                self.morning_exercise_text_3 = BodyLabel("暂缺")
                morning_exercise_layout.addWidget(self.morning_exercise_text_3)
                morning_exercise_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                morning_exercise_card.setLayout(morning_exercise_layout)
                life_layout.addWidget(morning_exercise_card)  # 嵌入天气详情布局
                # 路况卡片
                road_conditions_card = SimpleCardWidget()
                road_conditions_layout = QVBoxLayout()
                road_conditions_layout.addWidget(SubtitleLabel("路况"))
                road_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.road_conditions_title_3 = BodyLabel("干燥")
                road_conditions_layout.addWidget(self.road_conditions_title_3)
                self.road_conditions_text_3 = BodyLabel("暂缺")
                road_conditions_layout.addWidget(self.road_conditions_text_3)
                road_conditions_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                road_conditions_card.setLayout(road_conditions_layout)
                life_layout.addWidget(road_conditions_card)  # 嵌入天气详情布局
                # 购物卡片
                shopping_card = SimpleCardWidget()
                shopping_layout = QVBoxLayout()
                shopping_layout.addWidget(SubtitleLabel("购物"))
                shopping_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.shopping_title_3 = BodyLabel("较适宜")
                shopping_layout.addWidget(self.shopping_title_3)
                self.shopping_text_3 = BodyLabel("暂缺")
                shopping_layout.addWidget(self.shopping_text_3)
                shopping_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                shopping_card.setLayout(shopping_layout)
                life_layout.addWidget(shopping_card)  # 嵌入天气详情布局
                # 运动卡片
                movement_card = SimpleCardWidget()
                movement_layout = QVBoxLayout()
                movement_layout.addWidget(SubtitleLabel("运动"))
                movement_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.movement_title_3 = BodyLabel("较不宜")
                movement_layout.addWidget(self.movement_title_3)
                self.movement_text_3 = BodyLabel("暂缺")
                movement_layout.addWidget(self.movement_text_3)
                movement_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                movement_card.setLayout(movement_layout)
                life_layout.addWidget(movement_card)  # 嵌入天气详情布局
                # 防晒卡片
                sun_protection_card = SimpleCardWidget()
                sun_protection_layout = QVBoxLayout()
                sun_protection_layout.addWidget(SubtitleLabel("防晒"))
                sun_protection_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.sun_protection_title_3 = BodyLabel("较弱")
                sun_protection_layout.addWidget(self.sun_protection_title_3)
                self.sun_protection_text_3 = BodyLabel("暂缺")
                sun_protection_layout.addWidget(self.sun_protection_text_3)
                sun_protection_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                sun_protection_card.setLayout(sun_protection_layout)
                life_layout.addWidget(sun_protection_card)  # 嵌入天气详情布局
                # 交通卡片
                transportation_card = SimpleCardWidget()
                transportation_layout = QVBoxLayout()
                transportation_layout.addWidget(SubtitleLabel("交通"))
                transportation_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.transportation_title_3 = BodyLabel("良好")
                transportation_layout.addWidget(self.transportation_title_3)
                self.transportation_text_3 = BodyLabel("暂缺")
                transportation_layout.addWidget(self.transportation_text_3)
                transportation_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                transportation_card.setLayout(transportation_layout)
                life_layout.addWidget(transportation_card)  # 嵌入天气详情布局
                # 雨伞卡片
                umbrella_card = SimpleCardWidget()
                umbrella_layout = QVBoxLayout()
                umbrella_layout.addWidget(SubtitleLabel("雨伞"))
                umbrella_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.umbrella_title_3 = BodyLabel("不带伞")
                umbrella_layout.addWidget(self.umbrella_title_3)
                self.umbrella_text_3 = BodyLabel("暂缺")
                umbrella_layout.addWidget(self.umbrella_text_3)
                umbrella_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                umbrella_card.setLayout(umbrella_layout)
                life_layout.addWidget(umbrella_card)  # 嵌入天气详情布局
                # 紫外线卡片
                uv_card = SimpleCardWidget()
                uv_layout = QVBoxLayout()
                uv_layout.addWidget(SubtitleLabel("紫外线"))
                uv_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.uv_title_3 = BodyLabel("弱")
                uv_layout.addWidget(self.uv_title_3)
                self.uv_text_3 = BodyLabel("暂缺")
                uv_layout.addWidget(self.uv_text_3)
                uv_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                uv_card.setLayout(uv_layout)
                life_layout.addWidget(uv_card)  # 嵌入天气详情布局
                self.life_stacked_widget.addWidget(life_widget)  # 嵌入天气详情布局

            # 生活指数卡片
            weather_life_card = SimpleCardWidget()
            weather_life_card.setFixedHeight(3000)
            life_layout = QVBoxLayout()  # 详情布局
            weather_life_card.setLayout(life_layout)
            life_layout.addWidget(SubtitleLabel("天气指数"))  # 指数文本
            self.life_pivot = Pivot()
            self.life_pivot.setFixedWidth(100)
            self.life_pivot.addItem(routeKey="today", text="今天",onClick=lambda: self.life_stacked_widget.setCurrentIndex(0))
            self.life_pivot.addItem(routeKey="tomorrow", text="明天",onClick=lambda: self.life_stacked_widget.setCurrentIndex(1))
            self.life_pivot.addItem(routeKey="dayaftertomorrow", text="后天",onClick=lambda: self.life_stacked_widget.setCurrentIndex(2))
            self.life_pivot.setCurrentItem("today")  # 默认页
            life_layout.addWidget(self.life_pivot)  # 顶部导航栏
            # 生活指数堆叠窗口
            self.life_stacked_widget = PopUpAniStackedWidget()

            # 第一天
            day_1()
            # 第二天
            day_2()
            # 第三天
            day_3()

            life_layout.addWidget(self.life_stacked_widget)
            self.weather_view_layout.addWidget(weather_life_card)

        # 嵌入垂直布局
        self.weather_vlayout = QVBoxLayout(self.Weather)

        # 嵌入滚动画布
        self.weather_scrollArea = SingleDirectionScrollArea(orient=Qt.Vertical)
        self.weather_scrollArea.setWidgetResizable(True) # 内部控件可调整大小
        self.weather_scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.weather_scrollArea.setStyleSheet("QScrollArea{background: transparent; border: none}") # 滚动区域透明

        # 设置视图
        weather_view = QWidget()
        weather_view.setStyleSheet("QWidget{background: transparent}") # 视图透明
        self.weather_view_layout = QVBoxLayout(weather_view) #视图布局
        self.weather_view_layout.setSpacing(5) # 设置间距

        # 天气实况卡片
        weather_today_card()
        # 未来3天天气预报卡片
        weather_future_card()
        # 天气详情堆叠卡片
        weather_details_stacked_card()
        # 生活指数堆叠卡片
        weather_life_stacked_card()

        # 说明文本
        self.weather_view_layout.addWidget(CaptionLabel("*元境平台天气数据由 心知天气 提供*"),alignment=Qt.AlignHCenter)
        # 底部弹簧
        self.weather_view_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))

        # 滚动画布嵌入视图
        self.weather_scrollArea.setWidget(weather_view)
        # 嵌入滚动画布
        self.weather_vlayout.addWidget(self.weather_scrollArea)

    # 初始化库
    def init_library(self):
        # 嵌入垂直布局
        self.library_vlayout = QVBoxLayout(self.Library)

        # 嵌入滚动画布
        self.library_scrollArea = SingleDirectionScrollArea(orient=Qt.Vertical)
        self.library_scrollArea.setWidgetResizable(True) # 内部控件可调整大小
        self.library_scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.library_scrollArea.setStyleSheet("QScrollArea{background: transparent; border: none}") # 滚动区域透明

        # 设置视图
        library_view = QWidget()
        library_view.setStyleSheet("QWidget{background: transparent}") # 视图透明
        self.library_view_layout = FlowLayout(library_view,needAni=True) #视图布局
        self.library_view_layout.setAnimation(250, QEasingCurve.OutQuad)
        self.library_view_layout.setSpacing(5) # 设置间距
        self.library_view_layout.setContentsMargins(0, 0, 0, 0)

        for i in range(40):
            # 卡片
            card = SimpleCardWidget()
            layout = QVBoxLayout()
            layout.setContentsMargins(10, 20, 10, 10)
            card.setLayout(layout)
            ico = IconWidget() # 图标画布
            ico.setIcon(FluentIcon.APPLICATION)
            ico.setFixedSize(64, 64)
            layout.addWidget(ico,alignment=Qt.AlignHCenter)
            text = SubtitleLabel("应用程序") # 程序标题
            layout.addWidget(text,alignment=Qt.AlignHCenter)
            button_layout = QHBoxLayout() # 按钮布局
            button_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            runButton = TransparentToolButton(FluentIcon.PLAY) # 运行按钮
            runButton.setToolTip("运行")
            runButton.clicked.connect(lambda _, btn=runButton: self.run_app(btn))
            button_layout.addWidget(runButton)
            moreButton = TransparentToolButton(FluentIcon.MORE) # 更多按钮
            moreButton.clicked.connect(lambda _, btn=moreButton: self.program_showMenu(btn))
            button_layout.addWidget(moreButton)
            button_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
            layout.addLayout(button_layout)
            self.library_view_layout.addWidget(card)

        # 滚动画布嵌入视图
        self.library_scrollArea.setWidget(library_view)
        # 嵌入滚动画布
        self.library_vlayout.addWidget(self.library_scrollArea)

    # 程序菜单
    def program_showMenu(self,btn):
        # 创建菜单
        menu = RoundMenu(parent=self)
        #version_action.triggered.connect(self.onVersion)
        #uninstall_action.triggered.connect(self.onUninstall)
        version_action = Action(FluentIcon.INFO, "详情", self)
        menu.addAction(version_action)
        uninstall_action = Action(FluentIcon.DELETE, "卸载", self)
        menu.addSeparator()  # 添加分隔线（可选，图中无但常见）
        menu.addAction(uninstall_action)
        # 计算弹出位置（在按钮下方显示）
        pos = btn.mapToGlobal(btn.rect().bottomLeft())
        menu.exec(pos)

    # 初始化设置
    def init_setting(self):
        # 嵌入垂直布局
        self.setting_vlayout = QVBoxLayout(self.Setting)
        # 标题布局
        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(10, 10, 0, 0)
        title_layout.addWidget(TitleLabel("设置"))
        self.setting_vlayout.addLayout(title_layout)

        # 滚动画布
        self.setting_scrollArea = SingleDirectionScrollArea(orient=Qt.Vertical)  # 竖直方向
        self.setting_scrollArea.setWidgetResizable(True)  # 内部控件可调整大小
        self.setting_scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setting_scrollArea.setStyleSheet("QScrollArea{background: transparent; border: none}")  # 滚动区域透明

        # 设置视图
        self.setting_view = QWidget()
        self.setting_view.setStyleSheet("QWidget{background: transparent}")  # 视图透明
        self.setting_view_layout = QVBoxLayout(self.setting_view)  # 视图布局

        # 主题标题
        self.setting_view_layout.addWidget(BodyLabel("主题"))
        # 主题卡片
        card = LayoutComboBoxSettingCard(FluentIcon.PALETTE, "主题模式", "设置配色方案")
        card.addItems(["明亮", "黑暗", "自动"])
        #card.setCurrentText(self.twist_theme_map[JCP.get("config.json", ["setting", "theme_model"], "LIGHT")])  # 默认选中
        #ard.currentTextChanged.connect(self.update_theme_model)  # 等待初始化后绑定信号
        self.setting_view_layout.addWidget(card)
        # 云母卡片
        card = SimpleCardWidget()
        hBoxLayout = QHBoxLayout()  # 水平布局
        hBoxLayout.setContentsMargins(20, 10, 10, 10)
        hBoxLayout.setSpacing(15)
        iconWidget = IconWidget(FluentIcon.TRANSPARENT)  # 图标界面
        iconWidget.setFixedSize(24, 24)
        vBoxLayout = QVBoxLayout()  # 垂直布局
        vBoxLayout.setSpacing(0)
        vBoxLayout.addWidget(BodyLabel("云母效果"))  # 文字标签
        contentLabel = CaptionLabel("窗口和表面显示半透明")  # 字幕标签
        contentLabel.setTextColor("#606060", "#d2d2d2")
        vBoxLayout.addWidget(contentLabel)
        self.mica_effect_switch = SwitchButton()  # 强制刷新按钮
        #self.mica_effect_switch.setChecked(self.mica_effect)
        #self.mica_effect_switch.checkedChanged.connect(lambda key: self.update_mica_effect(key))
        self.mica_effect_switch.setFixedWidth(80)
        hBoxLayout.addWidget(iconWidget)  # 添加到布局
        hBoxLayout.addLayout(vBoxLayout)
        hBoxLayout.addWidget(self.mica_effect_switch)
        card.setLayout(hBoxLayout)  # 设置卡片布局
        card.setFixedHeight(70)
        self.setting_view_layout.addWidget(card)  # 添加卡片到滚动窗口

        # 间隔弹簧
        self.setting_view_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Fixed, QSizePolicy.Fixed))

        # 缩放标题
        self.setting_view_layout.addWidget(BodyLabel("缩放"))
        # 启用DPI缩放卡片
        card = LayoutSwitchButtonSettingCard(FluentIcon.ZOOM, "开启DPI缩放", "开启高DPI感知缩放")
        card.setChecked(True)
        card.setEnabled(False)
        self.setting_view_layout.addWidget(card)
        # 启用非整数缩放卡片
        card = LayoutSwitchButtonSettingCard(FluentIcon.ZOOM, "启用非整数缩放", "支持高DPI感知非整数缩放比")
        card.setChecked(True)
        card.setEnabled(False)
        self.setting_view_layout.addWidget(card)
        # 启用高DPI像素映射
        card = LayoutSwitchButtonSettingCard(FluentIcon.ZOOM, "启用高DPI像素映射", "启用高DPI图像资源自动适配")
        card.setChecked(True)
        card.setEnabled(False)
        self.setting_view_layout.addWidget(card)

        # 间隔弹簧
        self.setting_view_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Fixed, QSizePolicy.Fixed))

        # 修复标题
        self.setting_view_layout.addWidget(BodyLabel("紧急修复"))
        # 禁止创建原生控件同级窗口卡片
        card = LayoutSwitchButtonSettingCard(FluentIcon.VPN,"禁止创建原生控件同级窗口","紧急修复FluentWindow窗口拉伸与Dialog焦点统一")
        card.setChecked(True)
        card.setEnabled(False)
        self.setting_view_layout.addWidget(card)

        # 间隔弹簧
        self.setting_view_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Fixed, QSizePolicy.Fixed))

        # 关于标题
        self.setting_view_layout.addWidget(BodyLabel("关于"))
        # 关于卡片
        card = LayoutSettingCard(FluentIcon.INFO, "版本", f"Metaverse 4 {1}")
        self.setting_view_layout.addWidget(card)  # 添加卡片到滚动窗口
        # 工作室卡片
        card = LayoutSettingCard(FluentIcon.INFO, "工作室", "STD Studio")
        self.setting_view_layout.addWidget(card)  # 添加卡片到滚动窗口

        # 间隔弹簧
        self.setting_view_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Fixed, QSizePolicy.Fixed))

        # Github标题
        self.setting_view_layout.addWidget(BodyLabel("Github"))
        # Github卡片
        card = LayoutHyperlinkButtonSettingCard(FluentIcon.GITHUB, "仓库页", "前往Metaverse 4仓库页", "前往",
                                                UrlBuilder.GithubRepo(ContributorKey.H009, RepoKey.M4))
        self.setting_view_layout.addWidget(card)  # 添加卡片到滚动窗口
        card = LayoutHyperlinkButtonSettingCard(FluentIcon.GITHUB, "发布页", "前往Metaverse 4发布页", "前往",
                                                UrlBuilder.GithubRepoReleases(ContributorKey.H009, RepoKey.M4))
        self.setting_view_layout.addWidget(card)
        card = LayoutPrimaryButtonSettingCard(FluentIcon.GITHUB, "提交反馈", "通过提交反馈帮助改进Metaverse 4", "提交反馈")
        card.clickedChanged.connect(
            lambda: QDesktopServices.openUrl(QUrl(UrlBuilder.GithubRepoIssues(ContributorKey.H009, RepoKey.M4))))
        self.setting_view_layout.addWidget(card)
        card = LayoutPrimaryButtonSettingCard(FluentIcon.GITHUB, "检查更新", "检查是否有可用更新", "检查更新")
        #card.clickedChanged.connect(self.get_new_version)
        self.setting_view_layout.addWidget(card)
        card = LayoutSwitchButtonSettingCard(FluentIcon.GITHUB, "启动时检查更新", "启动程序时检查是否有可用更新")
        #card.setChecked(self.startup_check_update)
        #card.checkedChanged.connect(self.update_startup_check_update)
        self.setting_view_layout.addWidget(card)

        # 间隔弹簧
        self.setting_view_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Fixed, QSizePolicy.Fixed))

        # 配置标题
        self.setting_view_layout.addWidget(BodyLabel("配置"))
        # 自动保存卡片
        card = LayoutSwitchButtonSettingCard(FluentIcon.SETTING, "自动保存", "一段时间过后自动将池落盘")
        #card.setChecked(self.auto_save)
        self.setting_view_layout.addWidget(card)
        # 自动保存间隔卡片
        card = LayoutComboBoxSettingCard(FluentIcon.SETTING, "自动保存间隔", "自动将池落盘间隔时长")
        card.addItems(["30s", "1min", "5min", "10min", "30min", "1h"])
        #card.setCurrentText(self.auto_save_interval)
        #card.activated.connect(self.update_auto_save_interval)
        self.setting_view_layout.addWidget(card)
        # 强制退出卡片
        card = LayoutDangerButtonSettingCard(FluentIcon.SETTING, "强制退出", "放弃本次保存强制退出程序", "强制退出")
        #card.clickedChanged.connect(self.force_quit)
        self.setting_view_layout.addWidget(card)

        # 底部弹簧
        self.setting_view_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
        # 滚动画布嵌入视图
        self.setting_scrollArea.setWidget(self.setting_view)
        # 嵌入滚动画布
        self.setting_vlayout.addWidget(self.setting_scrollArea)

    # 运行应用程序
    def run_app(self,btn):
        if btn.toolTip() == "停止": # 停止
            w = Dialog("要强制关闭吗？", "强制退出可能会导致数据丢失", self)
            w.yesButton.setText("确认")
            w.cancelButton.setText("取消")
            if w.exec():
                btn.setIcon(FluentIcon.PLAY)
                btn.setToolTip("运行")

        elif btn.toolTip() == "运行": # 运行
            btn.setIcon(FluentIcon.PAUSE)
            btn.setToolTip("停止")
            InfoBar.success(
                title='成功',
                content="程序开始运行",
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self
            )

    # 更新天气
    def update_weather(self):
        InfoBar.success(
            title="成功",
            content=f"天气信息已更新",
            parent=self,
            position=InfoBarPosition.TOP
        )


        # 天气实况
        resp = requests.get(f"https://api.seniverse.com/v3/weather/now.json?key=SH1ORw8vdN4KiDYaa&location=linyi&language=zh-Hans&unit=c")
        conditions = resp.json()["results"][0]
        print(conditions)
        # 城市
        self.weather_city_label.setText(conditions["location"]["name"])
        # 温度
        self.weather_today_temperature_label.setText(f"{conditions['now']['temperature']}℃")
        # 天气
        self.weather_today_text_label.setText(conditions["now"]["text"])
        # 图标
        self.weather_today_image_label.setPixmap(BPP.get(self.weather_map.get(conditions["now"]["code"])))
        self.weather_today_image_label.scaledToHeight(60)


        # 逐日天气预报
        resp = requests.get(f"https://api.seniverse.com/v3/weather/daily.json?key=SH1ORw8vdN4KiDYaa&location=linyi&language=zh-Hans&unit=c&start=0&days=3")
        forecast = resp.json()["results"][0]
        print(forecast)
        # 今天 白天
        self.weather_future_image_label_1_1.setPixmap(BPP.get(self.weather_map.get(forecast["daily"][0]["code_day"])))
        self.weather_future_image_label_1_1.scaledToHeight(60)
        # 今天 黑天
        self.weather_future_image_label_1_2.setPixmap(BPP.get(self.weather_map.get(forecast["daily"][0]["code_night"])))
        self.weather_future_image_label_1_2.scaledToHeight(60)
        # 今天 最高温度
        self.max_temperature_1.setText(f"{forecast['daily'][0]['high']}℃")
        # 今天 最低温度
        self.min_temperature_1.setText(f"{forecast['daily'][0]['low']}℃")
        # 今天 降雨量
        self.precipitation_1.setText(f"降水量 {forecast['daily'][0]['rainfall']} mm")
        # 今天 降水概率
        self.precipitation_probability_1.setText(f"降水概率 {int(float(forecast['daily'][0]['precip'])*100)} %")
        # 今天 风向
        self.qind_direction_1.setText(f"风向 {forecast['daily'][0]['wind_direction']}")
        # 今天 风向角度
        self.wind_direction_angle_1.setText(f"风向角度 {forecast['daily'][0]['wind_direction_degree']}")
        # 今天 风速
        self.wind_speed_1.setText(f"风速 {forecast['daily'][0]['wind_speed']} km/h")
        # 今天 风力等级
        self.wind_rating_1.setText(f"风力等级 {forecast['daily'][0]['wind_scale']}")
        # 今天 相对湿度
        self.relative_humidity_1.setText(f"相对湿度 {forecast['daily'][0]['humidity']} %")

        # 明天 白天
        self.weather_future_image_label_2_1.setPixmap(BPP.get(self.weather_map.get(forecast["daily"][1]["code_day"])))
        self.weather_future_image_label_2_1.scaledToHeight(60)
        # 明天 黑天
        self.weather_future_image_label_2_2.setPixmap(BPP.get(self.weather_map.get(forecast["daily"][1]["code_night"])))
        self.weather_future_image_label_2_2.scaledToHeight(60)
        # 明天 最高温度
        self.max_temperature_2.setText(f"{forecast['daily'][1]['high']}℃")
        # 明天 最低温度
        self.min_temperature_2.setText(f"{forecast['daily'][1]['low']}℃")
        # 明天 降雨量
        self.precipitation_2.setText(f"降水量 {forecast['daily'][1]['rainfall']} mm")
        # 明天 降水概率
        self.precipitation_probability_2.setText(f"降水概率 {int(float(forecast['daily'][1]['precip'])*100)} %")
        # 明天 风向
        self.qind_direction_2.setText(f"风向 {forecast['daily'][1]['wind_direction']}")
        # 明天 风向角度
        self.wind_direction_angle_2.setText(f"风向角度 {forecast['daily'][1]['wind_direction_degree']}")
        # 明天 风速
        self.wind_speed_2.setText(f"风速 {forecast['daily'][1]['wind_speed']} km/h")
        # 明天 风力等级
        self.wind_rating_2.setText(f"风力等级 {forecast['daily'][1]['wind_scale']}")
        # 明天 相对湿度
        self.relative_humidity_2.setText(f"相对湿度 {forecast['daily'][1]['humidity']} %")

        # 后天 白天
        self.weather_future_image_label_3_1.setPixmap(BPP.get(self.weather_map.get(forecast["daily"][2]["code_day"])))
        self.weather_future_image_label_3_1.scaledToHeight(60)
        # 后天 黑天
        self.weather_future_image_label_3_2.setPixmap(BPP.get(self.weather_map.get(forecast["daily"][2]["code_night"])))
        self.weather_future_image_label_3_2.scaledToHeight(60)
        # 后天 最高温度
        self.max_temperature_3.setText(f"{forecast['daily'][2]['high']}℃")
        # 后天 最低温度
        self.min_temperature_3.setText(f"{forecast['daily'][2]['low']}℃")
        # 后天 降雨量
        self.precipitation_3.setText(f"降水量 {forecast['daily'][2]['rainfall']} mm")
        # 后天 降水概率
        self.precipitation_probability_3.setText(f"降水概率 {int(float(forecast['daily'][2]['precip'])*100)} %")
        # 后天 风向
        self.qind_direction_3.setText(f"风向 {forecast['daily'][2]['wind_direction']}")
        # 后天 风向角度
        self.wind_direction_angle_3.setText(f"风向角度 {forecast['daily'][2]['wind_direction_degree']}")
        # 后天 风速
        self.wind_speed_3.setText(f"风速 {forecast['daily'][2]['wind_speed']} km/h")
        # 后天 风力等级
        self.wind_rating_3.setText(f"风力等级 {forecast['daily'][2]['wind_scale']}")
        # 后天 相对湿度
        self.relative_humidity_3.setText(f"相对湿度 {forecast['daily'][2]['humidity']} %")


        # 生活指数
        resp = requests.get(f"https://api.seniverse.com/v3/life/suggestion.json?key=SH1ORw8vdN4KiDYaa&location=linyi&language=zh-Hans&days=3")
        index = resp.json()["results"][0]
        print(index)
        # 今天 空调开启
        self.air_conditioning_title_1.setText(f"{index['suggestion'][0]['ac']['brief']}")
        self.air_conditioning_text_1.setText(f"{index['suggestion'][0]['ac']['details']}")
        # 今天 空气污染扩散条件
        self.air_pollution_diffusion_conditions_title_1.setText(f"{index['suggestion'][0]['air_pollution']['brief']}")
        self.air_pollution_diffusion_conditions_text_1.setText(f"{index['suggestion'][0]['air_pollution']['details']}")
        # 今天 晾晒
        self.dry_title_1.setText(f"{index['suggestion'][0]['airing']['brief']}")
        self.dry_text_1.setText(f"{index['suggestion'][0]['airing']['details']}")
        # 今天 过敏
        self.allergies_title_1.setText(f"{index['suggestion'][0]['allergy']['brief']}")
        self.allergies_text_1.setText(f"{index['suggestion'][0]['allergy']['details']}")
        # 今天 啤酒
        self.beer_title_1.setText(f"{index['suggestion'][0]['beer']['brief']}")
        self.beer_text_1.setText(f"{index['suggestion'][0]['beer']['details']}")
        # 今天 划船
        self.boating_title_1.setText(f"{index['suggestion'][0]['boating']['brief']}")
        self.boating_text_1.setText(f"{index['suggestion'][0]['boating']['details']}")
        # 今天 洗车
        self.car_wash_title_1.setText(f"{index['suggestion'][0]['car_washing']['brief']}")
        self.car_wash_text_1.setText(f"{index['suggestion'][0]['car_washing']['details']}")
        # 今天 舒适度
        self.comfort_title_1.setText(f"{index['suggestion'][0]['comfort']['brief']}")
        self.comfort_text_1.setText(f"{index['suggestion'][0]['comfort']['details']}")
        # 今天 穿衣
        self.dressing_title_1.setText(f"{index['suggestion'][0]['dressing']['brief']}")
        self.dressing_text_1.setText(f"{index['suggestion'][0]['dressing']['details']}")
        # 今天 钓鱼
        self.fishing_title_1.setText(f"{index['suggestion'][0]['fishing']['brief']}")
        self.fishing_text_1.setText(f"{index['suggestion'][0]['fishing']['details']}")
        # 今天 感冒
        self.cold_title_1.setText(f"{index['suggestion'][0]['flu']['brief']}")
        self.cold_text_1.setText(f"{index['suggestion'][0]['flu']['details']}")
        # 今天 放风筝
        self.fly_kite_title_1.setText(f"{index['suggestion'][0]['kiteflying']['brief']}")
        self.fly_kite_text_1.setText(f"{index['suggestion'][0]['kiteflying']['details']}")
        # 今天 化妆
        self.makeup_title_1.setText(f"{index['suggestion'][0]['makeup']['brief']}")
        self.makeup_text_1.setText(f"{index['suggestion'][0]['makeup']['details']}")
        # 今天 心情
        self.mood_title_1.setText(f"{index['suggestion'][0]['mood']['brief']}")
        self.mood_text_1.setText(f"{index['suggestion'][0]['mood']['details']}")
        # 今天 晨练
        self.morning_exercise_title_1.setText(f"{index['suggestion'][0]['morning_sport']['brief']}")
        self.morning_exercise_text_1.setText(f"{index['suggestion'][0]['morning_sport']['details']}")
        # 今天 路况
        self.road_conditions_title_1.setText(f"{index['suggestion'][0]['road_condition']['brief']}")
        self.road_conditions_text_1.setText(f"{index['suggestion'][0]['road_condition']['details']}")
        # 今天 购物
        self.shopping_title_1.setText(f"{index['suggestion'][0]['shopping']['brief']}")
        self.shopping_text_1.setText(f"{index['suggestion'][0]['shopping']['details']}")
        # 今天 运动
        self.movement_title_1.setText(f"{index['suggestion'][0]['sport']['brief']}")
        self.movement_text_1.setText(f"{index['suggestion'][0]['sport']['details']}")
        # 今天 防晒
        self.sun_protection_title_1.setText(f"{index['suggestion'][0]['sunscreen']['brief']}")
        self.sun_protection_text_1.setText(f"{index['suggestion'][0]['sunscreen']['details']}")
        # 今天 交通
        self.transportation_title_1.setText(f"{index['suggestion'][0]['traffic']['brief']}")
        self.transportation_text_1.setText(f"{index['suggestion'][0]['traffic']['details']}")
        # 今天 雨伞
        self.umbrella_title_1.setText(f"{index['suggestion'][0]['umbrella']['brief']}")
        self.umbrella_text_1.setText(f"{index['suggestion'][0]['umbrella']['details']}")
        # 今天 紫外线
        self.uv_title_1.setText(f"{index['suggestion'][0]['uv']['brief']}")
        self.uv_text_1.setText(f"{index['suggestion'][0]['uv']['details']}")

        # 明天 空调开启
        self.air_conditioning_title_2.setText(f"{index['suggestion'][1]['ac']['brief']}")
        self.air_conditioning_text_2.setText(f"{index['suggestion'][1]['ac']['details']}")
        # 明天 空气污染扩散条件
        self.air_pollution_diffusion_conditions_title_2.setText(f"{index['suggestion'][1]['air_pollution']['brief']}")
        self.air_pollution_diffusion_conditions_text_2.setText(f"{index['suggestion'][1]['air_pollution']['details']}")
        # 明天 晾晒
        self.dry_title_2.setText(f"{index['suggestion'][1]['airing']['brief']}")
        self.dry_text_2.setText(f"{index['suggestion'][1]['airing']['details']}")
        # 明天 过敏
        self.allergies_title_2.setText(f"{index['suggestion'][1]['allergy']['brief']}")
        self.allergies_text_2.setText(f"{index['suggestion'][1]['allergy']['details']}")
        # 明天 啤酒
        self.beer_title_2.setText(f"{index['suggestion'][1]['beer']['brief']}")
        self.beer_text_2.setText(f"{index['suggestion'][1]['beer']['details']}")
        # 明天 划船
        self.boating_title_2.setText(f"{index['suggestion'][1]['boating']['brief']}")
        self.boating_text_2.setText(f"{index['suggestion'][1]['boating']['details']}")
        # 明天 洗车
        self.car_wash_title_2.setText(f"{index['suggestion'][1]['car_washing']['brief']}")
        self.car_wash_text_2.setText(f"{index['suggestion'][1]['car_washing']['details']}")
        # 明天 舒适度
        self.comfort_title_2.setText(f"{index['suggestion'][1]['comfort']['brief']}")
        self.comfort_text_2.setText(f"{index['suggestion'][1]['comfort']['details']}")
        # 明天 穿衣
        self.dressing_title_2.setText(f"{index['suggestion'][1]['dressing']['brief']}")
        self.dressing_text_2.setText(f"{index['suggestion'][1]['dressing']['details']}")
        # 明天 钓鱼
        self.fishing_title_2.setText(f"{index['suggestion'][1]['fishing']['brief']}")
        self.fishing_text_2.setText(f"{index['suggestion'][1]['fishing']['details']}")
        # 明天 感冒
        self.cold_title_2.setText(f"{index['suggestion'][1]['flu']['brief']}")
        self.cold_text_2.setText(f"{index['suggestion'][1]['flu']['details']}")
        # 明天 放风筝
        self.fly_kite_title_2.setText(f"{index['suggestion'][1]['kiteflying']['brief']}")
        self.fly_kite_text_2.setText(f"{index['suggestion'][1]['kiteflying']['details']}")
        # 明天 化妆
        self.makeup_title_2.setText(f"{index['suggestion'][1]['makeup']['brief']}")
        self.makeup_text_2.setText(f"{index['suggestion'][1]['makeup']['details']}")
        # 明天 心情
        self.mood_title_2.setText(f"{index['suggestion'][1]['mood']['brief']}")
        self.mood_text_2.setText(f"{index['suggestion'][1]['mood']['details']}")
        # 明天 晨练
        self.morning_exercise_title_2.setText(f"{index['suggestion'][1]['morning_sport']['brief']}")
        self.morning_exercise_text_2.setText(f"{index['suggestion'][1]['morning_sport']['details']}")
        # 明天 路况
        self.road_conditions_title_2.setText(f"{index['suggestion'][1]['road_condition']['brief']}")
        self.road_conditions_text_2.setText(f"{index['suggestion'][1]['road_condition']['details']}")
        # 明天 购物
        self.shopping_title_2.setText(f"{index['suggestion'][1]['shopping']['brief']}")
        self.shopping_text_2.setText(f"{index['suggestion'][1]['shopping']['details']}")
        # 明天 运动
        self.movement_title_2.setText(f"{index['suggestion'][1]['sport']['brief']}")
        self.movement_text_2.setText(f"{index['suggestion'][1]['sport']['details']}")
        # 明天 防晒
        self.sun_protection_title_2.setText(f"{index['suggestion'][1]['sunscreen']['brief']}")
        self.sun_protection_text_2.setText(f"{index['suggestion'][1]['sunscreen']['details']}")
        # 明天 交通
        self.transportation_title_2.setText(f"{index['suggestion'][1]['traffic']['brief']}")
        self.transportation_text_2.setText(f"{index['suggestion'][1]['traffic']['details']}")
        # 明天 雨伞
        self.umbrella_title_2.setText(f"{index['suggestion'][1]['umbrella']['brief']}")
        self.umbrella_text_2.setText(f"{index['suggestion'][1]['umbrella']['details']}")
        # 明天 紫外线
        self.uv_title_2.setText(f"{index['suggestion'][1]['uv']['brief']}")
        self.uv_text_2.setText(f"{index['suggestion'][1]['uv']['details']}")

        # 后天 空调开启
        self.air_conditioning_title_3.setText(f"{index['suggestion'][2]['ac']['brief']}")
        self.air_conditioning_text_3.setText(f"{index['suggestion'][2]['ac']['details']}")
        # 后天 空气污染扩散条件
        self.air_pollution_diffusion_conditions_title_3.setText(f"{index['suggestion'][2]['air_pollution']['brief']}")
        self.air_pollution_diffusion_conditions_text_3.setText(f"{index['suggestion'][2]['air_pollution']['details']}")
        # 后天 晾晒
        self.dry_title_3.setText(f"{index['suggestion'][2]['airing']['brief']}")
        self.dry_text_3.setText(f"{index['suggestion'][2]['airing']['details']}")
        # 后天 过敏
        self.allergies_title_3.setText(f"{index['suggestion'][2]['allergy']['brief']}")
        self.allergies_text_3.setText(f"{index['suggestion'][2]['allergy']['details']}")
        # 后天 啤酒
        self.beer_title_3.setText(f"{index['suggestion'][2]['beer']['brief']}")
        self.beer_text_3.setText(f"{index['suggestion'][2]['beer']['details']}")
        # 后天 划船
        self.boating_title_3.setText(f"{index['suggestion'][2]['boating']['brief']}")
        self.boating_text_3.setText(f"{index['suggestion'][2]['boating']['details']}")
        # 后天 洗车
        self.car_wash_title_3.setText(f"{index['suggestion'][2]['car_washing']['brief']}")
        self.car_wash_text_3.setText(f"{index['suggestion'][2]['car_washing']['details']}")
        # 后天 舒适度
        self.comfort_title_3.setText(f"{index['suggestion'][2]['comfort']['brief']}")
        self.comfort_text_3.setText(f"{index['suggestion'][2]['comfort']['details']}")
        # 后天 穿衣
        self.dressing_title_3.setText(f"{index['suggestion'][2]['dressing']['brief']}")
        self.dressing_text_3.setText(f"{index['suggestion'][2]['dressing']['details']}")
        # 后天 钓鱼
        self.fishing_title_3.setText(f"{index['suggestion'][2]['fishing']['brief']}")
        self.fishing_text_3.setText(f"{index['suggestion'][2]['fishing']['details']}")
        # 后天 感冒
        self.cold_title_3.setText(f"{index['suggestion'][2]['flu']['brief']}")
        self.cold_text_3.setText(f"{index['suggestion'][2]['flu']['details']}")
        # 后天 放风筝
        self.fly_kite_title_3.setText(f"{index['suggestion'][2]['kiteflying']['brief']}")
        self.fly_kite_text_3.setText(f"{index['suggestion'][2]['kiteflying']['details']}")
        # 后天 化妆
        self.makeup_title_3.setText(f"{index['suggestion'][2]['makeup']['brief']}")
        self.makeup_text_3.setText(f"{index['suggestion'][2]['makeup']['details']}")
        # 后天 心情
        self.mood_title_3.setText(f"{index['suggestion'][2]['mood']['brief']}")
        self.mood_text_3.setText(f"{index['suggestion'][2]['mood']['details']}")
        # 后天 晨练
        self.morning_exercise_title_3.setText(f"{index['suggestion'][2]['morning_sport']['brief']}")
        self.morning_exercise_text_3.setText(f"{index['suggestion'][2]['morning_sport']['details']}")
        # 后天 路况
        self.road_conditions_title_3.setText(f"{index['suggestion'][2]['road_condition']['brief']}")
        self.road_conditions_text_3.setText(f"{index['suggestion'][2]['road_condition']['details']}")
        # 后天 购物
        self.shopping_title_3.setText(f"{index['suggestion'][2]['shopping']['brief']}")
        self.shopping_text_3.setText(f"{index['suggestion'][2]['shopping']['details']}")
        # 后天 运动
        self.movement_title_3.setText(f"{index['suggestion'][2]['sport']['brief']}")
        self.movement_text_3.setText(f"{index['suggestion'][2]['sport']['details']}")
        # 后天 防晒
        self.sun_protection_title_3.setText(f"{index['suggestion'][2]['sunscreen']['brief']}")
        self.sun_protection_text_3.setText(f"{index['suggestion'][2]['sunscreen']['details']}")
        # 后天 交通
        self.transportation_title_3.setText(f"{index['suggestion'][2]['traffic']['brief']}")
        self.transportation_text_3.setText(f"{index['suggestion'][2]['traffic']['details']}")
        # 后天 雨伞
        self.umbrella_title_3.setText(f"{index['suggestion'][2]['umbrella']['brief']}")
        self.umbrella_text_3.setText(f"{index['suggestion'][2]['umbrella']['details']}")
        # 后天 紫外线
        self.uv_title_3.setText(f"{index['suggestion'][2]['uv']['brief']}")
        self.uv_text_3.setText(f"{index['suggestion'][2]['uv']['details']}")


        # 最后更新
        #self.weather_Last_update_time_label.setText(datetime.fromisoformat(conditions["last_update"]).strftime('%H:%M:%S'))



if __name__ == "__main__":
    # 创建翻译器
    translator = FluentTranslator(QLocale(QLocale.Chinese, QLocale.China))

    # 禁止创建原生控件同级窗口
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_DontCreateNativeWidgetSiblings)
    # 启用高DPI缩放
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    # 支持非整数缩放比
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    # 使用高 DPI 像素映射
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = SingleApplication("M4", sys.argv)
    # 安装翻译器
    app.installTranslator(translator)
    # 主题
    # if model == "Light":
    #     setTheme(Theme.LIGHT)
    # elif model == "Dark":
    #     setTheme(Theme.DARK)
    # elif model == "Auto":
    #     setTheme(Theme.AUTO)
    setTheme(Theme.DARK)
    mainWin = MainUI()
    mainWin.show()

    sys.exit(app.exec_())