import tkinter as tk

# from tkinter import ttk
import ttkbootstrap as ttk

# import ttkbootstrap.constants as bscon
import subprocess, sys, ctypes, os, math
import threading

import core.com_ini as com_ini


class AppTools:
    def __init__(self):
        pass

    def adjust_combobox_width(self, combobox):
        # 获取所有选项
        values = combobox["values"]
        # 计算最长选项的长度
        max_length = max(len(str(value)) for value in values)
        # 计算新的宽度，最长选项长度倍数并向下取整
        new_width = math.floor(max_length * 1.4)
        # 设置 Combobox 的宽度以适应最长选项
        combobox.config(width=new_width)

    def restore_combobox_width(self, event):
        # 恢复 Combobox 的原始宽度
        self.ch_funcs_box.config(width=self.ch_funcs_width)

        com_ini.ini_set("settings", "select_ch_func", str(self.ch_funcs_box.current()))


class SerialGuiTools:
    def __init__(self):
        pass

    def com_settings2(self, frame):
        """ip, output, log"""
        # ip =============================
        self.ip_var = tk.StringVar()
        self.ip_entry = ttk.Combobox(
            frame,
            value=self.settings.serial_ip,
            textvariable=self.ip_var,
            width=12,
            state="readonly",
        )
        self.ip_entry.pack(side=tk.LEFT, padx=5)
        if self.sd.get("var.app_index") == 1:
            self.ip_var.set(self.settings.serial_ip[0])
        else:
            self.ip_var.set(self.settings.serial_ip[self.index + 1])
        self.ip_entry.bind("<<ComboboxSelected>>", lambda event: self.up_ip())
        # output =============================
        self.var_output = tk.IntVar(value=com_ini.ini_read("settings", "var_output", 1))
        self.output_check = ttk.Checkbutton(
            frame,
            text="显示",
            variable=self.var_output,
            # command=lambda: com_ini.ini_set(
            #     "settings", "var_output", str(self.var_output.get())
            # ),
        )
        self.output_check.pack(side=tk.LEFT, padx=5)
        # log =============================
        self.var_log = tk.IntVar(value=0)
        ttk.Checkbutton(frame, text="日志", variable=self.var_log).pack(
            side=tk.LEFT, padx=5
        )

    def output_bg_color(self, color=None):
        """改变output_box背景颜色"""
        if color == None:
            self.output_area.config(bg=self.statusbox_bg)
        else:
            self.output_area.config(bg=color)

    def on_key_press(self, event):
        # 只允许Ctrl+C
        if event.state & 0x4 and event.keysym == "c":  # 0x4对应的Ctrl键
            return
        else:
            return "break"  # 这会阻止其他按键的默认行为

    def outputbox_append(self, data):
        """更新输出框"""
        self.output_area.insert(tk.END, "\n" + data)
        self.output_area.yview(tk.END)  # 滚动到底部

    def outputbox_append_NoEnter(self, data):
        """更新输出框"""
        self.output_area.insert(tk.END, data)
        self.output_area.yview(tk.END)  # 滚动到底部

    def statusbox_append(self, data, color=None, lb=True):
        """更新提示框"""

        def insert(pos, data):
            if color is not None:
                self.status_area.insert(pos, data, color)
            else:
                self.status_area.insert(pos, data)
            self.status_area.yview(tk.END)

        # 获取最后一行内容
        last_line = self.status_area.get('end-1l linestart', 'end-1l lineend')
        # 检查最后一行是否为 '数据 × 计数' 格式
        if ' × ' in last_line:
            parts = last_line.rsplit(' × ', 1)
            if parts[0] == data:
                try:
                    count = int(parts[1]) + 1
                    self.status_area.delete('end-1l linestart', 'end-1l lineend')
                    insert('end-1l linestart', f"{data} × {count}")
                    return
                except ValueError:
                    return
        elif last_line == data:
            self.status_area.delete('end-1l linestart', 'end-1l lineend')
            insert('end-1l linestart', f"{data} × 2")
            return

        if lb:
            insert(tk.END, "\n" + data)
        else:
            insert(tk.END, data)

    def get_statusbox_bg(self):
        self.statusbox_bg = self.status_area.cget("bg")
        # print(self.statusbox_bg)

    def status_bar(self):
        """创建状态栏"""
        self.fm_status_bar = ttk.Frame(self.main_frame)
        self.fm_status_bar.pack(fill=tk.X)

        def copy_to_clipboard(event):
            self.root.clipboard_clear()
            self.root.clipboard_append(self.status_label1.cget("text"))
            self.root.update()

        def add_separator():
            return
            tk.ttk.Separator(self.fm_status_bar, orient="vertical").pack(
                side=tk.LEFT,
                expand=False,
                # fill="y"
            )

        def add_label_separator():
            label_separator = ttk.Label(self.fm_status_bar, text="|", width=0.2)
            label_separator.pack(side=tk.LEFT, fill=tk.Y)

        def create_label(anchor=tk.W, width=None):
            label = ttk.Label(
                self.fm_status_bar,
                anchor=anchor,
                width=width,
                font=self.settings.font_status_bar,
            )
            label.pack(
                side=tk.LEFT, fill="x" if width is None else None, expand=width is None
            )
            self.status_labels.append(label)
            return label

        self.status_labels = []

        # 创建第一个标签并绑定点击事件
        label1 = create_label()
        label1.bind("<Button-1>", copy_to_clipboard)
        add_label_separator()

        # 使用循环创建其余标签
        label_configs = [(tk.W, None), (tk.CENTER, 2), (tk.CENTER, 4)]
        for anchor, width in label_configs:
            create_label(anchor=anchor, width=width)
            add_label_separator()

        # Sizegrip所用
        self.status_bar_last = ttk.Frame(self.fm_status_bar)
        self.status_bar_last.pack(side=tk.LEFT)

        # ttk.Sizegrip(self.sub_classes[-1].fm_status_bar).pack(side=tk.LEFT, fill=tk.Y)

    def statusbar_set(self, bar, text, *args, **kwargs):
        # 检查 bar 值是否有效
        if 1 <= bar <= len(self.status_labels):
            label = self.status_labels[bar - 1]
            label.config(text=text)
            if kwargs:
                label.config(**kwargs)
        else:
            self.statusbox_append(
                f"无效的 bar 值: {bar}，应在 1 到 {len(self.status_labels)} 之间"
            )


    def right_menu(self, control):
        # 窗口右键菜单
        right_click_menu = tk.Menu(self.sd.get("var.root"), tearoff=0)

        def toggle_auto_upgrade():
            # self.auto_upgrade = not self.auto_upgrade
            # self.status_label3.config(text=self.auto_upgrade)
            if self.auto_upgrade:
                self.stop_auto_upgrade()
            else:
                self.start_auto_upgrade()

        menu1 = {
            "清屏": lambda: self.clear_box(),
            "显/隐 手动控件": lambda: self.toggle_Manual(),
            "开/关 自动": lambda: toggle_auto_upgrade(),
        }
        for t, f in menu1.items():
            right_click_menu.add_command(label=t, command=f)


        right_click_menu.add_separator()

        script_menu = tk.Menu(right_click_menu, tearoff=0)
        right_click_menu.add_cascade(label="script", menu=script_menu)
        for t, f in self.sd.get("var.instance").up_way.items():
            script_menu.add_command(label=f, command=self.auto_functions[t])

        zxic_menu = tk.Menu(right_click_menu, tearoff=0)
        right_click_menu.add_cascade(label="zxic", menu=zxic_menu)
        for t, f in self.zxic_buttons.items():
            zxic_menu.add_command(label=t, command=f)

        xmodem_menu = tk.Menu(right_click_menu, tearoff=0)
        right_click_menu.add_cascade(label="xmodem", menu=xmodem_menu)
        for t, f in self.xmodem_btns.items():
            xmodem_menu.add_command(label=t, command=f)


        right_click_menu.add_separator()
        menu2 = {
            "显/隐 命令行窗口": lambda: self.toggle_console_visibility(),
            "重启": lambda: self.reload(),
        }
        for t, f in menu2.items():
            right_click_menu.add_command(label=t, command=f)

        SEPARATOR = "---SEPARATOR---"
        # 使用列表存储菜单项和分隔线标识
        menu2 = [
            (SEPARATOR, None),
            ("打开程序文件夹", lambda: os.startfile(self.sd.get("var.A_ScriptDir"))),
            ("打开固件文件夹", lambda: os.startfile(self.sd.get("script.bin_path"))),
            # ("打开日志文件夹", lambda: os.startfile(self.A_ScriptDir / "日志"))
        ]
        for t, f in menu2:
            if t == SEPARATOR:
                # 遇到特殊标识，添加分隔线
                right_click_menu.add_separator()
            else:
                right_click_menu.add_command(label=t, command=f)

        # 定义右键点击事件处理函数
        def show_right_click_menu(event):
            right_click_menu.post(event.x_root, event.y_root)

        # 绑定右键点击事件到主窗口
        control.bind("<Button-3>", show_right_click_menu)

    def clear_box(self):
        self.output_bg_color(self.statusbox_bg)
        # self.statusbar_set(2, "")
        self.output_area.delete("1.0", tk.END)
        self.status_area.delete("1.0", tk.END)

    def toggle_Manual(self):
        if self.fm_Manual.winfo_ismapped():
            self.fm_Manual.pack_forget()
        else:
            self.fm_Manual.pack(before=self.fm_status_bar, fill=tk.X, pady=3)

    def select_file(self, entry, initial_dir=None):
        """选择文件并更新entry"""
        if initial_dir == None:
            initial_dir = self.A_ScriptDir
        file_path = filedialog.askopenfilename(initialdir=initial_dir)
        if file_path:
            entry.delete(0, tk.END)
            entry.insert(0, file_path)

    # @staticmethod
    def reload(self):
        python = sys.executable
        os.execv(python, [python] + sys.argv)

    @staticmethod
    def toggle_console_visibility(mode=-1):
        """切换命令行窗口的可见性"""
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd == 0:
            return  # 没有控制台窗口，直接返回

        if mode == -1:
            # 切换当前状态
            if ctypes.windll.user32.IsWindowVisible(hwnd):
                ctypes.windll.user32.ShowWindow(hwnd, 0)  # 隐藏
            else:
                ctypes.windll.user32.ShowWindow(hwnd, 5)  # 显示
        elif mode == 1:
            # 强制显示
            ctypes.windll.user32.ShowWindow(hwnd, 5)
        elif mode == 0:
            # 强制隐藏
            ctypes.windll.user32.ShowWindow(hwnd, 0)
        else:
            raise ValueError("mode 参数必须为 -1、 0 或 1")


