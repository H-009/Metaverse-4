from PyQt5.QtCore import Qt, QCoreApplication
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication, QPushButton, QMainWindow, QWidget, QLabel
from pygame import mixer

import sys
import os
from random import randint
from ctypes import windll

from MusicPlayer import MusicService,MusicThread,MusicMessageBox,MusicAcrylic,MusicMenu,QtAnimation,MusicLyricWidget,Switch

import MusicUI

class MainUI(MusicUI.Ui_MusicPlayer):
    def __init__(self):
        self.timer_thread = None
        self.thread_play = None
        self.lyric_widget = None
        self.select_playlist = None
        self.music_play_mode = None
        self.play_list = None
        self.play_list_element = None
        self.select_music_name =None
        self.music_select = None
        self.music_duration_min = None

        QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)  # 适应Windows缩放
        self.app = QApplication(sys.argv)
        self.Main = QMainWindow()

        self.music_service = MusicService
        self.music = MusicUI.Ui_MusicPlayer()

        self.Box = MusicMessageBox.Box
        self.music_menu = MusicMenu
        self.music_thread = MusicThread
        self.music_lyric_widget = MusicLyricWidget

        # 提前初始化UI
        self.music.setupUi(self.Main)

        #智能适配字体大小
        self.music_service.set_resolution_font(self.music.MusicPlayer_Bottom_Widget, 9, 11,
                                             exclude_widgets=[self.music.music_time_1_Label,self.music.music_time_2_Label,self.music.music_time_text_Label,
                                                              self.music.music_name_Label,self.music.music_lyric_Label])
        self.music_service.set_resolution_font2([self.music.music_name_Label,self.music.music_lyric_Label,
                                                 self.music.music_time_text_Label,self.music.music_time_1_Label,self.music.music_time_2_Label],8,10)

        self.path_playlist_folder = r"Play List/"
        self.path_config_folder = "Config/"

        # 初始化毫秒计时器
        self.timer = "0:00.000"

        # 桌面路径
        self.path_desktop = os.path.join(os.path.expanduser("~"), 'Desktop')
        # 读取选择播放列表的配置文件
        self.path_playlist = self.music_service.amc_read(self.path_config_folder + "select playlist.amc")
        # 读取选择音乐文件的配置文件
        self.path_music = self.music_service.amc_read(self.path_config_folder + "select music.amc")
        # 读取播放模式的配置文件
        self.path_play_mode = self.music_service.amc_read(self.path_config_folder + "play mode.amc")
        # 读取播放列表的配置文件
        self.path_play_playlist = self.music_service.amc_read(self.path_config_folder + "play playlist.amc")
        # 构建播放列表
        self.play_list = self.music_service.get_all_files(self.path_playlist_folder + self.path_play_playlist)
        # 读取选择的主题
        self.select_theme = self.music_service.amc_read(self.path_config_folder + 'select theme.amc')

        # 初始化自定义控件
        self.switch = Switch.SwitchButton("30,200,150")
        self.switch.toggled.connect(lambda s: self.update_theme(s))
        self.music.gridLayout_10.addWidget(self.switch,1,2)
        self.switch.show()

        self.music.gridLayout_10.addWidget(self.music.play_song_time_Label_3,1,3)

        # 主题属性
        self.theme_color = "30,200,150"
        self.theme_background = "30,30,30"

        # 播放状态 播放 暂停
        self.music_play_state = True
        # 写入锁
        self.write_lock = False

        # 初始化播放器
        mixer.init()

        self.music_center_buttons = [
            self.music.set_Button, self.music.details_Button,self.music.song_Button
        ]
        super().__init__()

    # 更新播放列表
    def update_play_list(self):
        path = self.path_playlist  # 分离
        self.music_service.amc_write(self.path_config_folder + 'play playlist.amc',path)
        self.path_play_playlist = path
        self.play_list = self.music_service.get_all_files(
            self.path_playlist_folder + self.path_play_playlist)

    # 播放模式按钮
    def play_mode(self):
        try:
            self.music_play_mode += 1
            # 归零播放状态
            if self.music_play_mode > 3:
                self.music_play_mode = 1
            if self.music_play_mode == 1:
                self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/random play.png"))
                self.music_service.amc_write(self.path_config_folder + "play mode.amc", "Random Play")
            elif self.music_play_mode == 2:
                self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/loop play.png"))
                self.music_service.amc_write(self.path_config_folder + "play mode.amc", "Loop Play")
            elif self.music_play_mode == 3:
                self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/single loop.png"))
                self.music_service.amc_write(self.path_config_folder + "play mode.amc", "Single Loop")
        except Exception as a:
            print(a)

    # 更新播放模式按钮
    def play_update_mode(self):
        if self.path_play_mode == "Random Play":  # 随机播放
            self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/random play.png"))
            self.music_play_mode = 1
        elif self.path_play_mode == "Loop Play":  # 循环播放
            self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/loop play.png"))
            self.music_play_mode = 2
        elif self.path_play_mode == "Single Loop":  # 单曲循环
            self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/single loop.png"))
            self.music_play_mode = 3

    # 更新热键
    def update_hotkey(self):
        self.music_service.bind_key_to_slot(self.music.MusicPlayer_Bottom_Widget, self.play_music_file, "Space")
        self.music_service.bind_key_to_slot(self.music.MusicPlayer_Bottom_Widget, self.up_music_file,"Up")
        self.music_service.bind_key_to_slot(self.music.MusicPlayer_Bottom_Widget, self.down_music_file,"Down")

    # 更新计时器
    def update_timer(self, time):
        self.timer = time

        self.lyric_widget.update_current_time_str(self.timer)

    # 更新歌词
    def update_lyric(self,model=False):
        try:
            self.music_update_details()

            path_music = self.music_service.amc_read(self.path_config_folder + 'select music.amc')

            self.timer = "0:00.000"

            lyrics_data = self.music_service.extract_lyrics_from_mp3(self.path_playlist_folder + self.path_playlist + '/' + path_music + ".mp3")  # 读取文件
            lyrics_data2 = self.music_service.extract_lyrics_from_mp3(self.path_playlist_folder + self.path_playlist + '/' + path_music + ".mp3",2)  # 读取文件

            # 单行&多行 兼容设置全局样式表
            if model:
                self.lyric_widget.set_lyrics(lyrics_data, self.theme_color, lyrics_data2,model=True)
            else:
                self.lyric_widget.set_lyrics(lyrics_data, self.theme_color,lyrics_data2)


        except Exception as a:
            print(f"更新歌曲歌词函数中发生错误: 变量 {a}")

    # 拖入歌曲
    def drag_song(self, file):
        try:
            # 筛选mp3文件 多个文件
            if file:
                for i in file:
                    if i.lower().endswith('.mp3'):
                        # 复制文件到指定路径
                        self.music_service.copy_file(i, self.path_playlist_folder + self.path_playlist)
                        # 更新歌曲列表
                self.music_update_song()

        except Exception as a:
            print(a)

    # 拖入歌单
    def drag_playlist(self,playlist):
        try:
            for i in playlist:
                # 更新歌单
                self.music.music_playlist_ListWidget.addItem(os.path.basename(i))
                # 复制文件到指定路径
                if os.path.isdir(i):
                    # 清空列表
                    self.music.music_song_ListWidget.clear()
                    # 归零滚动条
                    self.music.music_song_ListWidget.verticalScrollBar().setValue(0)
                    os.makedirs(self.path_playlist_folder + os.path.basename(i))
                    # 文件夹文件循环
                    for j in os.listdir(i):
                        if j.lower().endswith('.mp3'):
                            self.music_service.copy_file(i+'/'+j, self.path_playlist_folder + os.path.basename(i)+ '/' + os.path.basename(j))
                            # 更新歌曲列表
                            self.music.music_song_ListWidget.addItem(os.path.basename(j)[:-4])
                            QApplication.processEvents()
        except Exception as a:
            print(a)

    # 更新动画
    def update_animation(self):
        # 按钮动画
        # 按钮动画
        QtAnimation.ButtonColorAnimator(self.music.EXIT_Button)
        QtAnimation.ButtonColorAnimator(self.music.minimize_Button)
        # 添加按钮边框动画
        QtAnimation.ButtonBorderColorAnimator(self.music.song_Button)
        QtAnimation.ButtonBorderColorAnimator(self.music.details_Button)
        QtAnimation.ButtonBorderColorAnimator(self.music.set_Button)
        # 按钮动画
        QtAnimation.ButtonIconColorAnimator(self.music.play_Button)
        QtAnimation.ButtonIconColorAnimator(self.music.up_Button)
        QtAnimation.ButtonIconColorAnimator(self.music.down_Button)
        QtAnimation.ButtonIconColorAnimator(self.music.state_Button)
        # 堆叠窗口动画
        QtAnimation.StackedWidgetAnimator(self.music.Center_StackedWidget, 150)
        # 列表弹性滚动动画
        QtAnimation.ElasticListWidgetScrollAnimator(self.music.music_song_ListWidget)
        QtAnimation.ElasticListWidgetScrollAnimator(self.music.music_playlist_ListWidget)

    # 初始化歌词模块
    def init_lyric_model(self):
        try:
            # 初始化主页歌词模块
            self.lyric_widget = self.music_lyric_widget.LyricWidget(self.music.music_lyric_Label,scroll_area=self.music.lyric_scrollArea)
            self.lyric_widget.lyricHighlighted.connect(lambda x: self.music.music_lyric_Label.setText(x))
            self.lyric_widget.setGeometry(360, 0, 0, 0)
            self.lyric_widget.set_custom_size(820, 800)
            self.lyric_widget.bind_time_label()

        except Exception as a:
            print("初始化歌词 发生错误", a)

    # 更新画布
    def Music_Update(self, model):
        if model == "Music_Song":
            self.music_service.toggle_buttons(self.music_center_buttons, self.music.song_Button)
            self.music.Center_StackedWidget.setCurrentIndex(0)
        if model == "Center_Details":
            self.music_service.toggle_buttons(self.music_center_buttons, self.music.details_Button)
            self.music.Center_StackedWidget.setCurrentIndex(1)
            self.music_update_details()
        if model == "Center_Set":
            self.music_service.toggle_buttons(self.music_center_buttons, self.music.set_Button)
            self.music.Center_StackedWidget.setCurrentIndex(2)
            self.music_update_set()

    # 更新歌曲进度条
    def music_progress_update(self):
        # 读取选择的歌曲
        path_music = self.music_service.amc_read(self.path_config_folder + 'select music.amc')

        # 归零歌曲进度条当前值
        self.music.music_Progressbar.setValue(0)

        # 获取歌曲时长 分钟
        self.music_duration_min = self.music_service.get_duration_mutagen(
            self.path_playlist_folder + self.path_playlist + '/' +
            path_music + ".mp3")

        # 格式化秒
        music_duration_s = self.music_service.get_duration_mutagen(
            self.path_playlist_folder + self.path_playlist + '/' + path_music + ".mp3",False)
        # 设置进度条最大值
        self.music.music_Progressbar.setMaximum(music_duration_s)

        self.music.music_time_1_Label.setText('0:00')
        self.music.music_time_2_Label.setText(self.music_duration_min)

    # 更新封面
    def update_cover(self):
        try:
            def cover(obj,model=1):
                if model == 1:
                    image = self.music_service.get_mp3_cover(self.path_playlist_folder + self.path_playlist + '/' + self.music_service.amc_read(
                        self.path_config_folder + 'select music.amc') + '.mp3')
                else:
                    image = self.music_service.get_mp3_cover(self.path_playlist_folder + self.path_playlist + '/' + self.music_service.amc_read(
                        self.path_config_folder + 'select music.amc') + '.mp3',40)
                obj.setPixmap(image)
                obj.setScaledContents(True)
                obj.setAlignment(Qt.AlignCenter)

            cover(self.music.music_image_Label,2)
            cover(self.music.details_cover_Label)
        except Exception as a:
            print("更新封面发生错误", a)

    # 更新歌曲播放时长 拖动
    def music_update_time(self):
        try:
            # 停止进度条更新
            self.thread_play.pause()

            # 使用新方法代替滑动条值
            music_duration = self.music_service.format_minutes(self.music.music_Progressbar.value())

            # 设置歌曲时长
            self.music.music_time_1_Label.setText(music_duration)
            self.music.music_time_2_Label.setText(self.music_duration_min)

        except Exception as a:
            print(a)

    # 更新歌曲播放时长 释放
    def music_update_time_play(self):
        try:
            # 停止进度条更新
            self.thread_play.pause()

            # 仅在播放时实现
            if not self.music_play_state:
                # 设置要播放的音乐文件路径 线程
                mixer.music.load(self.path_playlist_folder + self.path_play_playlist + '/' +
                                           self.play_list[self.play_list_element])

                self.music.play_Button.setIcon(QIcon(":/ico/MusicIco/stop.png"))

                # 实现拖动进度条播放音乐
                mixer.music.play(start=self.music.music_Progressbar.value())

                if self.thread_play:  # 如果正在更新进度条
                    self.thread_play.pause()  # 暂停

                # 更新可视化播放器
                self.update_player()

        except Exception as a:
            print(a)

    # 更新歌曲列表
    def music_update_song(self):
        try:

            # 清空列表
            self.music.music_song_ListWidget.clear()

            # 归零滚动条
            self.music.music_song_ListWidget.verticalScrollBar().setValue(0)

            # 获取文件列表
            files = os.listdir(self.path_playlist_folder + self.path_playlist)

            # 处理每个文件
            for i, filename in enumerate(files):

                # 添加项目到列表
                self.music.music_song_ListWidget.addItem(
                    self.music_service.remove_mp3_extension(filename)
                )

        except Exception as e:
            print(f"更新歌曲出错: {e}")

    # 更新歌单列表
    def music_update_playlist(self):
        try:

            self.music.music_playlist_ListWidget.clear()

            # 获取文件夹中所有文件和文件夹的名称
            music_playlist_filenames = os.listdir(self.path_playlist_folder)

            items = 0  # 索引计数器
            for filename in music_playlist_filenames:
                self.music.music_playlist_ListWidget.addItem(filename)

                items += 1

            # 归零滚动条
            self.music.music_playlist_ListWidget.scrollToTop()



        except Exception as a:
            print(a)

    # 更新主页数据
    def music_update_homepage(self):
        try:
            # 更新封面
            self.update_cover()

            # 读取退出之前保存的播放路径
            path_music = self.music_service.amc_read(self.path_config_folder + 'select music.amc')

            # 实时更新歌曲名称
            self.music.music_name_Label.setText(path_music)
            self.Main.setWindowTitle(path_music)

        except Exception as a:
            print("更新主页数据 函数中发生错误", a)

    # 选择歌单列表
    def select_playlist_folder(self):
        try:
            # 获取列表全部项目
            select_playlist_list = self.music.music_playlist_ListWidget.currentItem()
            # 获取选择的项目
            self.select_playlist = select_playlist_list.text()
            # 替换播放列表
            self.path_playlist = self.select_playlist
            # 解锁写入锁
            self.write_lock = True

            # 更新
            self.music_update_song()

        except Exception as a:
            print(a)

    # 选择播放的文件
    def select_music_file(self):
        try:
            # 获取列表全部项目
            select_song_list = self.music.music_song_ListWidget.currentItem()
            # 获取选择的项目
            self.select_music_name = select_song_list.text()
            self.music_select = self.select_music_name + '.mp3'

            # 设置选择的音乐名称
            self.music.music_name_Label.setText(self.select_music_name)
            self.Main.setWindowTitle(self.select_music_name)

            # 写入选择的文件
            self.music_service.amc_write(self.path_config_folder + 'select music.amc',
                                              self.select_music_name)

            index = self.music.Center_StackedWidget.currentIndex()  # 如果页面是设置 则更新设置 调用另一个线程 这个线程没有扫描中
            if index == 0:
                # 更新封面
                self.update_cover()
            elif index == 3:
                # 实时更新设置
                self.music_update_set()
                # 更新封面
                self.update_cover()
                # 更新歌词
                self.update_lyric()

        except Exception as a:
            print("选择播放的文件 函数中发生错误", a)

    # 播放选择的文件
    def list_play_music_file(self):
        try:
            self.select_music_file()

            self.path_play_playlist = self.music_service.amc_read(
                self.path_config_folder + "play playlist.amc")
            # 应用更新
            self.path_play_playlist = self.path_playlist
            self.play_list = self.music_service.get_all_files(
                self.path_playlist_folder + self.path_play_playlist)

            self.update_cover()

            # 设置要播放的音乐文件路径 线程
            mixer.music.load(self.path_playlist_folder + self.path_playlist + '/' + self.music_select)

            # 写入锁 选择歌单后解锁
            if self.write_lock:
                # 写入选择的歌单
                self.music_service.amc_write(self.path_config_folder + 'select playlist.amc',self.select_playlist)

            # 写入选择的文件
            self.music_service.amc_write(self.path_config_folder + 'select music.amc',self.select_music_name)

            # 更新歌曲进度条
            self.music_progress_update()

            # 更新播放列表
            self.update_play_list()
            # 归零选择的元素索引
            self.play_list_element = self.music.music_song_ListWidget.currentRow()

            # 停止进度条更新 线程存在
            if self.thread_play:
                self.thread_play.stop()

            # 设置要播放的音乐文件路径 线程
            mixer.music.load(self.path_playlist_folder + self.path_playlist + '/' +
                                       self.play_list[self.play_list_element]) # 分离播放

            # 播放音乐
            # 在歌曲进度条的值的地方播放
            mixer.music.play(start=self.music.music_Progressbar.value())

            # 更新可视化播放器
            self.update_player()

            self.music_play_state = False
            self.music.play_Button.setIcon(QIcon(":/ico/MusicIco/stop.png"))

            # 更新歌词
            self.update_lyric()

        except Exception as a:
            print(a)

    # 播放按钮
    def play_music_file(self):
        try:
            # 播放
            if self.music_play_state:
                # 播放音乐
                # 在歌曲进度条的值的地方播放 修正误差
                mixer.music.play(start=self.music.music_Progressbar.value())

                # 更新可视化播放器
                self.update_player()

                self.music_play_state = False
                self.music.play_Button.setIcon(QIcon(":/ico/MusicIco/stop.png"))

            # 暂停
            else:
                self.thread_play.pause()
                mixer.music.pause()  # 停止监测线程
                # 结束播放
                self.music_play_state = True
                self.music.play_Button.setIcon(QIcon(":/ico/MusicIco/play.png"))

        except Exception as a:
            print("播放按钮 函数中发生错误", a)

    # 上一首按钮
    def up_music_file(self):
        try:
            self.path_play_playlist = self.music_service.amc_read(
                self.path_config_folder + "play playlist.amc")
            # 应用更新
            self.path_play_playlist = self.path_playlist
            self.play_list = self.music_service.get_all_files(
                self.path_playlist_folder + self.path_play_playlist)

            if self. thread_play:
                # 停止进度条更新
                self.thread_play.stop()

            if self.timer_thread:
                self.timer_thread.pause()

            # 上一索引
            self.play_list_element -= 1
            if self.play_list_element == -1:
                self.play_list_element = len(self.play_list) - 1

            # 去掉元素的后缀
            file = self.music_service.remove_mp3_extension(self.play_list[self.play_list_element])

            # 设置选择的音乐名称
            self.music.music_name_Label.setText(file)
            self.Main.setWindowTitle(file)
            # 写入选择的文件
            self.music_service.amc_write(self.path_config_folder + 'select music.amc', file)

            # 更新封面
            self.update_cover()

            # 设置要播放的音乐文件路径 线程
            mixer.music.load(self.path_playlist_folder + self.path_play_playlist + "/" + self.play_list[self.play_list_element])

            # 模拟播放按钮播放
            self.music_play_state = True
            # 更新并归零进度条
            self.music_progress_update()
            self.play_music_file()

            # 更新歌词
            self.update_lyric()

        except Exception as a:
            print("上一首按钮函数 发生错误", a)

    # 下一首
    def down_music_file(self):
        try:
            # 应用更新
            self.path_play_playlist = self.path_playlist
            self.play_list = self.music_service.get_all_files(self.path_playlist_folder + self.path_playlist)

            # 随机播放 下一首索引随机
            if self.music_play_mode == 1:

                if self.thread_play:
                    # 停止进度条更新
                    self.thread_play.stop()

                self.play_list_element += randint(1, 30)  # 1-列表最大

                if self.play_list_element >= len(self.play_list):
                    # 计算第二次循环的索引
                    self.play_list_element = self.play_list_element % len(self.play_list)

                # 去掉元素的后缀
                file = self.music_service.remove_mp3_extension(self.play_list[self.play_list_element])

                # 设置选择的音乐名称
                self.music.music_name_Label.setText(file)
                self.Main.setWindowTitle(file)

                # 写入选择的文件
                self.music_service.amc_write(self.path_config_folder + 'select music.amc', file)

                # 更新封面
                self.update_cover()

                # 设置要播放的音乐文件路径 线程
                mixer.music.load(self.path_playlist_folder + self.path_play_playlist + '/' +
                                           self.play_list[self.play_list_element])  # 分离播放

                # 模拟播放按钮播放
                self.music_play_state = True
                # 更新并归零进度条
                self.music_progress_update()
                self.play_music_file()

            # 循环播放 无限循环
            elif self.music_play_mode == 2:

                if self.thread_play:
                    # 停止进度条更新
                    self.thread_play.stop()

                self.play_list_element += 1
                if self.play_list_element == len(self.play_list):
                    self.play_list_element = 0

                file = self.music_service.remove_mp3_extension(self.play_list[self.play_list_element])

                # 设置选择的音乐名称
                self.music.music_name_Label.setText(file)
                self.Main.setWindowTitle(file)

                # 写入选择的文件
                self.music_service.amc_write(self.path_config_folder + 'select music.amc', file)

                # 更新封面
                self.update_cover()

                mixer.music.load(self.path_playlist_folder + self.path_play_playlist + '/' +
                                           self.play_list[self.play_list_element])  # 分离播放

                # 模拟播放按钮播放
                self.music_play_state = True
                # 更新并归零进度条
                self.music_progress_update()
                self.play_music_file()

            # 单曲循环 无限循环一首
            elif self.music_play_mode == 3:

                if self.thread_play:
                    # 停止进度条更新
                    self.thread_play.stop()

                # 更新封面
                self.update_cover()

                # 设置要播放的音乐文件路径 线程
                mixer.music.load(self.path_playlist_folder + self.path_play_playlist + '/' +
                                           self.play_list[self.play_list_element])  # 分离播放

                # 模拟播放按钮播放
                self.music_play_state = True
                # 更新并归零进度条
                self.music_progress_update()
                self.play_music_file()

            if self.timer_thread:
                self.timer_thread.pause()

            self.update_lyric()

        except Exception as a:
            print(a)

    # 更新可视播放器
    def update_player(self):
        self.thread_play = self.music_thread.SliderUpdater(self.music.music_Progressbar,
                                                           self.music.music_Progressbar.maximum(),
                                                           self.music.music_Progressbar.value(),
                                                           self.music_duration_min)
        self.thread_play.update_slider.connect(self.music.music_Progressbar.setValue)  # 绑定信号到进度条
        self.thread_play.update_label.connect(self.music.music_time_1_Label.setText)
        self.thread_play.update_label2.connect(self.music.music_time_2_Label.setText)
        # 连接时间监控
        self.thread_play.next.connect(self.down_music_file)
        # 绑定高精度计时器
        self.thread_play.update.connect(lambda x: self.update_timer(x))
        self.thread_play.start()

    # 更新设置画布按钮
    def music_update_set(self):
        try:
            # 更新统计信息
            # 获取播放时间
            play_song_time = self.music_service.format_seconds(
                self.music_service.ams_read(self.path_config_folder+"song time.ams"))
            self.music.play_song_time_Label.setText(f"播放时间 {play_song_time}")
        except Exception as a:
            print(a)

    # 删除列表歌曲
    def delete_listwidget_song(self):
        box1 = self.Box.del_song(self.music.MusicPlayer_Bottom_Widget)
        if box1:
            # 获取当前选中的项
            currentItem = self.music.music_song_ListWidget.currentItem()
            select_song_list = self.music.music_song_ListWidget.currentItem()
            select_music_name = select_song_list.text()
            music_select = self.path_playlist_folder + self.path_play_playlist + "/" + select_music_name + '.mp3'
            if currentItem:
                # 删除的时当前播放的
                if currentItem.text() == os.path.splitext(self.play_list[self.play_list_element])[0]:
                    # 播放下一首 防止文件被占用
                    self.down_music_file()
                # 删除选中的项
                self.music.music_song_ListWidget.takeItem(self.music.music_song_ListWidget.row(currentItem))
                self.music_service.delete_file(music_select)  # 删除该文件的所有缓存
                # 更新播放列表
                self.update_play_list()
                del currentItem
                self.music_update_song()

    # 删除列表歌单
    def delete_listwidget_playlist(self):
        box1 = self.Box.del_playlist(self.music.MusicPlayer_Bottom_Widget)
        if box1:
            # 获取当前选中的项
            currentItem = self.music.music_playlist_ListWidget.currentItem()
            select_playlist_list = self.music.music_playlist_ListWidget.currentItem()
            select_music_name = select_playlist_list.text()
            music_select = self.path_playlist_folder + select_music_name
            if currentItem:
                # 删除选中的项
                self.music.music_playlist_ListWidget.takeItem(self.music.music_playlist_ListWidget.row(currentItem))
                self.music_service.delete_folder(music_select)
                del currentItem
                self.music_update_playlist()

    # 更新详情画布
    def music_update_details(self):
        try:
            # 当前选择的音频
            path_music = self.music_service.amc_read(self.path_config_folder + 'select music.amc')

            # 获取歌曲标题 艺术家 专辑列表
            general_info = self.music_service.read_mp3_tag_v2(
                self.path_playlist_folder + self.path_playlist + '/' + path_music + '.mp3')

            self.music.music_title_Label_2.setText(general_info[0])
            self.music.music_artist_Label_2.setText(general_info[1])
            self.music.music_album_Label_2.setText(general_info[2])


        except Exception as a:
            print(a)

    # 更新主题
    def update_theme(self,model):
        # 遍历并应用样式表
        def set_all_qss(widget, qss_style, skip_names=None, skip_classes=None):
            """
            为所有子控件设置QSS样式，支持跳过指定对象名称和类

            Args:
                widget: 根控件
                qss_style: QSS样式字符串
                skip_names: 要跳过的对象名称列表（支持字符串或列表）
                skip_classes: 要跳过的控件类列表
            """
            # 标准化参数
            skip_names = skip_names or []
            skip_classes = skip_classes or []

            if isinstance(skip_names, str):
                skip_names = [skip_names]
            if isinstance(skip_classes, type):
                skip_classes = [skip_classes]
            # 检查是否应该跳过当前控件
            skip_current = False
            # 检查对象名称
            if skip_names and widget.objectName() in skip_names:
                skip_current = True
            # 检查控件类
            if not skip_current and skip_classes and any(isinstance(widget, cls) for cls in skip_classes):
                skip_current = True
            # 如果不跳过，则设置样式
            if not skip_current:
                widget.setStyleSheet(qss_style)

            # 递归处理子控件
            for child in widget.children():
                if isinstance(child, QWidget):
                    set_all_qss(child, qss_style, skip_names, skip_classes)

        if model:
            background = "250,250,250"
            background2 = "230,240,235"
            background3 = "240,250,245"
        else:
            background = "30,30,30"
            background2 = "19,19,19"
            background3 = "38,38,38"

        # 跳过多个类
        set_all_qss(self.music.MusicPlayer_Bottom_Widget,
                    MusicAcrylic.Theme.theme(self.theme_color,background,background2,background3),
                    skip_classes=[QPushButton,QLabel],
                    skip_names=[])  # 替换为你想要跳过的类列表

        # 重新设置歌词
        self.update_lyric(model=True)

    # 初始化播放列表
    def init_play_list(self):
        try:
            # 读取保存的歌曲
            path_music = self.music_service.amc_read(self.path_config_folder + 'select music.amc')

            # 更新选择歌单
            self.path_play_playlist = self.music_service.amc_read(self.path_config_folder + 'select playlist.amc')

            # 在列表中搜索歌曲
            path_list = self.music_service.find_list_indices(self.music.music_song_ListWidget, path_music)

            # 读取第一个搜索结果
            self.play_list_element = path_list[0]

            # 应用更新
            self.play_list = self.music_service.get_all_files(self.path_playlist_folder + self.path_play_playlist)
            # 初始化播放线程
            self.thread_play = self.music_thread.SliderUpdater(self.music.music_Progressbar,
                                                               self.music.music_Progressbar.maximum(),
                                                               self.music.music_Progressbar.value(),
                                                               self.music_duration_min)

            # 初始化播放的音乐
            mixer.music.load(self.path_playlist_folder + self.path_playlist + '/' +
                                       self.play_list[self.play_list_element])  # 分离播放
        except Exception as a:
            print(a)

    # 主窗口
    def MainWindow(self):
        self.Main.setMinimumSize(1250,800) # 设置窗口最小尺寸
        self.Main.setMaximumSize(1250,800) # 设置窗口最大尺寸

        # 更新进度条
        self.music_progress_update()

        # 绑定实时滑动条更新
        self.music.music_Progressbar.sliderMoved.connect(self.music_update_time)
        self.music.music_Progressbar.sliderReleased.connect(self.music_update_time_play)

        # 设置滑动条跳转
        self.music_service.enable_click_to_seek(self.music.music_Progressbar)

        # 更新播放模式按钮
        self.play_update_mode()

        # 更新热键
        self.update_hotkey()

        # 初始化歌词模块 防止被更新主题干扰
        self.init_lyric_model()

        # 更新主题
        self.update_theme(self.switch.isOn())

        # 更新歌词
        self.update_lyric()

        # 控件优化处理
        # 断掉按钮的默认键盘捕捉 滚动画布的左右键 滑动条的方向键响应
        self.music_service.disable_button_keyboard_capture(self.music.MusicPlayer_Bottom_Widget)
        self.music_service.install_slider_filter(self.music.music_Progressbar)

        # 禁用滑动条的鼠标滑轮操作
        self.music.music_Progressbar.wheelEvent = lambda event: event.ignore()

        # 绑定画布按钮
        self.music.details_Button.clicked.connect(lambda: self.Music_Update("Center_Details"))
        self.music.set_Button.clicked.connect(lambda: self.Music_Update("Center_Set"))
        self.music.song_Button.clicked.connect(lambda: self.Music_Update("Music_Song"))

        # 绑定开始 播放按钮
        self.music.play_Button.clicked.connect(self.play_music_file)

        # 绑定上一首 下一首按钮
        self.music.up_Button.clicked.connect(self.up_music_file)
        self.music.down_Button.clicked.connect(self.down_music_file)

        # 绑定播放模式按钮
        self.music.state_Button.clicked.connect(self.play_mode)

        # 绑定歌曲列表单击双击按钮
        self.music.music_song_ListWidget.itemDoubleClicked.connect(self.list_play_music_file)
        # 绑定歌单列表双击按钮
        self.music.music_playlist_ListWidget.clicked.connect(self.select_playlist_folder)


        # 连接歌曲列表菜单信号
        music_menu_signals_song = self.music_menu.setup_listwidget_context_menu(self.music.music_song_ListWidget)
        music_menu_signals_song.song_play.connect(self.list_play_music_file)
        music_menu_signals_song.song_update.connect(self.music_update_song)
        music_menu_signals_song.song_del.connect(self.delete_listwidget_song)

        # 连接歌单列表菜单信号
        music_menu_signals_playlist = self.music_menu.setup_listwidget_context_menu_playlist(self.music.music_playlist_ListWidget)
        music_menu_signals_playlist.playlist_skip.connect(self.select_playlist_folder)
        music_menu_signals_playlist.playlist_update.connect(self.music_update_playlist)
        music_menu_signals_playlist.playlist_del.connect(self.delete_listwidget_playlist)

        # 更新动画
        self.update_animation()

        # 设置图标
        self.Main.setWindowIcon(QIcon("MusicIco.ico"))
        windll.shell32.SetCurrentProcessExplicitAppUserModelID("Light Music")

        # 设置自定义窗口
        self.music_service.SimpleDragHelper(self.Main,[self.music.Windows_Widget,self.music.number_Label_3])

        self.Main.setWindowFlags(self.Main.windowFlags() | Qt.FramelessWindowHint)  # 无边框窗口
        self.Main.setAttribute(Qt.WA_TranslucentBackground)  # 透明背景

        # 显示窗口
        self.Main.show()

        # 更新主页画布
        self.Music_Update("Music_Song")

        self.music_update_homepage()

        # 更新歌曲歌单列表
        self.music_update_playlist()
        self.music_update_song()

        # 初始化播放列表
        self.init_play_list()

        # 添加列表拖入支持
        self.music_service.ListWidgetDragDropHelper(self.music.music_song_ListWidget).filesDropped.connect(lambda file: self.drag_song(file))
        self.music_service.ListWidgetDragDropHelper(self.music.music_playlist_ListWidget).filesDropped.connect(lambda playlist: self.drag_playlist(playlist))

        # 当窗口关闭后会退出程序
        sys.exit(self.app.exec())

if __name__ == '__main__':
    m = MainUI()
    m.MainWindow()