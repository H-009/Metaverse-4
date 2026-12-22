import tkinter as tk
from tkinter import Listbox, Frame, Label, Button, Toplevel, Scale, filedialog, messagebox, Scrollbar
import os
import json
from pygame import mixer
import threading
import time
from ctypes import windll

def get_song_duration(file_path):
    """获取歌曲时长（秒）"""
    try:
        from mutagen import File
        audio = File(file_path)
        if audio and hasattr(audio.info, 'length'):
            return int(audio.info.length)
    except Exception as a:
        print(a)
    return 180

class ModernMusicPlayer:
    def __init__(self, win):
        self.root = win
        self.root.title("Simple Music")
        self.root.geometry("850x550")
        self.root.minsize(650, 450)

        #启用DPI感知
        try:
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception as a:
            print(a)
            try:
                windll.user32.SetProcessDPIAware()
            except Exception as a:
                print(a)
                pass

        # 设置窗口图标
        self.root.iconbitmap("ico.ico")
        windll.shell32.SetCurrentProcessExplicitAppUserModelID("Simple Music")

        # 现代配色方案
        self.colors = {
            'primary': '#0078d4','primary_light': '#e1f5fe',
            'secondary': '#605e5c','background': '#f8f9fa',
            'surface': '#ffffff','text_primary': '#323130',
            'text_secondary': '#605e5c','accent': '#107c10',
            'error': '#d13438'
        }

        # 文件路径配置
        self.path_database = "DataBase.json"

        # 初始化配置
        if not os.path.exists(self.path_database):
            with open(self.path_database, 'w', encoding='utf-8') as f:
                json.dump({
                    "playlist": [],
                    "current_index": -1
                }, f, ensure_ascii=False, indent=4)

        # 播放状态变量
        self.progress_running,self.is_seeking = False, False
        self.is_playing,self.progress_thread = False, None
        self.current_song_index = -1
        self.song_list = []
        self.current_duration = 0
        self.seek_position = 0


        # 初始化播放器
        mixer.init()

        # 创建UI 设置适配DPI缩放的字体
        try:
            dpi = windll.user32.GetDpiForWindow(windll.user32.GetDesktopWindow())
            scale_factor = dpi / 96.0
        except Exception as a:
            print(a)
            scale_factor = 1.0

        self.title_font = ("微软雅黑", int(14 * scale_factor), "bold")
        self.normal_font = ("微软雅黑", int(10 * scale_factor))
        self.small_font = ("微软雅黑", int(8 * scale_factor))

        self.main_frame = Frame(self.root, bg=self.colors['background'])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 顶部标题栏
        self.header_frame = Frame(self.main_frame, bg=self.colors['primary'], height=60)
        self.header_frame.pack(fill=tk.X, pady=(0, 10))
        self.header_frame.pack_propagate(False)

        self.title_label = Label(self.header_frame, text="🎵 Modern Music Player",
                                 font=self.title_font,
                                 bg=self.colors['primary'], fg='white')
        self.title_label.pack(side=tk.LEFT, padx=20, pady=15)

        # 控制按钮
        control_buttons = Frame(self.header_frame, bg=self.colors['primary'])
        control_buttons.pack(side=tk.RIGHT, padx=10, pady=10)

        self.add_song_btn = Button(control_buttons, text="添加歌曲", font=self.normal_font,
                                   bg=self.colors['primary'], fg='white', relief='flat',
                                   command=self.add_songs)
        self.add_song_btn.pack(side=tk.LEFT, padx=5)

        self.info_btn = Button(control_buttons, text="关于", font=self.normal_font,
                               bg=self.colors['primary'], fg='white', relief='flat',
                               command=self.show_about_dialog)
        self.info_btn.pack(side=tk.LEFT, padx=5)

        # 主内容区域
        self.content_frame = Frame(self.main_frame, bg=self.colors['background'])
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        # 左侧歌曲列表区域
        self.left_frame = Frame(self.content_frame, bg=self.colors['background'], width=500)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.left_frame.pack_propagate(False)

        # 右侧控制区域
        self.right_frame = Frame(self.content_frame, bg=self.colors['background'], width=250)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(10, 0))
        self.right_frame.pack_propagate(False)

        # 设置UI组件
        self.setup_song_list()
        self.setup_control_panel()

        # 异步加载数据
        threading.Thread(target=self.async_load_data, daemon=True).start()

    def async_load_data(self):
        """异步加载数据"""
        try:
            self.root.after(0, self.show_loading_message)

            with open(self.path_database, 'r', encoding='utf-8') as f:
                database = json.load(f)
                self.song_list = database.get("playlist", [])
                self.current_song_index = database.get("current_index", -1)
            self.root.after(0, self.batch_update_song_list)

        except Exception as e:
            print(f"加载数据错误: {e}")
            self.root.after(0, lambda: self.hide_loading_message())

    def show_loading_message(self):
        """显示加载提示"""
        if hasattr(self, 'loading_label'):
            return
        self.loading_label = Label(self.song_listbox, text="加载中...",
                                   font=("微软雅黑", 10), fg=self.colors['text_secondary'])
        self.loading_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def hide_loading_message(self):
        """隐藏加载提示"""
        if hasattr(self, 'loading_label'):
            self.loading_label.destroy()
            delattr(self, 'loading_label')

    def batch_update_song_list(self):
        """分批更新歌曲列表"""
        self.song_listbox.delete(0, tk.END)
        if not self.song_list:
            self.hide_loading_message()
            return

        batch_size = 50
        current_batch = 0

        def update_batch():
            nonlocal current_batch
            start_idx = current_batch * batch_size
            end_idx = min((current_batch + 1) * batch_size, len(self.song_list))

            for i in range(start_idx, end_idx):
                song_path = self.song_list[i]
                song_name = os.path.basename(song_path)
                if '.' in song_name:
                    song_name = song_name.rsplit('.', 1)[0]
                self.song_listbox.insert(tk.END, song_name)

            current_batch += 1

            if start_idx < len(self.song_list):
                self.root.after(1, update_batch)
            else:
                self.finalize_song_list_update()

        update_batch()

    def finalize_song_list_update(self):
        """完成歌曲列表更新"""
        self.hide_loading_message()

        if 0 <= self.current_song_index < len(self.song_list):
            self.song_listbox.selection_set(self.current_song_index)
            self.song_listbox.see(self.current_song_index)
            song_path = self.song_list[self.current_song_index]
            song_name = os.path.basename(song_path)
            if '.' in song_name:
                song_name = song_name.rsplit('.', 1)[0]
            self.song_info_label.config(text=song_name)

    def setup_song_list(self):
        """设置歌曲列表"""
        song_container = Frame(self.left_frame, bg=self.colors['surface'],
                               relief='flat', bd=1, highlightthickness=1,
                               highlightcolor='#e1e5e9')
        song_container.pack(fill=tk.BOTH, expand=True)

        song_label = Label(song_container, text="播放列表", font=self.title_font,
                           bg=self.colors['primary_light'], fg=self.colors['primary'])
        song_label.pack(fill=tk.X, padx=10, pady=5)

        song_content = Frame(song_container, bg=self.colors['surface'])
        song_content.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.song_listbox = Listbox(song_content, font=self.normal_font,
                                    bg=self.colors['surface'], fg=self.colors['text_primary'],
                                    selectbackground=self.colors['primary_light'],
                                    selectforeground=self.colors['primary'],
                                    relief='flat', bd=0, highlightthickness=0)

        song_scrollbar = Scrollbar(song_content, orient=tk.VERTICAL,
                                   command=self.song_listbox.yview)
        self.song_listbox.configure(yscrollcommand=song_scrollbar.set)

        self.song_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        song_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.song_listbox.bind('<<ListboxSelect>>', self.on_song_select)
        self.song_listbox.bind('<Double-Button-1>', self.on_double_click_play)

    def setup_control_panel(self):
        """设置控制面板"""
        control_container = Frame(self.right_frame, bg=self.colors['surface'],
                                  relief='flat', bd=1, highlightthickness=1,
                                  highlightcolor='#e1e5e9')
        control_container.pack(fill=tk.BOTH, expand=True)

        # 当前播放信息区域
        now_playing_section = Frame(control_container, bg=self.colors['surface'], height=80)
        now_playing_section.pack(fill=tk.X, padx=20, pady=15)
        now_playing_section.pack_propagate(False)

        now_playing_label = Label(now_playing_section, text="正在播放",
                                  font=("微软雅黑", 9, "bold"),
                                  bg=self.colors['surface'], fg=self.colors['text_secondary'])
        now_playing_label.pack(anchor=tk.W, pady=(5, 0))

        self.song_info_label = Label(now_playing_section, text="未选择歌曲",
                                     font=self.normal_font,
                                     bg=self.colors['surface'], fg=self.colors['text_primary'],
                                     wraplength=180, justify=tk.LEFT, height=2)
        self.song_info_label.pack(anchor=tk.W, pady=(5, 0), fill=tk.X)

        # 进度条区域
        progress_section = Frame(control_container, bg=self.colors['surface'])
        progress_section.pack(fill=tk.X, padx=20, pady=10)
        time_frame = Frame(progress_section, bg=self.colors['surface'])
        time_frame.pack(fill=tk.X)

        self.time_label = Label(time_frame, text="0:00 / 0:00", font=self.small_font,
                                bg=self.colors['surface'], fg=self.colors['text_secondary'])
        self.time_label.pack(side=tk.RIGHT)

        self.progress_slider = Scale(progress_section, from_=0, to=100,
                                     orient=tk.HORIZONTAL, length=200,
                                     showvalue=False, sliderrelief='flat',
                                     bg=self.colors['surface'], highlightthickness=0,
                                     troughcolor='#e1e5e9', activebackground=self.colors['primary'])
        self.progress_slider.pack(fill=tk.X, pady=(5, 0))
        self.progress_slider.set(0)
        self.progress_slider.bind('<ButtonPress-1>', self.on_progress_press)
        self.progress_slider.bind('<ButtonRelease-1>', self.on_progress_release)
        self.progress_slider.bind('<B1-Motion>', self.on_progress_drag)

        # 控制按钮区域
        buttons_section = Frame(control_container, bg=self.colors['surface'])
        buttons_section.pack(fill=tk.X, padx=20, pady=20)

        main_controls = Frame(buttons_section, bg=self.colors['surface'])
        main_controls.pack(expand=True)

        self.prev_btn = Button(main_controls, text="⏮", font=("Segoe UI Symbol", 12),
                               width=3, height=1, bg=self.colors['surface'],
                               fg=self.colors['text_primary'], relief='flat', bd=0,
                               command=self.previous_song)
        self.prev_btn.pack(side=tk.LEFT, padx=5)

        self.play_btn = Button(main_controls, text="▶", font=("Segoe UI Symbol", 14),
                               width=3, height=1, bg=self.colors['primary'], fg='white',
                               relief='flat', bd=0, command=self.toggle_play)
        self.play_btn.pack(side=tk.LEFT, padx=5)

        self.next_btn = Button(main_controls, text="⏭", font=("Segoe UI Symbol", 12),
                               width=3, height=1, bg=self.colors['surface'],
                               fg=self.colors['text_primary'], relief='flat', bd=0,
                               command=self.next_song)
        self.next_btn.pack(side=tk.LEFT, padx=5)

    def stop_progress_update(self):
        """停止进度更新"""
        self.progress_running = False
        if self.progress_thread and self.progress_thread.is_alive():
            self.progress_thread.join(timeout=0.5)

    def on_progress_press(self, event):
        """进度条按下事件"""
        self.is_seeking = True
        self.stop_progress_update()

    def on_progress_drag(self, event):
        """进度条拖动事件"""
        if self.is_seeking and self.song_list:
            seek_pos = self.progress_slider.get()
            elapsed_str = f"{seek_pos // 60}:{seek_pos % 60:02d}"
            duration_str = f"{self.current_duration // 60}:{self.current_duration % 60:02d}"
            self.time_label.config(text=f"{elapsed_str} / {duration_str}")

    def on_progress_release(self, event):
        """进度条释放事件"""
        if not self.is_seeking or not self.song_list:
            return
        try:
            self.seek_position = self.progress_slider.get()
            if self.is_playing:
                mixer.music.stop()
                song_path = self.song_list[self.current_song_index]
                mixer.music.load(song_path)
                mixer.music.play(start=self.seek_position)
                self.start_progress_update(self.seek_position)
        except Exception as e:
            print(e)
        self.is_seeking = False

    def start_progress_update(self, start_time=0):
        """开始进度更新线程"""
        self.stop_progress_update()
        self.progress_running = True

        self.progress_thread = threading.Thread(
            target=self.update_progress,
            args=(start_time,),
            daemon=True
        )
        self.progress_thread.start()

    def update_progress(self, start_time=0):
        """更新进度"""
        base_time = time.time() - start_time

        while self.progress_running and self.is_playing:
            try:
                if not mixer.music.get_busy():
                    if self.progress_running:
                        self.root.after(0, self.next_song)
                    break

                elapsed = int(time.time() - base_time)
                if elapsed > self.current_duration:
                    if self.progress_running:
                        self.root.after(0, self.next_song)
                    break

                self.root.after(0, self._update_progress_ui, elapsed, self.current_duration)
                time.sleep(0.1)

            except Exception as e:
                print(f"进度更新错误: {e}")
                break

    def _update_progress_ui(self, elapsed, duration):
        """更新进度UI"""
        if not self.progress_running or self.is_seeking:
            return
        self.progress_slider.set(elapsed)
        elapsed_str = f"{elapsed // 60}:{elapsed % 60:02d}"
        duration_str = f"{duration // 60}:{duration % 60:02d}"
        self.time_label.config(text=f"{elapsed_str} / {duration_str}")

    def save_data(self):
        """保存数据到数据库"""
        try:
            database = {"playlist": self.song_list,"current_index": self.current_song_index}
            with open(self.path_database, 'w', encoding='utf-8') as f:
                json.dump(database, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"保存数据错误: {e}")

    def add_songs(self):
        """添加歌曲"""
        files = filedialog.askopenfilenames(
            title="选择音乐文件",
            filetypes=[("MP3文件", "*.mp3"), ("所有文件", "*.*")]
        )
        if files:
            self.add_songs_to_playlist(files)

    def add_songs_to_playlist(self, files):
        """添加歌曲到播放列表 - 在添加前检查文件是否存在"""
        try:
            added_count = 0
            for file_path in files:
                # 在添加前检查文件是否存在
                if os.path.exists(file_path):
                    if file_path not in self.song_list:
                        self.song_list.append(file_path)
                        added_count += 1
                else:
                    print(f"文件不存在，跳过: {file_path}")
            if added_count > 0:
                self.save_data()
                self.batch_update_song_list()
                messagebox.showinfo("添加完成", f"成功添加 {added_count} 首歌曲")
            else:
                messagebox.showwarning("添加失败", "没有有效的歌曲文件被添加")

        except Exception as e:
            print(f"添加歌曲错误: {e}")

    def remove_selected_song(self):
        """删除选中的歌曲"""
        selection = self.song_listbox.curselection()
        if selection:
            index = selection[0]
            if index == self.current_song_index:
                self.stop_playback()
            if 0 <= index < len(self.song_list):
                del self.song_list[index]
                if self.current_song_index >= index:
                    self.current_song_index -= 1
                    if self.current_song_index < 0 and self.song_list:
                        self.current_song_index = 0
                    elif not self.song_list:
                        self.current_song_index = -1

            self.save_data()
            self.batch_update_song_list()
            self.update_song_selection()

    def stop_playback(self):
        """停止播放"""
        if self.is_playing:
            mixer.music.stop()
            self.is_playing = False
            self.play_btn.config(text="▶", bg=self.colors['primary'])
            self.stop_progress_update()

    def on_song_select(self, event):
        """歌曲选择事件"""
        selection = self.song_listbox.curselection()
        if selection:
            self.current_song_index = selection[0]
            song_name = self.song_listbox.get(selection[0])
            self.song_info_label.config(text=song_name)
            self.save_data()

    def on_double_click_play(self, event):
        """双击播放"""
        selection = self.song_listbox.curselection()
        if selection:
            self.current_song_index = selection[0]
            self.save_data()
            threading.Thread(target=self._play_selected_song_thread, daemon=True).start()

    def _play_selected_song_thread(self):
        """在单独线程中播放歌曲"""
        self.play_selected_song()

    def play_selected_song(self):
        """播放选中的歌曲"""
        if self.current_song_index == -1 or not self.song_list:
            return
        try:
            self.stop_progress_update()
            if mixer.music.get_busy():
                mixer.music.stop()

            song_path = self.song_list[self.current_song_index]
            self.current_duration = get_song_duration(song_path)
            self.progress_slider.config(to=self.current_duration)
            self.progress_slider.set(0)

            mixer.music.load(song_path)
            mixer.music.play()

            self.is_playing = True
            self.root.after(0, lambda: self.play_btn.config(text="⏸", bg=self.colors['error']))
            self.start_progress_update()

        except Exception as e:
            print(f"播放错误: {e}")
            self.root.after(0, lambda: messagebox.showerror("错误", f"播放失败: {e}"))

    def toggle_play(self):
        """播放/暂停"""
        if not self.song_list or self.current_song_index == -1:
            messagebox.showwarning("警告", "请先选择歌曲")
            return
        if not self.is_playing:
            self.play_selected_song()
        else:
            mixer.music.pause()
            self.is_playing = False
            self.play_btn.config(text="▶", bg=self.colors['primary'])
            self.stop_progress_update()

    def previous_song(self):
        """上一首"""
        if not self.song_list:
            return
        if self.current_song_index > 0:
            self.current_song_index -= 1
        else:
            self.current_song_index = len(self.song_list) - 1
        self.update_song_selection()
        threading.Thread(target=self._play_selected_song_thread, daemon=True).start()

    def next_song(self):
        """下一首"""
        if not self.song_list:
            return
        if self.current_song_index < len(self.song_list) - 1:
            self.current_song_index += 1
        else:
            self.current_song_index = 0
        self.update_song_selection()
        threading.Thread(target=self._play_selected_song_thread, daemon=True).start()

    def update_song_selection(self):
        """更新歌曲选择"""
        self.song_listbox.selection_clear(0, tk.END)
        if 0 <= self.current_song_index < len(self.song_list):
            self.song_listbox.selection_set(self.current_song_index)
            self.song_listbox.see(self.current_song_index)
            song_name = self.song_listbox.get(self.current_song_index)
            self.song_info_label.config(text=song_name)
            self.save_data()

    def show_about_dialog(self):
        """显示关于对话框"""
        about_window = Toplevel(self.root)
        about_window.title("关于 Simple Music")
        about_window.geometry("400x300")

        # 移除可能导致问题的设置
        about_window.resizable(False, False)
        about_window.configure(bg=self.colors['surface'])
        about_window.grab_set()  # 保持模态对话框行为

        # 居中显示
        about_window.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (about_window.winfo_width() // 2)
        y = (self.root.winfo_screenheight() // 2) - (about_window.winfo_height() // 2)
        about_window.geometry(f"+{x}+{y}")

        content_frame = Frame(about_window, bg=self.colors['surface'], padx=30, pady=30)
        content_frame.pack(fill=tk.BOTH, expand=True)

        app_icon = Label(content_frame, text="🎵", font=("Arial", 24), bg=self.colors['surface'])
        app_icon.pack()

        app_title = Label(content_frame, text="Simple Music", font=("微软雅黑", 16, "bold"),
                          bg=self.colors['surface'], fg=self.colors['primary'])
        app_title.pack(pady=(10, 5))

        app_version = Label(content_frame, text="版本 1.1.5", font=("微软雅黑", 10),
                            bg=self.colors['surface'], fg=self.colors['text_secondary'])
        app_version.pack()

        desc_text = """
    一款简易本地音乐播放器
    追求超轻量设计
    Ultra Light Music 分支"""
        desc_label = Label(content_frame, text=desc_text, font=("微软雅黑", 10),
                           bg=self.colors['surface'], fg=self.colors['text_primary'],
                           justify=tk.LEFT)
        desc_label.pack(fill=tk.X, pady=20)

    def cleanup(self):
        """清理资源"""
        self.stop_progress_update()
        if mixer.get_init():
            mixer.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernMusicPlayer(root)

    def on_closing():
        app.cleanup()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()