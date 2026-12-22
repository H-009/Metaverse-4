import os
import sys
from ctypes import windll
from random import randint

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication, QPushButton, QMainWindow, QWidget, QLabel
from pygame import mixer

import MusicService
import MusicUI

class MainUI(MusicUI.Ui_MusicPlayer):
    def __init__(self):
        self.play_list_element,self.play_list = None,None
        self.music_play_mode,self.select_playlist = None,None
        self.music_duration_min,self.select_music_name = None,None
        self.lyric_widget,self.thread_play,self.timer_thread = None,None,None

        self.app = QApplication(sys.argv)
        self.Main = QMainWindow()

        self.music_service = MusicService
        self.music = MusicUI.Ui_MusicPlayer()

        # 提前初始化UI
        self.music.setupUi(self.Main)

        #智能适配字体大小
        self.music_service.set_resolution_font(self.music.MusicPlayer_Bottom_Widget, 9, 11,
                                             exclude_widgets=[self.music.music_time_1_Label,self.music.music_time_2_Label,self.music.music_time_text_Label,
                                                              self.music.music_name_Label,self.music.music_lyric_Label])
        self.music_service.set_resolution_font2([self.music.music_name_Label,self.music.music_lyric_Label,
                                                 self.music.music_time_text_Label,self.music.music_time_1_Label,self.music.music_time_2_Label],8,10)

        self.path_config,self.path_database,self.timer = "Config.json","DataBase.json","0:00.000"

        # 读取选择的主题 播放模式 放列表
        self.select_theme = self.music_service.get_json_value_from_file(self.path_config,"select theme")
        self.path_play_mode = self.music_service.get_json_value_from_file(self.path_config,"play mode")
        self.path_playlist = self.music_service.get_json_value_from_file(self.path_config,"select playlist")
        # 构建播放列表
        self.play_list = self.music_service.get_json_value_from_file(self.path_database,self.path_playlist)

        # 主题属性
        self.theme_color = "30,200,150"
        # 播放状态 播放 暂停 写入锁
        self.music_play_state,self.write_lock = True,False

        # 初始化播放器
        mixer.init()

        self.music_buttons = [self.music.set_Button, self.music.details_Button,self.music.song_Button]
        super().__init__()

    # 更新播放列表
    def update_play_list(self):
        self.play_list = self.music_service.get_json_value_from_file(self.path_database,self.path_playlist)

    # 播放模式按钮
    def play_mode(self):
        try:
            self.music_play_mode += 1
            # 归零播放状态
            if self.music_play_mode > 3:
                self.music_play_mode = 1
            if self.music_play_mode == 1:
                self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/random play.png"))
                self.music_service.set_json_value_to_file(self.path_config,"play mode","Random Play")
            elif self.music_play_mode == 2:
                self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/loop play.png"))
                self.music_service.set_json_value_to_file(self.path_config, "play mode", "Loop Play")
            elif self.music_play_mode == 3:
                self.music.state_Button.setIcon(QIcon(":/ico/MusicIco/single loop.png"))
                self.music_service.set_json_value_to_file(self.path_config, "play mode", "Single Loop")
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

    # 更新计时器
    def update_timer(self, time):
        self.timer = time
        self.lyric_widget.update_current_time_str(self.timer)

    # 更新歌词
    def update_lyric(self,model=False):
        try:
            self.music_update_details()

            path_music = self.music_service.get_json_value_from_file(self.path_config,"select music")

            self.timer = "0:00.000"

            lyrics_data = self.music_service.extract_lyrics_from_mp3(self.play_list[self.music_service.find_item_index_by_text(self,path_music)])  # 读取文件
            lyrics_data2 = self.music_service.extract_lyrics_from_mp3(self.play_list[self.music_service.find_item_index_by_text(self,path_music)],2)  # 读取文件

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
                        self.music_service.add_item_json(self.path_database,self.path_playlist,i)
                        # 更新歌曲列表
                        self.music.music_song_ListWidget.addItem(os.path.basename(i)[:-4])
                        QApplication.processEvents()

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
                    self.music_service.add_key_json(self.path_database, os.path.basename(i), [])
                    # 文件夹文件循环
                    for j in os.listdir(i):
                        if j.lower().endswith('.mp3'):
                            # 构建完整路径
                            full_path = os.path.join(i, j).replace('\\', '/')
                            # 复制文件到指定路径（使用完整路径）
                            self.music_service.add_item_json(self.path_database, os.path.basename(i), full_path)
                            # 更新歌曲列表
                            self.music.music_song_ListWidget.addItem(os.path.basename(j)[:-4])
                            QApplication.processEvents()
        except Exception as a:
            print(a)


    # 初始化歌词模块
    def init_lyric_model(self):
        try:
            # 初始化主页歌词模块
            self.lyric_widget = self.music_service.LyricWidget(self.music.music_lyric_Label,scroll_area=self.music.lyric_scrollArea)
            self.lyric_widget.lyricHighlighted.connect(lambda x: self.music.music_lyric_Label.setText(x))
            self.lyric_widget.setGeometry(360, 0, 0, 0)
            self.lyric_widget.set_custom_size(820, 800)
            self.lyric_widget.bind_time_label()

        except Exception as a:
            print("初始化歌词 发生错误", a)

    # 更新画布
    def Music_Update(self, model):
        if model == "Music_Song":
            self.music_service.toggle_buttons(self.music_buttons, self.music.song_Button)
            self.music.Center_StackedWidget.setCurrentIndex(0)
        elif model == "Center_Details":
            self.music_service.toggle_buttons(self.music_buttons, self.music.details_Button)
            self.music.Center_StackedWidget.setCurrentIndex(1)
        elif model == "Center_Set":
            self.music_service.toggle_buttons(self.music_buttons, self.music.set_Button)
            self.music.Center_StackedWidget.setCurrentIndex(2)

    # 更新歌曲进度条
    def music_progress_update(self):
        try:
            # 读取选择的歌曲
            path_music = self.music_service.get_json_value_from_file(self.path_config,"select music")

            # 归零歌曲进度条当前值
            self.music.music_Progressbar.setValue(0)

            # 获取歌曲时长 分钟
            self.music_duration_min = self.music_service.get_duration_mutagen(self.play_list[self.music_service.find_item_index_by_text(self,path_music)])

            # 格式化秒
            music_duration_s = self.music_service.get_duration_mutagen(self.play_list[self.music_service.find_item_index_by_text(self,path_music)],False)
            # 设置进度条最大值
            self.music.music_Progressbar.setMaximum(music_duration_s)
            self.music.music_time_1_Label.setText('0:00')
            self.music.music_time_2_Label.setText(self.music_duration_min)
        except Exception as a:
            print("更新歌曲进度条",a)

    # 更新封面
    def update_cover(self):
        try:
            image = self.music_service.get_mp3_cover(self.play_list[self.music_service.find_item_index_by_text(self,self.music_service.get_json_value_from_file(self.path_config,"select music"))])

            self.music.music_image_Label.setPixmap(image)
            self.music.music_image_Label.setScaledContents(True)
            self.music.details_cover_Label.setPixmap(image)
            self.music.details_cover_Label.setScaledContents(True)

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
                mixer.music.load(self.play_list[self.play_list_element])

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
            files = self.music_service.get_json_value_from_file(self.path_database,self.path_playlist)

            # 处理每个文件
            for i, filename in enumerate(files):
                # 添加项目到列表
                self.music.music_song_ListWidget.addItem(os.path.basename(filename)[:-4])

        except Exception as e:
            print(f"更新歌曲出错: {e}")

    # 更新歌单列表
    def music_update_playlist(self):
        try:

            self.music.music_playlist_ListWidget.clear()

            # 获取文件夹中所有文件和文件夹的名称
            music_playlist_filenames = self.music_service.get_all_keys_from_file(self.path_database)

            for filename in music_playlist_filenames:
                self.music.music_playlist_ListWidget.addItem(os.path.basename(filename))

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
            path_music = self.music_service.get_json_value_from_file(self.path_config,"select music")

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
            # 获取选择的项目
            self.select_music_name = self.music.music_song_ListWidget.currentItem().text()

            # 设置选择的音乐名称
            self.music.music_name_Label.setText(self.select_music_name)
            self.Main.setWindowTitle(self.select_music_name)

            # 写入选择的文件
            self.music_service.set_json_value_to_file(self.path_config,'select music',self.select_music_name)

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

            # 应用更新
            self.play_list = self.music_service.get_json_value_from_file(self.path_database,self.path_playlist)

            self.update_cover()

            # 写入锁 选择歌单后解锁
            if self.write_lock:
                # 写入选择的歌单
                self.music_service.set_json_value_to_file(self.path_config, 'select playlist', self.select_playlist)

            # 写入选择的文件
            self.music_service.set_json_value_to_file(self.path_config, 'select music', self.select_music_name)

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
            mixer.music.load(self.play_list[self.play_list_element]) # 分离播放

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
            # 应用更新
            self.play_list = self.music_service.get_json_value_from_file(self.path_database,self.path_playlist)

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
            file = os.path.basename(self.play_list[self.play_list_element])[:-4]

            # 设置选择的音乐名称
            self.music.music_name_Label.setText(file)
            self.Main.setWindowTitle(file)
            # 写入选择的文件
            self.music_service.set_json_value_to_file(self.path_config,'select music',file)

            # 更新封面
            self.update_cover()

            # 设置要播放的音乐文件路径 线程
            mixer.music.load(self.play_list[self.play_list_element])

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
            self.play_list = self.music_service.get_json_value_from_file(self.path_database ,self.path_playlist)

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
                file = os.path.basename(self.play_list[self.play_list_element])[:-4]

                # 设置选择的音乐名称
                self.music.music_name_Label.setText(file)
                self.Main.setWindowTitle(file)

                # 写入选择的文件
                self.music_service.set_json_value_to_file(self.path_config, 'select music', file)

                # 更新封面
                self.update_cover()

                # 设置要播放的音乐文件路径 线程
                mixer.music.load(self.play_list[self.play_list_element])  # 分离播放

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

                file = os.path.basename(self.play_list[self.play_list_element])[:-4]

                # 设置选择的音乐名称
                self.music.music_name_Label.setText(file)
                self.Main.setWindowTitle(file)

                # 写入选择的文件
                self.music_service.set_json_value_to_file(self.path_config, 'select music', file)

                # 更新封面
                self.update_cover()

                mixer.music.load(self.play_list[self.play_list_element])  # 分离播放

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
                mixer.music.load(self.play_list[self.play_list_element])  # 分离播放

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
        self.thread_play = self.music_service.SliderUpdater(self.music.music_Progressbar,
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

    # 更新详情画布
    def music_update_details(self):
        try:
            # 当前选择的音频
            path_music = self.music_service.get_json_value_from_file(self.path_config, "select music")
            # 获取歌曲标题 艺术家 专辑列表
            general_info = self.music_service.read_mp3_tag_v2(self.play_list[self.music_service.find_item_index_by_text(self,path_music)])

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
            background,background2,background3 = "250,250,250","230,240,235","240,250,245"
        else:
            background,background2,background3 = "30,30,30","19,19,19","38,38,38"

        # 跳过多个类
        set_all_qss(self.music.MusicPlayer_Bottom_Widget,
                    self.music_service.theme(self.theme_color,background,background2,background3),
                    skip_classes=[QPushButton,QLabel],
                    skip_names=[])  # 替换为你想要跳过的类列表

        # 重新设置歌词
        self.update_lyric(model=True)

    # 初始化播放列表
    def init_play_list(self):
        try:
            # 在列表中搜索保存的歌曲
            path_list = self.music_service.find_list_indices(self.music.music_song_ListWidget, self.music_service.get_json_value_from_file(self.path_config, "select music"))
            # 读取第一个搜索结果
            self.play_list_element = path_list[0]

            # 应用更新
            self.play_list = self.music_service.get_json_value_from_file(self.path_database,self.path_playlist)

            # 初始化播放线程
            self.thread_play = self.music_service.SliderUpdater(self.music.music_Progressbar,
                                                               self.music.music_Progressbar.maximum(),
                                                               self.music.music_Progressbar.value(),
                                                               self.music_duration_min)

            # 初始化播放的音乐
            mixer.music.load(self.play_list[self.play_list_element])  # 分离播放
        except Exception as a:
            print("歌曲丢失",a)

    def theme(self,model):
        self.music_service.set_json_value_to_file(self.path_config,"select theme", str(model))
        self.update_theme(model)

    # 自检
    def Inspector(self):
        # 全部键
        key = self.music_service.get_all_keys_from_file(self.path_database)
        # 选择的歌曲
        select_song = self.music_service.get_json_value_from_file(self.path_config, "select music")
        # 选择的歌单
        select_playlist = self.music_service.get_json_value_from_file(self.path_config, "select playlist")
        # 检查整个数据库
        for path in key:
            # 键的全部值
            files = self.music_service.get_json_value_from_file(self.path_database, path)
            # 文件丢失则删除项
            for i, filename in enumerate(files):
                if not os.path.exists(filename):
                    self.music_service.remove_item_from_json_list(self.path_database, path, filename)
                    print("歌曲丢失",filename)
            # 歌单为空则删除键
            if not self.music_service.get_json_value_from_file(self.path_database, path):
                self.music_service.remove_key_from_json(self.path_database,path)
                print("歌单丢失", path)
        # 选择的歌单不存在
        if select_playlist not in key:
            self.music_service.set_json_value_to_file(self.path_config, "select playlist", '')
            self.music_service.set_json_value_to_file(self.path_config, "select music", '')
        # 选择的歌曲不存在
        if select_song != '':
            # 处理路径化的列表
            list_play = []
            for i in self.music_service.get_json_value_from_file(self.path_database, select_playlist):
                list_play.append(os.path.basename(i))
            if select_song + ".mp3" not in list_play:
                self.music_service.set_json_value_to_file(self.path_config,"select music",'')

    # 主窗口
    def MainWindow(self):
        self.Main.setMinimumSize(1250,800) # 设置窗口最小尺寸
        self.Main.setMaximumSize(1250,800) # 设置窗口最大尺寸

        # 自检
        self.Inspector()
        # 更新进度条
        self.music_progress_update()

        # 绑定实时滑动条更新
        self.music.music_Progressbar.sliderMoved.connect(self.music_update_time)
        self.music.music_Progressbar.sliderReleased.connect(self.music_update_time_play)

        # 设置滑动条跳转
        self.music_service.enable_click_to_seek(self.music.music_Progressbar)
        # 更新播放模式按钮
        self.play_update_mode()
        # 初始化歌词模块 防止被更新主题干扰
        self.init_lyric_model()
        # 更新主题
        self.update_theme(self.music_service.str_bool(self.select_theme))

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

        self.music.sun.clicked.connect(lambda :self.theme(True))
        self.music.moon.clicked.connect(lambda :self.theme(False))

        # 列表弹性滚动动画
        self.music_service.ElasticListWidgetScrollAnimator(self.music.music_song_ListWidget)
        self.music_service.ElasticListWidgetScrollAnimator(self.music.music_playlist_ListWidget)

        # 设置自定义窗口
        self.Main.setWindowIcon(QIcon("MusicIco.ico"))
        windll.shell32.SetCurrentProcessExplicitAppUserModelID("Ultra Light Music")
        self.music_service.SimpleDragHelper(self.Main,[self.music.Windows_Widget,self.music.number_Label_3])
        self.Main.setWindowFlags(self.Main.windowFlags() | Qt.FramelessWindowHint)  # 无边框窗口

        # 显示窗口
        self.Main.show()

        # 更新歌曲歌单列表
        self.music_update_playlist()
        self.music_update_song()

        # 更新主页画布
        self.Music_Update("Music_Song")

        self.music_update_homepage()

        # 初始化播放列表
        self.init_play_list()

        # 更新歌词
        self.update_lyric()

        # 添加列表拖入支持
        self.music_service.ListWidgetDragDropHelper(self.music.music_song_ListWidget).filesDropped.connect(lambda file: self.drag_song(file))
        self.music_service.ListWidgetDragDropHelper(self.music.music_playlist_ListWidget).filesDropped.connect(lambda playlist: self.drag_playlist(playlist))

        # 当窗口关闭后会退出程序
        sys.exit(self.app.exec())

if __name__ == '__main__':
    m = MainUI()
    m.MainWindow()