import math
import os
import time
from concurrent.futures import ThreadPoolExecutor

from PyQt5.QtCore import QThread, pyqtSignal, QMutex, QMutexLocker, QElapsedTimer, QObject
from PyQt5.QtWidgets import QLabel

from . import MusicService


#更新进度条 毫秒级高精度计时器
class SliderUpdater(QThread):
    update_slider = pyqtSignal(int)  # 更新滑动条信号
    update_label = pyqtSignal(str)  # 新增：更新标签信号
    update_label2 = pyqtSignal(str)  # 新增：更新标签信号
    next = pyqtSignal()
    update = pyqtSignal(str)

    def __init__(self, slider, max_value, min_v,max_s):
        super().__init__()
        self.music_service = MusicService

        self.current_value = self.music_service.format_minutes(min_v)
        self.slider = slider
        self.max_value = max_value
        self.min = min_v
        self.max_s = max_s


        # 初始化滑动条范围
        self.slider.setMinimum(0)
        self.slider.setMaximum(max_value)

        self.timer = QElapsedTimer() #高精度计时器

        # 线程安全控制
        self.mutex = QMutex()
        self._is_paused = False  # 私有变量 + 线程锁保护

    def stop(self):
        """暂停线程（线程安全）"""
        self.slider.setValue(0)
        with QMutexLocker(self.mutex):
            self._is_paused = True

    def pause(self):
        """暂停线程（线程安全）"""
        with QMutexLocker(self.mutex):
            self._is_paused = True

    def resume(self):
        """恢复线程（线程安全）"""
        with QMutexLocker(self.mutex):
            self._is_paused = False

    def run(self):
        try:
            current_value = self.min  # 假设是秒，从 min 开始
            if current_value == 0:
                current_value = 1

            max_value = self.max_value
            max_s = self.max_s

            last_update_time = 0  # 上一次触发更新的时间点
            update_interval_ms = 1000  # 每 1000ms（1秒）更新一次

            # 计时器先不启动，等到第一次非暂停时再启动
            timer_started = False

            while current_value <= max_value:
                with QMutexLocker(self.mutex):
                    is_paused = self._is_paused

                if not is_paused:
                    if not timer_started:
                        self.timer.start()  # ✅ 第一次进入运行状态时，启动计时器
                        timer_started = True
                        last_update_time = self.timer.elapsed()  # 初始化为当前时间

                    current_time_ms = self.timer.elapsed()

                    if current_time_ms - last_update_time >= update_interval_ms:
                        self.update_slider.emit(current_value)
                        self.current_value = self.music_service.format_minutes(current_value)
                        self.update_label.emit(self.current_value)
                        self.update_label2.emit(max_s)

                        MusicService.process_ams_file("Config/Statistics/player song time.ams", 1)

                        if self.current_value == max_s:
                            self.next.emit()
                            self.update_label.emit("0:00")
                            self.update_label.emit("0:00")
                            print("匹配成功")

                        current_value += 1
                        last_update_time = current_time_ms

                    elapsed_since_last_update = current_time_ms - last_update_time
                    self.update.emit(f"{self.current_value}.{elapsed_since_last_update:03d}")

                    QThread.msleep(1)

                else:
                    # 暂停时，确保计时器不要误导，可以重置标志位或直接不操作计时器
                    if timer_started:
                        # 可选：暂停时可以选择不修改任何计时逻辑
                        pass
                    QThread.msleep(10)

        except Exception as a:
            print(f"run() 异常: {a}")

class LabelUpdateThread(QThread):
    """
    标签批量更新线程
    功能：安全批量设置QLabel控件的文本
    参数：label_text_pairs - 包含(QLabel对象, 文本)的元组列表
    """
    # 定义更新标签的信号（参数类型：QLabel, str）
    update_pyqtSignal = pyqtSignal(QLabel, str)

    # 可选：完成信号
    finished_pyqtSignal = pyqtSignal()

    def __init__(self, label_text_pairs, parent=None):
        super().__init__(parent)
        self.label_text_pairs = label_text_pairs

    def run(self):
        """线程执行主逻辑"""
        try:
            for label, text in self.label_text_pairs:
                # 通过信号发送到主线程执行UI更新
                self.update_pyqtSignal.emit(label, str(text))

            # 发送完成信号（可选）
            self.finished_pyqtSignal.emit()
        except Exception as e:
            print(f"线程执行异常: {str(e)}")