class SharedDict:
    def __init__(self, data):
        self.data = data
        self.lock = threading.Lock()

    def get(self, *keys):
        """获取嵌套路径下的值，支持多参数或点号路径，如 get('user', 'name') 或 get('user.name')"""
        with self.lock:
            path = ".".join(keys)
            current = self.data
            for key in path.split("."):
                current = current.get(key)
                if current is None:
                    return None
            return current

    def set(self, value, *keys):
        """设置嵌套路径下的值，支持多参数或点号路径，如 set(val, 'user', 'name') 或 set(val, 'user.name')"""
        with self.lock:
            path = ".".join(keys)
            current = self.data
            keys_list = path.split(".")
            for key in keys_list[:-1]:
                current = current.setdefault(key, {})
            current[keys_list[-1]] = value

    # def create_h_scroll_frame(self, parent):
    #     # 外部容器
    #     container = ttk.Frame(parent)

    #     # Canvas + Scrollbar
    #     canvas = tk.Canvas(container, highlightthickness=0)
    #     scrollbar = ttk.Scrollbar(container, orient="horizontal", command=canvas.xview)

    #     # 内容容器
    #     scrollable_frame = ttk.Frame(canvas)
    #     canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

    #     # 滚动区域联动
    #     canvas.configure(xscrollcommand=scrollbar.set)

    #     # 自动更新滚动区域
    #     def on_configure(event):
    #         canvas.configure(scrollregion=canvas.bbox("all"))
    #         if scrollable_frame.winfo_reqwidth() > canvas.winfo_width():
    #             scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
    #         else:
    #             scrollbar.pack_forget()

    #     scrollable_frame.bind("<Configure>", on_configure)

    #     # 动态调整 canvas 宽度以适应内容
    #     def on_canvas_configure(event):
    #         canvas.itemconfig("current", width=event.width)

    #     canvas.bind("<Configure>", on_canvas_configure)

    #     # 布局
    #     canvas.pack(side=tk.TOP, fill=tk.X)
    #     canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", tags="current")

    #     return scrollable_frame, container
