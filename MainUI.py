import ctypes
import os
import sys

from PyQt5 import QtCore
from PyQt5.QtGui import QIcon, QFont, QPixmap,QColor
from PyQt5.QtMultimedia import QMediaContent, QMediaPlayer
from PyQt5.QtMultimediaWidgets import QVideoWidget, QGraphicsVideoItem
from PyQt5.QtSvg import QSvgWidget
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QPushButton, QHBoxLayout, QSpacerItem, \
    QSizePolicy, QGraphicsScene, QGraphicsView, QFrame
from PyQt5.QtCore import Qt, QUrl,QSizeF
from qfluentwidgets import FluentWindow, setTheme, Theme, FluentIcon, PopUpAniStackedWidget, NavigationItemPosition, \
    setStyleSheet, TitleLabel, ProgressRing, setThemeColor, SingleDirectionScrollArea, SimpleCardWidget, CardWidget, \
    GroupHeaderCardWidget, HeaderCardWidget, BodyLabel, ColorDialog, ComboBox, IconWidget, PushButton, CaptionLabel, \
    StrongBodyLabel, SubtitleLabel, LargeTitleLabel, ToolButton, Pivot, OpacityAniStackedWidget, FlipView, SwitchButton, \
    InfoBar, InfoBarPosition, Dialog, FlowLayout, TransparentToolButton, RoundMenu, Action
from qfluentwidgets.multimedia import StandardMediaPlayBar
from qfluentwidgets.window.stacked_widget import StackedWidget

from MetaverseSDK.MetaverseUI.MEngines import MediaEngineLite, WallpaperEngine
from MetaverseSDK.MetaverseUI.MWidgets import MAnimatedStackedWidget,MWidget,MAnimatedButton,MHLayout,MVLayout
from MetaverseSDK.MetaverseTool import Adaptive,File,Dataset