class FileWriteThread(QThread):
    """
    文件写入线程（专为music_service.write_to_line定制）
    功能：安全执行重复的文件写入操作
    信号：
        progress_updated - 进度更新(int)
        write_complete - 单次写入完成(file_path, line_num, value)
        finished_all - 所有操作完成
        error_occurred - 错误信号(str)
    """
    progress_updated = pyqtSignal(int)
    write_complete = pyqtSignal(str, int, str)  # 文件路径, 行号, 写入值
    finished_all = pyqtSignal()
    error_occurred = pyqtSignal(str)

    def __init__(self, music_service, base_path, playlist_path, operations,
                 ui,general_info,file_list,path_desktop,path_playlist,path_cover,update,parent=None):
        """
        参数：
            music_service: 音乐服务对象
            base_path: 基础路径(path_info)
            playlist_path: 播放列表路径(path_playlist)
            operations: 写入操作列表 [(行号, 文件名, 值), ...]
        """
        super().__init__(parent)
        self.music_service = music_service
        self.base_path = base_path
        self.playlist_path = playlist_path
        self.operations = operations
        self.music = ui
        self.general_info = general_info
        self.file_list = file_list
        self.path_cover = path_cover
        self.path_playlist = path_playlist
        self.path_desktop = path_desktop
        self.update = update

    def run(self):
        try:
            total = len(self.operations)
            for i, (line_num, music_file, value) in enumerate(self.operations):
                # 构建完整文件路径
                file_path = f"{self.base_path}{self.playlist_path}/{music_file}.ami"

                # 执行写入操作
                self.music_service.write_to_line(file_path, line_num, value)

                # 发送完成信号
                self.write_complete.emit(file_path, line_num, value)
                self.progress_updated.emit(int((i + 1) / total * 100))


            self.music.music_title_Label.setText(self.general_info[0])
            self.music.music_artist_Label.setText(self.general_info[1])
            self.music.music_album_Label.setText(self.general_info[2])

            self.music.music_song_name_Label.setText(self.file_list[0])
            self.music.music_size_Label.setText(self.file_list[1])
            self.music.music_song_path_Label.setText(self.file_list[2])
            self.music.music_create_time_Label.setText(self.file_list[3])
            self.music.music_modify_time_Label.setText(self.file_list[4])
            self.music.music_duration_second_Label.setText(self.file_list[5])
            self.music.music_duration_minute_Label.setText(self.file_list[6])
            self.music.music_type_Label.setText(self.file_list[7])
            self.music.music_codec_Label.setText(self.file_list[8])
            self.music.music_bit_Label.setText(self.file_list[9])
            self.music.music_sampling_Label.setText(self.file_list[10])
            self.music.music_pass_Label.setText(self.file_list[11])
            self.music.music_cover_path_Label, "封面路径：" + self.path_cover + self.path_playlist+"/" + self.file_list[12] + '.png'
            self.music.music_desktop_path_Label.setText("桌面路径：" + self.path_desktop)

            self.music.music_album_Label.setText(self.general_info[2])


            self.finished_all.emit()

        except Exception as e:
            self.error_occurred.emit(f"写入失败: {str(e)}")