class MainUI(FluentWindow):
    def __init__(self):
        super().__init__()
        #self.setCustomBackgroundColor(QColor(242, 242, 242), QColor(25, 33, 42))

        # 初始化数据
        self.metaverse_path = os.getenv('APPDATA')+"\\STD Studio\\Metaverse 4" # 元境根目录
        self.config_path = self.metaverse_path+"\\Config" # 配置文件夹
        self.users_path = self.metaverse_path+"\\Users"  # 用户文件夹

        self.login_path = self.config_path + "\\login.json"  # 登录配置
        self.theme_path = self.config_path + "\\theme.json"  # 主题配置
        self.zoom_path = self.config_path + "\\zoom.json"  # 缩放配置
        self.wallpaper_path = self.config_path + "\\wallpaper.json"  # 壁纸引擎配置

        # self.user = self.users_path+File.read_json(self.login_path).get('select_user')+".json" # 当前用户
        self.user_name = File.read_json(self.login_path).get('select_user') # 用户名

        self.theme_model = File.read_json(self.theme_path).get('theme_mode') # 主题模式
        self.accent_color = File.read_json(self.theme_path).get('accent_color') # 强调色

        self.init_window() # 初始化窗口
        self.init_navigationInterface() # 初始化导航栏

        # 更新主页
        self.update_homepage()
        # 更新仪表盘
        self.update_dashboard()

    # 初始化窗口
    def init_window(self):
        # 基础属性
        self.setWindowTitle("元境 4")
        self.setWindowIcon(QIcon("Metaverse 4.ico"))
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("元境")

        # 系统缩放
        scaling = Adaptive.system_scaling()
        if scaling == 1.25: # 缩放1.25
            proportion_x = 1.2
            proportion_y = 1.15
        else: # 其他缩放
            proportion_x = 1.5
            proportion_y = 1.45
        # 窗口等比例大小
        x,y,w,h = Adaptive.window_size(QApplication.primaryScreen().availableGeometry(),proportion_x,proportion_y)
        self.setGeometry(x,y,w,h)

    # 初始化导航栏
    def init_navigationInterface(self):
        self.navigationInterface.setReturnButtonVisible(False)  # 隐藏返回按钮
        self.navigationInterface.setExpandWidth(150) # 固定抽屉长度

        # 主页
        self.homepage = MWidget(self)
        self.homepage.setObjectName("homepage")
        self.init_homepage()# 初始化主页
        self.addSubInterface(
            self.homepage,
            FluentIcon.HOME,
            "主页"
        )

        # 仪表盘
        self.dashboard = MWidget(self)
        self.dashboard.setObjectName("dashboard")
        self.init_dashboard()  # 初始化仪表盘
        self.addSubInterface(
            self.dashboard,
            FluentIcon.SPEED_HIGH,
            "仪表盘"
        )

        # 天气
        self.weather = MWidget(self)
        self.weather.setObjectName("weather")
        self.init_weather() # 初始化天气
        self.addSubInterface(
            self.weather,
            FluentIcon.BRIGHTNESS,
            "天气"
        )

        # 库
        self.library = MWidget(self)
        self.library.setObjectName("library")
        self.init_library() # 初始化库
        self.addSubInterface(
            self.library,
            FluentIcon.LIBRARY,
            "库"
        )


        # 账户
        self.accounts = MWidget(self)
        self.accounts.setObjectName("accounts")
        self.addSubInterface(
            self.accounts,
            "M4.png",
            "User",
            NavigationItemPosition.BOTTOM
        )


        # 工具箱
        self.toolbox = MWidget(self)
        self.toolbox.setObjectName("toolbox")
        self.addSubInterface(
            self.toolbox,
            FluentIcon.DEVELOPER_TOOLS,
            "工具箱",
            NavigationItemPosition.BOTTOM
        )


        # 设置
        self.setting = MWidget(self)
        self.setting.setObjectName("setting")
        self.init_setting() # 初始化设置
        self.addSubInterface(
            self.setting,
            FluentIcon.SETTING,
            "设置",
            position=NavigationItemPosition.BOTTOM
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # 获取视图当前的可视区域大小
        view_size = self.Wallpaper_View.viewport().size()
        # 设置视频项大小与视图一致
        self.Wallpaper_Engine.setSize(QSizeF(view_size.width(), view_size.height()))

    # 初始化主页
    def init_homepage(self):
        # 嵌入垂直布局
        self.homepage_vlayout = MVLayout(self.homepage)

        self.Wallpaper_Engine = QGraphicsVideoItem() # 壁纸引擎


        # 壁纸场景
        self.Wallpaper_Scene = QGraphicsScene()
        # 将视频项添加到场景中
        self.Wallpaper_Scene.addItem(self.Wallpaper_Engine)

        # 壁纸视图
        self.Wallpaper_View = QGraphicsView(self.Wallpaper_Scene)
        self.Wallpaper_View.setFrameShape(QFrame.NoFrame)  # 去掉边框
        self.Wallpaper_View.viewport().setAutoFillBackground(False) # 透明化

        # 将视图添加到布局中
        self.homepage_vlayout.addWidget(self.Wallpaper_View)
        layout = MVLayout() #  壁纸引擎之上布局

        # 创建播放器
        self.player = QMediaPlayer()

        self.Wallpaper_View.setLayout(layout)

        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
        self.welcome_label = TitleLabel()
        self.text_label = BodyLabel("欢迎回到元境")
        self.text_label.setAlignment(Qt.AlignCenter)
        self.welcome_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.welcome_label)
        layout.addWidget(self.text_label)
        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))




    # 初始化仪表盘
    def init_dashboard(self):
        # 嵌入垂直布局
        self.dashboard_vlayout = MVLayout(self.dashboard)

        self.progress_ring1 = ProgressRing()
        self.progress_ring1.setTextVisible(True)
        self.progress_ring1.setFormat("111")
        self.progress_ring1.setFixedSize(150, 150)
        self.dashboard_vlayout.addWidget(self.progress_ring1)

        self.progress_ring = ProgressRing()
        self.progress_ring.setFixedSize(150, 150)
        self.dashboard_vlayout.addWidget(self.progress_ring)

    # 更新仪表盘
    def update_dashboard(self):
        self.progress_ring1.setValue(100)

        self.progress_ring.setValue(75)

    # 更新主页
    def update_homepage(self):
        self.welcome_label.setText(f"欢迎,{self.user_name}")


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
            self.weather_today_image_label = QSvgWidget("0@1x.svg")  # 天气图标
            self.weather_today_image_label.setFixedSize(60, 60)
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
            self.weather_future_image_label_1_1 = QLabel()  # 白天天气图标
            self.weather_future_image_label_1_1.setPixmap(QPixmap("0@1x.png"))
            layout_1.addWidget(self.weather_future_image_label_1_1)
            self.weather_future_image_label_1_2 = QLabel()  # 黑天天气图标
            self.weather_future_image_label_1_2.setPixmap(QPixmap("1@1x.png"))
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
            self.weather_future_image_label_2_1 = QLabel()  # 白天天气图标
            self.weather_future_image_label_2_1.setPixmap(QPixmap("5@1x.png"))
            layout_2.addWidget(self.weather_future_image_label_2_1)
            self.weather_future_image_label_2_2 = QLabel()  # 黑天天气图标
            self.weather_future_image_label_2_2.setPixmap(QPixmap("8@1x.png"))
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
            self.weather_future_image_label_3_1 = QLabel()  # 白天天气图标
            self.weather_future_image_label_3_1.setPixmap(QPixmap("10@1x.png"))
            layout_3.addWidget(self.weather_future_image_label_3_1)
            self.weather_future_image_label_3_2 = QLabel()  # 黑天天气图标
            self.weather_future_image_label_3_2.setPixmap(QPixmap("13@1x.png"))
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
            self.details_pivot.addItem(routeKey="today", text="今天",
                                       onClick=lambda: self.details_stackedwidget.setCurrentIndex(0))
            self.details_pivot.addItem(routeKey="tomorrow", text="明天",
                                       onClick=lambda: self.details_stackedwidget.setCurrentIndex(1))
            self.details_pivot.addItem(routeKey="dayaftertomorrow", text="后天",
                                       onClick=lambda: self.details_stackedwidget.setCurrentIndex(2))
            self.details_pivot.setCurrentItem("today")  # 默认页
            details_layout.addWidget(self.details_pivot)  # 顶部导航栏
            self.details_stackedwidget = PopUpAniStackedWidget()
            # 详情界面1
            self.details_widget_1 = MWidget()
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
            self.details_widget_2 = MWidget()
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
            self.details_widget_3 = MWidget()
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
                life_widget = MWidget()
                life_layout = QVBoxLayout()
                life_widget.setLayout(life_layout)
                # 空调开启卡片
                air_conditioning_card = SimpleCardWidget()
                air_conditioning_layout = QVBoxLayout()  # 空调开启布局
                air_conditioning_layout.addWidget(SubtitleLabel("空调开启"))
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_conditioning_title_1 = BodyLabel("开启制暖空调")
                air_conditioning_layout.addWidget(self.air_conditioning_title_1)
                self.air_conditioning_text_1 = BodyLabel("您将感到有些冷，可以适当开启制暖空调调节室内温度，以免着凉感冒。")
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
                self.air_pollution_diffusion_conditions_text_1 = BodyLabel("气象条件有利于空气污染物稀释、扩散和清除，可在室外正常活动。")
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
                self.dry_text_1 = BodyLabel("有降水，不适宜晾晒。若需要晾晒，请在室内准备出充足的空间。")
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
                self.allergies_text_1 = BodyLabel("天气条件极不易诱发过敏，有降水，出行注意携带雨具。")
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
                self.beer_text_1 = BodyLabel("寒冷的天气可能会减弱啤酒对您的诱惑，可少量饮用常温啤酒。")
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
                self.boating_text_1 = BodyLabel("白天天气寒冷，不适宜划船。")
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
                self.car_wash_text_1 = BodyLabel(
                    "不宜洗车，未来24小时内有雨，如果在此期间洗车，雨水和路上的泥水可能会再次弄脏您的爱车。")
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
                self.comfort_text_1 = BodyLabel("白天会有降雨发生，且天气较凉，您会感觉偏冷，不太舒适，请注意添加衣物。")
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
                self.dressing_text_1 = BodyLabel(
                    "天气冷，建议着棉服、羽绒服、皮夹克加羊毛衫等冬季服装。年老体弱者宜着厚棉衣、冬大衣或厚羽绒服。")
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
                self.fishing_text_1 = BodyLabel("天气冷，不适合垂钓。")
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
                self.cold_text_1 = BodyLabel("昼夜温差很大，易发生感冒，请注意适当增减衣服，加强自我防护避免感冒。")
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
                self.fly_kite_text_1 = BodyLabel("天气不好，不适宜放风筝。")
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
                self.makeup_text_1 = BodyLabel("天气寒冷，请用滋润保湿型化妆品，少扑粉，使用润唇膏后再抹口红。")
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
                self.mood_text_1 = BodyLabel(
                    "天气阴冷有降水，湿嗒塔的环境让人的心情难以开朗，此时呆在暖和的房子里，可以感受到暖暖的温馨在周围的空气里漾开来。")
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
                self.morning_exercise_text_1 = BodyLabel(
                    "有降水，且早晨天气寒冷，请尽量避免户外晨练，若坚持晨练请带上雨具并注意保暖防冻。")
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
                self.road_conditions_text_1 = BodyLabel("有降水，路面潮湿，车辆易打滑，请小心驾驶。")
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
                self.shopping_text_1 = BodyLabel(
                    "虽有降水，但还是较适宜逛街的，不过要记得带上雨具，还要穿暖和一点，别着凉了。")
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
                self.movement_text_1 = BodyLabel(
                    "有降水，推荐您在室内进行低强度运动；若坚持户外运动，须注意保暖，做好准备活动，携带雨具。")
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
                self.sun_protection_text_1 = BodyLabel("属弱紫外辐射天气，长期在户外，建议涂擦SPF在8-12之间的防晒护肤品。")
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
                self.transportation_text_1 = BodyLabel(
                    "有降水，能见度不太好且路面潮湿，不适宜高速行驶，司机应更加集中注意力，小心驾驶。")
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
                self.umbrella_text_1 = BodyLabel(
                    "有降水，请带上雨伞，如果你喜欢雨中漫步，享受大自然给予的温馨和快乐，在短时间外出可收起雨伞。")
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
                self.uv_text_1 = BodyLabel(
                    "属弱紫外线辐射天气，无需特别防护。若长期在户外，建议涂擦SPF在8-12之间的防晒护肤品。")
                uv_layout.addWidget(self.uv_text_1)
                uv_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                uv_card.setLayout(uv_layout)
                life_layout.addWidget(uv_card)  # 嵌入天气详情布局
                self.life_stacked_widget.addWidget(life_widget)  # 嵌入天气详情布局

            # 第二天
            def day_2():
                # 第一天
                life_widget = MWidget()
                life_layout = QVBoxLayout()
                life_widget.setLayout(life_layout)
                # 空调开启卡片
                air_conditioning_card = SimpleCardWidget()
                air_conditioning_layout = QVBoxLayout()  # 空调开启布局
                air_conditioning_layout.addWidget(SubtitleLabel("空调开启"))
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_conditioning_title_2 = BodyLabel("较少开启")
                air_conditioning_layout.addWidget(self.air_conditioning_title_2)
                self.air_conditioning_text_2 = BodyLabel("您将感到很舒适，一般不需要开启空调。")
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
                self.air_pollution_diffusion_conditions_text_2 = BodyLabel("气象条件对空气污染物稀释、扩散和清除无明显影响，易感人群应适当减少室外活动时间")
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
                self.dry_text_2 = BodyLabel("天气不错，午后温暖的阳光仍能满足你驱潮消霉杀菌的晾晒需求。")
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
                self.allergies_text_2 = BodyLabel("天气条件极不易诱发过敏，可放心外出，享受生活。")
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
                self.beer_text_2 = BodyLabel("您将会感到有些凉意，建议饮用常温啤酒，并少量饮用为好。")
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
                self.boating_text_2 = BodyLabel("白天较适宜划船，但气温稍低，请注意加衣，小心着凉。")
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
                self.car_wash_text_2 = BodyLabel("较适宜洗车，未来一天无雨，风力较小，擦洗一新的汽车至少能保持一天。")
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
                self.comfort_text_2 = BodyLabel("白天虽然天气晴好，但早晚会感觉偏凉，午后舒适、宜人。")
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
                self.dressing_text_2 = BodyLabel("建议着厚外套加毛衣等服装。年老体弱者宜着大衣、呢外套加羊毛衫。")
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
                self.fishing_text_2 = BodyLabel("较适合垂钓，但天气稍凉，会对垂钓产生一定的影响。")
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
                self.cold_text_2 = BodyLabel("天气较凉，较易发生感冒，请适当增加衣服。体质较弱的朋友尤其应该注意防护。")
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
                self.fly_kite_text_2 = BodyLabel("天气不错，但风略小，选择合适的地点，还是较适宜放风筝的。")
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
                self.makeup_text_2 = BodyLabel("天气寒冷，请用滋润保湿型化妆品，少扑粉，使用润唇膏后再抹口红。")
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
                self.mood_text_2 = BodyLabel("天气较好，空气温润，和风飘飘，美好的天气会带来一天接踵而来的好心情。")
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
                self.morning_exercise_text_2 = BodyLabel("早晨天气寒冷，请尽量避免户外晨练，若坚持室外晨练请注意保暖防冻，建议年老体弱人群适当减少晨练时间。")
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
                self.road_conditions_text_2 = BodyLabel("天气较好，路面比较干燥，路况较好。")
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
                self.shopping_text_2 = BodyLabel("天气较好，在这种天气里去逛街，既可畅快地放松身心，又会有很多意外收获，真是无比惬意。")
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
                self.movement_text_2 = BodyLabel("天气较好，无雨水困扰，较适宜进行各种运动，但因气温较低，在户外运动请注意增减衣物。")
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
                self.sun_protection_text_2 = BodyLabel("属中等强度紫外辐射天气，外出时应注意防护，建议涂擦SPF指数高于15，PA+的防晒护肤品。")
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
                self.transportation_text_2 = BodyLabel("天气较好，路面干燥，交通气象条件良好，车辆可以正常行驶。")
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
                self.umbrella_text_2 = BodyLabel("天气较好，您在出门的时候无须带雨伞。")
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
                self.uv_text_2 = BodyLabel("属中等强度紫外线辐射天气，外出时建议涂擦SPF高于15、PA+的防晒护肤品，戴帽子、太阳镜。")
                uv_layout.addWidget(self.uv_text_2)
                uv_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                uv_card.setLayout(uv_layout)
                life_layout.addWidget(uv_card)  # 嵌入天气详情布局
                self.life_stacked_widget.addWidget(life_widget)  # 嵌入天气详情布局

            # 第三天
            def day_3():
                # 第一天
                life_widget = MWidget()
                life_layout = QVBoxLayout()
                life_widget.setLayout(life_layout)
                # 空调开启卡片
                air_conditioning_card = SimpleCardWidget()
                air_conditioning_layout = QVBoxLayout()  # 空调开启布局
                air_conditioning_layout.addWidget(SubtitleLabel("空调开启"))
                air_conditioning_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
                self.air_conditioning_title_3 = BodyLabel("开启制暖空调")
                air_conditioning_layout.addWidget(self.air_conditioning_title_3)
                self.air_conditioning_text_3 = BodyLabel("您将感到有些冷，可以适当开启制暖空调调节室内温度，以免着凉感冒。")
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
                self.air_pollution_diffusion_conditions_text_3 = BodyLabel("气象条件对空气污染物稀释、扩散和清除无明显影响，易感人群应适当减少室外活动时间")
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
                self.dry_text_3 = BodyLabel("天气不错，午后温暖的阳光仍能满足你驱潮消霉杀菌的晾晒需求。")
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
                self.allergies_text_3 = BodyLabel("天气条件极不易诱发过敏，可放心外出，享受生活。")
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
                self.beer_text_3 = BodyLabel("寒冷的天气可能会减弱啤酒对您的诱惑，可少量饮用常温啤酒。")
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
                self.boating_text_3 = BodyLabel("白天天气寒冷，不适宜划船。")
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
                self.car_wash_text_3 = BodyLabel("较适宜洗车，未来一天无雨，风力较小，擦洗一新的汽车至少能保持一天。")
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
                self.comfort_text_3 = BodyLabel("白天天气晴好，但仍会使您感觉偏冷，不太舒适，请注意适时添加衣物，以防感冒。")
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
                self.dressing_text_3 = BodyLabel("天气冷，建议着棉服、羽绒服、皮夹克加羊毛衫等冬季服装。年老体弱者宜着厚棉衣、冬大衣或厚羽绒服。")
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
                self.fishing_text_3 = BodyLabel("天气冷，不适合垂钓。")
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
                self.cold_text_3 = BodyLabel("昼夜温差很大，易发生感冒，请注意适当增减衣服，加强自我防护避免感冒。")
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
                self.fly_kite_text_3 = BodyLabel("天气寒冷，不适宜放风筝。")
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
                self.makeup_text_3 = BodyLabel("天气寒冷，请用滋润保湿型化妆品，少扑粉，使用润唇膏后再抹口红。")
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
                self.mood_text_3 = BodyLabel("天气较好，柔和的阳光透过寒冷的空气给大地带来了温暖，也驱除了您身心的疲惫，让您的心情亮丽得几乎能触摸到成功与幸福的影子。")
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
                self.morning_exercise_text_3 = BodyLabel("早晨天气寒冷，请尽量避免户外晨练，若坚持室外晨练请注意保暖防冻，建议年老体弱人群适当减少晨练时间。")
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
                self.road_conditions_text_3 = BodyLabel("天气较好，路面比较干燥，路况较好。")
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
                self.shopping_text_3 = BodyLabel("天气较好，较适宜逛街，不过出门前要穿暖和一点，千万别着凉了。")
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
                self.movement_text_3 = BodyLabel("天气较好，但考虑天气寒冷，推荐您进行室内运动，户外运动时请注意保暖并做好准备活动。")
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
                self.sun_protection_text_3 = BodyLabel("紫外线强度较弱，建议涂擦SPF在12-15之间，PA+的防晒护肤品。")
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
                self.transportation_text_3 = BodyLabel("天气较好，路面干燥，交通气象条件良好，车辆可以正常行驶。")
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
                self.umbrella_text_3 = BodyLabel("天气较好，您在出门的时候无须带雨伞。")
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
                self.uv_text_3 = BodyLabel("紫外线强度较弱，建议出门前涂擦SPF在12-15之间、PA+的防晒护肤品。")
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
        self.weather_vlayout = QVBoxLayout(self.weather)

        # 嵌入滚动画布
        self.weather_scrollArea = SingleDirectionScrollArea(orient=Qt.Vertical)
        self.weather_scrollArea.setWidgetResizable(True) # 内部控件可调整大小
        self.weather_scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.weather_scrollArea.setStyleSheet("QScrollArea{background: transparent; border: none}") # 滚动区域透明

        # 设置视图
        weather_view = MWidget()
        weather_view.setStyleSheet("QWidget{background: transparent}") # 视图透明
        self.weather_view_layout = MVLayout(weather_view) #视图布局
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
        self.library_vlayout = QVBoxLayout(self.library)

        # 嵌入滚动画布
        self.library_scrollArea = SingleDirectionScrollArea(orient=Qt.Vertical)
        self.library_scrollArea.setWidgetResizable(True) # 内部控件可调整大小
        self.library_scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.library_scrollArea.setStyleSheet("QScrollArea{background: transparent; border: none}") # 滚动区域透明

        # 设置视图
        library_view = MWidget()
        library_view.setStyleSheet("QWidget{background: transparent}") # 视图透明
        self.library_view_layout = FlowLayout(library_view) #视图布局
        self.library_view_layout.setSpacing(5) # 设置间距
        self.library_view_layout.setContentsMargins(0, 0, 0, 0)

        for i in range(5):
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
        self.setting_vlayout = MVLayout(self.setting)
        # 滚动画布
        self.setting_scrollArea = SingleDirectionScrollArea(orient=Qt.Vertical) # 竖直方向
        self.setting_scrollArea.setWidgetResizable(True) # 内部控件可调整大小
        self.setting_scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setting_scrollArea.setStyleSheet("QScrollArea{background: transparent; border: none}") # 滚动区域透明

        # 设置视图
        self.setting_view = MWidget()
        self.setting_view.setStyleSheet("QWidget{background: transparent}") # 视图透明
        self.setting_view_layout = QVBoxLayout(self.setting_view) #视图布局

        # 主题标题
        self.setting_view_layout.addWidget(StrongBodyLabel("主题"))
        # 主题卡片
        card = SimpleCardWidget() # 简单卡片
        hBoxLayout = QHBoxLayout() # 水平布局
        hBoxLayout.setContentsMargins(20, 10, 10, 10)
        hBoxLayout.setSpacing(15)
        iconWidget = IconWidget(FluentIcon.PALETTE) # 图标界面
        iconWidget.setFixedSize(24, 24)
        vBoxLayout = QVBoxLayout() # 垂直布局
        vBoxLayout.setSpacing(0)
        vBoxLayout.addWidget(BodyLabel("主题模式")) # 文字标签
        contentLabel = CaptionLabel("设置配色方案") # 字幕标签
        contentLabel.setTextColor("#606060", "#d2d2d2")
        vBoxLayout.addWidget(contentLabel)
        self.themem_model_combox = ComboBox() # 下拉框
        self.themem_model_combox.setFixedWidth(120)
        self.themem_model_combox.addItems(["明亮", "黑暗", "自动"])
        hBoxLayout.addWidget(iconWidget) # 添加到布局
        hBoxLayout.addLayout(vBoxLayout)
        hBoxLayout.addWidget(self.themem_model_combox)
        card.setLayout(hBoxLayout) # 设置卡片布局
        card.setFixedHeight(70)
        self.setting_view_layout.addWidget(card) # 添加卡片到滚动窗口
        # 强调色卡片
        card = SimpleCardWidget() # 简单卡片
        hBoxLayout = QHBoxLayout() # 水平布局
        hBoxLayout.setContentsMargins(20, 10, 10, 10)
        hBoxLayout.setSpacing(15)
        iconWidget = IconWidget(FluentIcon.HIGHTLIGHT) # 图标界面
        iconWidget.setFixedSize(24, 24)
        vBoxLayout = QVBoxLayout() # 垂直布局
        vBoxLayout.setSpacing(0)
        vBoxLayout.addWidget(BodyLabel("强调色")) # 文字标签
        contentLabel = CaptionLabel("设置主题强调色") # 字幕标签
        contentLabel.setTextColor("#606060", "#d2d2d2")
        vBoxLayout.addWidget(contentLabel)
        button = PushButton("选择颜色") # 颜色选择器按钮
        button.setFixedWidth(120)
        hBoxLayout.addWidget(iconWidget) # 添加到布局
        hBoxLayout.addLayout(vBoxLayout)
        hBoxLayout.addWidget(button)
        card.setLayout(hBoxLayout) # 设置卡片布局
        card.setFixedHeight(70)
        self.setting_view_layout.addWidget(card) # 添加卡片到滚动窗口

        # 缩放标题
        self.setting_view_layout.addWidget(StrongBodyLabel("缩放"))
        # 缩放卡片
        card = SimpleCardWidget()
        hBoxLayout = QHBoxLayout() # 水平布局
        hBoxLayout.setContentsMargins(20, 10, 10, 10)
        hBoxLayout.setSpacing(15)
        iconWidget = IconWidget(FluentIcon.ZOOM) # 图标界面
        iconWidget.setFixedSize(24, 24)
        vBoxLayout = QVBoxLayout() # 垂直布局
        vBoxLayout.setSpacing(0)
        vBoxLayout.addWidget(BodyLabel("缩放")) # 文字标签
        contentLabel = CaptionLabel("更改界面文本和其他项目的大小") # 字幕标签
        contentLabel.setTextColor("#606060", "#d2d2d2")
        vBoxLayout.addWidget(contentLabel)
        self.zoom_switch = SwitchButton() # 颜色选择器按钮
        self.zoom_switch.setOffText("关")
        self.zoom_switch.setOnText("开")
        self.zoom_switch.setChecked(File.read_json(self.zoom_path)["zoom"])
        self.zoom_switch.setFixedWidth(80)
        self.zoom_switch.checkedChanged.connect(lambda checked: self.update_zoom(checked))
        hBoxLayout.addWidget(iconWidget) # 添加到布局
        hBoxLayout.addLayout(vBoxLayout)
        hBoxLayout.addWidget(self.zoom_switch)
        card.setLayout(hBoxLayout) # 设置卡片布局
        card.setFixedHeight(70)
        self.setting_view_layout.addWidget(card) # 添加卡片到滚动窗口

        # 壁纸引擎标题
        self.setting_view_layout.addWidget(StrongBodyLabel("壁纸引擎"))
        # 壁纸引擎卡片
        card = SimpleCardWidget()
        hBoxLayout = QHBoxLayout() # 水平布局
        hBoxLayout.setContentsMargins(20, 10, 10, 10)
        hBoxLayout.setSpacing(15)
        iconWidget = IconWidget(FluentIcon.BRUSH) # 图标界面
        iconWidget.setFixedSize(24, 24)
        vBoxLayout = QVBoxLayout() # 垂直布局
        vBoxLayout.setSpacing(0)
        vBoxLayout.addWidget(BodyLabel("壁纸引擎")) # 文字标签
        contentLabel = CaptionLabel("激活壁纸引擎") # 字幕标签
        contentLabel.setTextColor("#606060", "#d2d2d2")
        vBoxLayout.addWidget(contentLabel)
        self.wallpaper_switch = SwitchButton() # 颜色选择器按钮
        self.wallpaper_switch.setOffText("关")
        self.wallpaper_switch.setOnText("开")
        self.wallpaper_switch.setChecked(File.read_json(self.wallpaper_path)["wallpaper"])
        self.wallpaper_switch.setFixedWidth(80)
        self.wallpaper_switch.checkedChanged.connect(lambda checked: self.update_WallpaperEngine(checked))
        hBoxLayout.addWidget(iconWidget) # 添加到布局
        hBoxLayout.addLayout(vBoxLayout)
        hBoxLayout.addWidget(self.wallpaper_switch)
        card.setLayout(hBoxLayout) # 设置卡片布局
        card.setFixedHeight(70)
        self.setting_view_layout.addWidget(card) # 添加卡片到滚动窗口

        # 底部弹簧
        self.setting_view_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Expanding, QSizePolicy.Expanding))
        # 滚动画布嵌入视图
        self.setting_scrollArea.setWidget(self.setting_view)
        # 嵌入滚动画布
        self.setting_vlayout.addWidget(self.setting_scrollArea)

        # 初始化设置配置
        self.init_setting_config()

    # 初始化设置配置
    def init_setting_config(self):
        # 主题模式
        if self.theme_model == "Light":
            self.themem_model_combox.setCurrentIndex(0)
        elif self.theme_model == "Dark":
            self.themem_model_combox.setCurrentIndex(1)
        elif self.theme_model == "Auto":
            self.themem_model_combox.setCurrentIndex(2)

        self.themem_model_combox.currentTextChanged.connect(lambda theme:self.update_theme(theme))

    # 更新主题
    def update_theme(self,theme):
        try:
            if theme == "明亮":
                setTheme(Theme.LIGHT)
                File.modify_json(self.theme_path,"theme_mode","Light")
            elif theme == "黑暗":
                setTheme(Theme.DARK)
                File.modify_json(self.theme_path,"theme_mode","Dark")
            elif theme == "自动":
                setTheme(Theme.AUTO)
                File.modify_json(self.theme_path,"theme_mode","Auto")
        except Exception as a:
            print("更新主题ERROR",a)

    # 更新缩放
    def update_zoom(self,zoom):
        # 关闭
        if not zoom:
            w = Dialog("确认关闭缩放？", "关闭缩放可能会引起一些文本图片等项目的位置大小错乱", self)
            w.yesButton.setText("确认")
            w.cancelButton.setText("取消")

            if w.exec():
                File.modify_json(self.zoom_path, "zoom", zoom)
                InfoBar.warning(
                    title='警告',
                    content="重启程序生效",
                    orient=Qt.Horizontal,
                    isClosable=True,
                    position=InfoBarPosition.TOP,
                    duration=2000,
                    parent=self
                )
            else:
                # 临时阻塞信号
                self.zoom_switch.blockSignals(True)  # 开始阻塞
                self.zoom_switch.setChecked(True)
                self.zoom_switch.blockSignals(False)  # 恢复信号
        else:
            File.modify_json(self.zoom_path, "zoom", zoom)
            InfoBar.warning(
                title='警告',
                content="重启程序生效",
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self
            )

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

    # 更新壁纸引擎
    def update_WallpaperEngine(self,wallpaper):
        # 关闭
        if not wallpaper:
            File.modify_json(self.wallpaper_path, "wallpaper", wallpaper)
            InfoBar.success(
                title='成功',
                content="壁纸引擎已卸载",
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self
            )
            self.player.setVideoOutput(None)
            self.player.stop()
            self.player.setMedia(QMediaContent())

        else:
            File.modify_json(self.wallpaper_path, "wallpaper", wallpaper)
            InfoBar.success(
                title='成功',
                content="壁纸引擎已激活",
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self
            )
            self.activation_WallpaperEngine()


    # 激活壁纸引擎
    def activation_WallpaperEngine(self):
        self.player.setVideoOutput(self.Wallpaper_Engine)  # 设置视频输出
        # 设置媒体源
        media_content = QMediaContent(QUrl.fromLocalFile("无对话.mp4"))
        self.player.setMedia(media_content)
        # 播放视频
        self.player.play()

if __name__ == "__main__":

    # 启用OpenGL渲染
    QApplication.setAttribute(Qt.AA_UseOpenGLES, True)
    QApplication.setAttribute(Qt.AA_UseDesktopOpenGL, True)

    QApplication.setAttribute(Qt.AA_UseSoftwareOpenGL, False)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    # DPI缩放
    if File.read_json(os.getenv('APPDATA')+"\\STD Studio\\Metaverse 4\\Config\\zoom.json").get('zoom'):
        # 启用高DPI缩放
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        # 支持非整数缩放比
        QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)

    app = QApplication([])
    # 主题
    model = File.read_json(os.getenv('APPDATA')+"\\STD Studio\\Metaverse 4\\Config\\theme.json").get('theme_mode')
    if model == "Light":
        setTheme(Theme.LIGHT)
    elif model == "Dark":
        setTheme(Theme.DARK)
    elif model == "Auto":
        setTheme(Theme.AUTO)
    mainWin = MainUI()
    mainWin.show()

    # 壁纸引擎
    if File.read_json(os.getenv('APPDATA') + "\\STD Studio\\Metaverse 4\\Config\\wallpaper.json").get('wallpaper'):
        mainWin.activation_WallpaperEngine()
    sys.exit(app.exec_())