class FolderServicePlus(QObject):
    status_updated = pyqtSignal(str)
    progress_updated = pyqtSignal(int)  # 新增进度信号
    _stop_flag = False
    _mutex = QMutex()

    def __init__(self, folder_path, c, parent=None):
        super().__init__(parent)
        self.folder_path = os.path.normpath(folder_path)
        self.c = c
        self.max_workers = min(32, (os.cpu_count() or 1) + 4)  # 动态线程数

    def stop(self):
        """安全停止扫描"""
        self._mutex.lock()
        self._stop_flag = True
        self._mutex.unlock()

    def _should_stop(self):
        """检查停止标志"""
        self._mutex.lock()
        flag = self._stop_flag
        self._mutex.unlock()
        return flag

    def run(self):
        """优化的扫描执行函数"""
        self.status_updated.emit(f"{self.c}计算中...")
        start_time = time.time()

        try:
            # 1. 预扫描获取文件总数（用于进度计算）
            total_files = 0
            for _, _, files in os.walk(self.folder_path):
                if self._should_stop():
                    self.status_updated.emit(f"{self.c}已取消")
                    return
                total_files += len(files)

            # 2. 多线程并行扫描
            total_size = 0
            processed_files = 0
            progress_interval = max(1, total_files // 100)  # 进度更新间隔

            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = []
                for root, _, files in os.walk(self.folder_path):
                    if self._should_stop():
                        break

                    for filename in files:
                        file_path = os.path.join(root, filename)
                        futures.append(executor.submit(self._get_file_size, file_path))

                for future in futures:
                    if self._should_stop():
                        break

                    total_size += future.result()
                    processed_files += 1

                    # 按间隔更新进度（避免频繁信号发射）
                    if processed_files % progress_interval == 0:
                        progress = int((processed_files / total_files) * 100)
                        self.progress_updated.emit(progress)

            if not self._should_stop():
                elapsed = time.time() - start_time
                size_str = self._format_size(total_size)
                self.status_updated.emit(f"{self.c}{size_str}")

        except Exception as e:
            self.status_updated.emit(f"{self.c}错误: {str(e)}")

    def _get_file_size(self, file_path):
        """线程安全获取文件大小"""
        try:
            return os.path.getsize(file_path) if os.path.isfile(file_path) else 0
        except:
            return 0  # 忽略权限错误等问题

    def _format_size(self, size_bytes):
        """优化的大小格式化"""
        if size_bytes == 0:
            return "0B"
        units = ("B", "KB", "MB", "GB", "TB")
        i = min(4, int(math.log(max(1, size_bytes), 1024)))
        return f"{size_bytes / 1024 ** i:.2f} {units[i]}"

class FolderServicePlusRealTime(QObject):
    status_updated = pyqtSignal(str)
    progress_updated = pyqtSignal(int)  # 新增进度信号
    _stop_flag = False
    _mutex = QMutex()

    def __init__(self, folder_path, c, parent=None):
        super().__init__(parent)
        self.folder_path = os.path.normpath(folder_path)
        self.c = c
        self.max_workers = min(32, (os.cpu_count() or 1) + 4)  # 动态线程数

    def stop(self):
        """安全停止扫描"""
        self._mutex.lock()
        self._stop_flag = True
        self._mutex.unlock()

    def _should_stop(self):
        """检查停止标志"""
        self._mutex.lock()
        flag = self._stop_flag
        self._mutex.unlock()
        return flag

    def run(self):
        """优化的扫描执行函数"""
        start_time = time.time()

        try:
            # 1. 预扫描获取文件总数（用于进度计算）
            total_files = 0
            for _, _, files in os.walk(self.folder_path):
                if self._should_stop():
                    self.status_updated.emit(f"{self.c}已取消")
                    return
                total_files += len(files)

            # 2. 多线程并行扫描
            total_size = 0
            processed_files = 0
            progress_interval = max(1, total_files // 100)  # 进度更新间隔

            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = []
                for root, _, files in os.walk(self.folder_path):
                    if self._should_stop():
                        break

                    for filename in files:
                        file_path = os.path.join(root, filename)
                        futures.append(executor.submit(self._get_file_size, file_path))

                for future in futures:
                    if self._should_stop():
                        break

                    total_size += future.result()
                    processed_files += 1

                    # 按间隔更新进度（避免频繁信号发射）
                    if processed_files % progress_interval == 0:
                        progress = int((processed_files / total_files) * 100)
                        self.progress_updated.emit(progress)

            if not self._should_stop():
                elapsed = time.time() - start_time
                size_str = self._format_size(total_size)
                self.status_updated.emit(f"{self.c}{size_str}")

        except Exception as e:
            self.status_updated.emit(f"{self.c}错误: {str(e)}")

    def _get_file_size(self, file_path):
        """线程安全获取文件大小"""
        try:
            return os.path.getsize(file_path) if os.path.isfile(file_path) else 0
        except:
            return 0  # 忽略权限错误等问题

    def _format_size(self, size_bytes):
        """优化的大小格式化"""
        if size_bytes == 0:
            return "0B"
        units = ("B", "KB", "MB", "GB", "TB")
        i = min(4, int(math.log(max(1, size_bytes), 1024)))
        return f"{size_bytes / 1024 ** i:.2f} {units[i]}"
