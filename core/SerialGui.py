import serial
import serial.tools.list_ports
import tkinter as tk
import ttkbootstrap as ttk
from tkinter import scrolledtext
import ttkbootstrap.constants as bscon
import sys, copy
import inspect, traceback
from pathlib import Path

import core.com_ini as com_ini
from core.com_core import Core

# from core.com_parse import Parse
from core.settings import Settings
from core.com_script import Script
from core.com_script_core import ScriptCore
from core.com_gui_tools import SerialGuiTools

# from core.style import Style


class SerialGui(Core, Script, SerialGuiTools):
    def __init__(self, sd, frame, index):
        self.sd = sd
        self.frame = frame
        self.index = index

        self.root = self.sd.get("var.root")

        self.settings = Settings()

        # self.update_shared_vars()

        # self.scrolledtext_width = 30
        # self.scrolledtext_hight = 25
        # self.scrolledtext_hight_status = 5

        # 定义函数列表
        self.auto_functions = [
            lambda: self.send_command(""),
            # self.th_normal_upgrade,
            self.th_auto_xmodem,
            self.th_auto_ch,
        ]

        # Gui ==========================

        # Style.__init__(self)
        SerialGuiTools.__init__(self)

        """main_frame"""
        self.main_frame = ttk.Frame(self.frame)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=3)

        """ 串口管理 """
        self.fm_com = ttk.Frame(self.main_frame)
        self.fm_com.pack()
        self.fm_com1 = ttk.Frame(self.fm_com)
        self.fm_com2 = ttk.Frame(self.fm_com)
        if self.sd.get("var.app_index") == 1:
            self.fm_com1.pack(side=tk.LEFT)
            self.fm_com2.pack(side=tk.LEFT)
        else:
            self.fm_com1.pack(pady=3)
            self.fm_com2.pack()

        # COM口下拉框
        self.com_var = tk.StringVar(self.sd.get("var.root"))
        self.com_bobox = ttk.Combobox(
            self.fm_com1, textvariable=self.com_var, width=6, state="readonly"
        )
        self.com_bobox.pack(side=tk.LEFT, padx=5)

        # // # 打开按钮
        # // self.but_ComOpen = ttk.Button(
        # //     self.fm_com1,
        # //     text="打开",
        # //     command=lambda: self.open_port(),
        # // )
        # // self.but_ComOpen.pack(side=tk.LEFT, padx=5)
        # // # 关闭按钮
        # // ttk.Button(
        # //     self.fm_com1, text="关闭", command=lambda: self.close_port()
        # // ).pack(side=tk.LEFT, padx=5)

        ttk.Button(self.fm_com1, text="开/关", command=lambda: self.toggle_port()).pack(
            side=tk.LEFT, padx=5
        )
        self.com_settings2(self.fm_com2)

        """ 输出区 """
        self.paned_window = ttk.PanedWindow(self.main_frame, orient=tk.VERTICAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True, pady=3)

        """output_area文本框"""
        # self.fm_output_area = ttk.Frame(self.paned_window)
        # self.fm_output_area.pack(fill=tk.BOTH, expand=True)

        # output_area组件,用于显示串口数据 =================
        self.output_area = scrolledtext.ScrolledText(
            self.main_frame,
            wrap=tk.WORD,
            # width=30,
            height=15,
            font=self.settings.font_output_area,
        )
        self.output_area.bind("<Key>", self.on_key_press)
        # self.output_area.pack(fill=tk.BOTH, expand=True, pady=3)
        self.paned_window.add(self.output_area, weight=3)  # 占比 3/4

        """status_area提示组件"""
        # self.fm_status_area = ttk.Frame(self.paned_window)
        # self.fm_status_area.pack(expand=True, fill=tk.BOTH)

        # status_area组件,用于显示关键传输 =================
        self.status_area = scrolledtext.ScrolledText(
            self.main_frame,
            wrap=tk.WORD,
            # width=30,
            height=5,
            font=self.settings.font_status_area,
        )
        self.status_area.bind("<Key>", self.on_key_press)
        # self.status_area.pack(fill=tk.BOTH, expand=True, pady=3)
        self.paned_window.add(self.status_area, weight=1)  # 占比 1/4
        # 定义status_area格式
        color_tags = {
            # "black": "black",
            "red": "red",
            "green": "green",
            "blue": "blue",
            "brown": "brown",
            "purple": "purple",
            "yellow": "yellow",
            "orange": "orange",
            "gray": "gray",
        }
        for tag, color in color_tags.items():
            self.status_area.tag_config(tag, foreground=color)

        """ 功能区 """
        self.fm_Manual = ttk.Frame(self.main_frame)
        if self.sd.get("var.app_index") == 1:
            self.fm_Manual.pack(fill=tk.X, pady=3)

        """ 单输入框和下拉框 """
        fm_input = ttk.Frame(self.fm_Manual)
        fm_input.pack(fill=tk.BOTH, expand=False, pady=3)
        # style = ttk.Style()
        # style.configure("My.TButton", background="blue")

        # Entry组件用于输入命令
        self.command_entry = ttk.Entry(fm_input, width=40)
        self.command_entry.pack(side=tk.LEFT)
        self.command_entry.bind(
            "<Return>", lambda event: self.send_command(self.command_entry.get())
        )
        ttk.Button(
            fm_input,
            text="发送",
            # style="My.TButton",
            command=lambda: self.send_command(self.command_entry.get()),
        ).pack(side=tk.LEFT, padx=5)

        # Combobox, 命令下拉框
        self.command_combobox = ttk.Combobox(
            fm_input,
            state="readonly",
            values=self.settings.serial_command_combobox,
            width=30,
        )
        self.command_combobox.pack(side=tk.LEFT, padx=10)
        self.command_combobox.bind(
            "<Return>", lambda event: self.send_command(self.command_combobox.get())
        )
        ttk.Button(
            fm_input,
            text="发送",
            # style="My.TButton",
            command=lambda: self.send_command(self.command_combobox.get()),
        ).pack(side=tk.LEFT, padx=5)

        """notebook"""
        self.notebook = ttk.Notebook(self.fm_Manual)
        self.notebook.pack(fill=tk.BOTH, expand=False, pady=(3, 0))

        self.tab1 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab1, text="Zxic 升级")
        self.tab2 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab2, text="完整")
        # self.tab2 = ttk.Frame(self.notebook)
        # self.notebook.add(self.tab2, text="CM112z 升级")
        # self.tab3 = ttk.Frame(self.notebook)
        # self.notebook.add(self.tab3, text="TFTP 服务")
        self.tab4 = ttk.Frame(self.notebook)
        self.notebook.add(self.tab4, text="其他")

        """ tab1 """
        self.fm_tab1 = ttk.Frame(self.tab1)
        self.fm_tab1.pack(fill=tk.BOTH, expand=True)

        """zxic 单按钮"""
        fm_Zxic_buttons = ttk.Frame(self.fm_tab1, height=20)
        fm_Zxic_buttons.pack(fill=tk.BOTH, pady=3)

        self.zxic_buttons = {
            "Ctrl+C": lambda: self.send_ctrl_c(),
            "login": lambda: self.th_login(),
            "downver boot": lambda: self.th_downverboot(),
            "reset": lambda: self.send_command("reset", 1),
            "清配置组合": lambda: self.th_nand_erase_zxic(),
            "downver version": lambda: self.th_downverversion(),
            "nand erase.chip": lambda: self.th_nand_erase_chip(),
        }
        for t, f in self.zxic_buttons.items():
            if t == "nand erase.chip":
                ttk.Button(
                    fm_Zxic_buttons, text=t, command=f, bootstyle=bscon.DANGER
                ).pack(side=tk.LEFT, padx=(25, 5))
            elif t == "Ctrl+C":
                ttk.Button(
                    fm_Zxic_buttons, text=t, command=f, bootstyle=bscon.WARNING
                ).pack(side=tk.LEFT, padx=5)
            else:
                ttk.Button(fm_Zxic_buttons, text=t, command=f).pack(
                    side=tk.LEFT, padx=5
                )

        """xmodem 单按钮"""
        fm_Xmodem_btns = ttk.Frame(self.fm_tab1)
        fm_Xmodem_btns.pack(fill=tk.BOTH, pady=3)

        # ttk.Label(fm_Xmodem_btns, text="发送Xmodem:", font=("微软雅黑")).pack(
        ttk.Label(fm_Xmodem_btns, text="发送Xmodem:").pack(side=tk.LEFT, padx=5)
        # Xmodem
        bin_name = ["uboot_uart", "uboot"]
        # 使用字典推导式创建 xmodem_btns 字典
        self.xmodem_btns = {
            i: lambda file_name=i: self.th_send_xmodem(
                Path(self.sd.get('script.bin_path')) / f"{file_name}.bin"
            )
            for i in bin_name
        }

        for t, f in self.xmodem_btns.items():
            ttk.Button(fm_Xmodem_btns, text=t, command=f).pack(side=tk.LEFT, padx=5)
        # 路径上传
        fm_path = ttk.Frame(fm_Xmodem_btns)
        fm_path.pack(side=tk.LEFT, padx=5)
        ttk.Button(
            fm_path,
            text="发送(路径):",
            command=lambda: self.th_send_xmodem(self.xmodem_file_path.get()),
        ).pack(side=tk.LEFT)
        self.xmodem_file_path = ttk.Entry(fm_path, width=30)
        self.xmodem_file_path.pack(side=tk.LEFT)
        ttk.Button(
            fm_path,
            text="选择文件",
            command=lambda: self.select_file(self.xmodem_file_path),
        ).pack(side=tk.LEFT)

        # frame1 = ttk.Frame(
        #     fm_Xmodem_btns,
        #     # bg=self.auto_up_colors[1],
        #     borderwidth=2,
        #     relief="groove",
        # )
        # frame1.pack(side=tk.LEFT, padx=5)

        # """zxic 升级"""
        # fm_Buttons_up = ttk.Frame(self.fm_tab1)
        # fm_Buttons_up.pack(fill=tk.BOTH, pady=3)

        """ tab2 """
        self.fm_tab2 = ttk.Frame(self.tab2)
        self.fm_tab2.pack(expand=True, fill=tk.BOTH)

        fm_full = ttk.Frame(self.fm_tab2)
        fm_full.pack(fill=tk.BOTH, pady=3)
        
        for t, f in self.sd.get("var.instance").up_way.items():
            ttk.Button(
                fm_full,
                bootstyle=bscon.INFO,
                text=f,
                command=self.auto_functions[t]
            ).pack(side=tk.LEFT, padx=5)

        """ tab4 """
        self.fm_tab4 = ttk.Frame(self.tab4)
        self.fm_tab4.pack(expand=True, fill=tk.BOTH)

        fm_other = ttk.Frame(self.fm_tab4)
        fm_other.pack(fill=tk.BOTH, pady=3)
        # 定义按钮配置字典，键为按钮文本，值为对应的命令函数
        other_btns = {
            "清屏": lambda: self.clear_box(),
            "尝试账密": lambda: self.th_try_mm(),
            "显/隐 命令行窗口": lambda: self.toggle_console_visibility(),
            "重启": lambda: self.reload(),
        }
        # 循环创建按钮
        for text, command in other_btns.items():
            ttk.Button(fm_other, text=text, command=command).pack(side=tk.LEFT, padx=5)

        """ 仿状态栏 """
        self.status_bar()
        # ttk.Sizegrip(self.fm_status_bar).pack(side=tk.LEFT, fill="y")

        """ 其它 """
        self.right_menu(self.output_area)
        self.right_menu(self.status_area)

        # if self.sd.get("var.app_index") == 2:
        #     self.root.update()
        #     self.toggle_tools()

        # * init ==========================
        Core.__init__(self)
        Script.__init__(self)

        #
        self.update_com_bobox()
        # ini保存的串口
        # self.com_var.set(self.ini_com)
        # self.com_bobox.current(0)
        #
        self.toggle_port()
        #
        self.up_ip()
        #
        # self.get_statusbox_bg()
        #
        self.debug = self.sd.get("var.debug")
        if self.debug == 1:
            # 启动定时器
            # self.schedule_auto_up()
            pass

    def schedule_auto_up(self):
        """定时器"""
        # 获取调用帧信息
        frame = inspect.currentframe()
        try:
            # 获取调用位置的行号和文件名
            lineno = frame.f_back.f_lineno
            filename = frame.f_back.f_code.co_filename
            self.statusbox_append(
                f"[Debug] {filename}:{lineno} - {self.sd.get('script.target_username')}"
            )
        finally:
            del frame  # 避免内存泄漏

        # window_size = self.root.winfo_width(), self.root.winfo_height()
        # print(window_size)

        self.root.after(500, self.schedule_auto_up)

    def update_com_bobox(self):
        """更新选项菜单的可用串口列表"""
        ports = [port.device for port in serial.tools.list_ports.comports()]
        self.com_bobox["values"] = ports
        self.com_bobox.set(self.sd.get("serial.station_com_ports")[self.index])

    def up_ip(self, event=None):
        self.setenv_serverip = f"setenv serverip {self.ip_var.get()}"
        self.statusbox_append(
            f"已更新: {self.setenv_serverip}",
            "blue",
            # f"已更新: {self.com_var.get()} > {self.setenv_serverip}", "blue"
        )

    def toggle_port(self):
        if self.running:
            self.close_serial_port()
            # self.port_state.config(text="已关闭", foreground="red")
            self.statusbox_append(f"已关闭串口: {self.ser.port}", "red")
            # self.but_ComOpen.state(["!disabled"])
            self.com_bobox.state(["!disabled"])
        else:
            if self.open_serial_port(self.com_var):
                # self.port_state.config(text="已打开", foreground="green")
                self.statusbox_append(f"已打开串口: {self.com_var.get()}", "green")
                self.statusbar_set(2, "")
                # self.but_ComOpen.state(["disabled"])
                self.com_bobox.state(["disabled"])
                self.sd.get("serial.station_com_ports")[self.index] = self.com_var.get()
                com_ini.ini_set(
                    "settings",
                    "station_com_ports",
                    ", ".join(self.sd.get("serial.station_com_ports")),
                )

    # 主Gui到此结束==========================================================
    def add_namespace(self):
        try:
            self.namespace = {"self": self}
            exec(self.sd.get("ch_dic.combined_code"), self.namespace)
            self.statusbox_append(f"命名空间成员更新成功", "blue")
        except Exception as e:
            # 获取异常堆栈信息
            tb = traceback.format_exc()
            # 提取出错的行号和代码
            # error_info = tb.split('\n')[-3] if len(tb.split('\n')) >= 3 else str(e)
            self.statusbox_append(f"命名空间成员更新出错: {e}", "red")
            self.statusbox_append(tb, "red")

    @ScriptCore.run_in_thread()
    def th_auto_ch(self):
        """中文脚本"""
        self.stop_auto_upgrade()

        self.sd.get("ch_dic.parse").parse_file()

        selected_func_name = self.sd.get("gui")["ch_funcs_box"].get()
        ch_prefix = self.sd.get("ch_dic")["ch_prefix"]
        full_func_name = f"{ch_prefix}{selected_func_name}"
        selected_func = self.namespace.get(full_func_name)

        if selected_func and callable(selected_func):
            """设置项"""
            if int(self.sd.get("ch_dic")["ch_settings"].get("打印函数", 0)) == 1:
                self.print_parsed_code(full_func_name)

            """ 调用所选函数 """
            try:
                selected_func()
            except Exception as e:
                tb = traceback.format_exc()
                self.fail()
                self.statusbox_append(
                    f"中文脚本: 调用函数 {full_func_name} 时出错: {tb}", "red"
                )
        else:
            self.statusbox_append(f"函数 {full_func_name} 未找到或不可调用", "red")

        self.start_auto_upgrade()

    # * 打印 =========
    def print_parsed_code(self, full_func_name):
        for file_index, file_fn_names in enumerate(
            self.sd.get("ch_dic")["ch_fn_names"]
        ):
            if file_fn_names is None:
                continue
            if full_func_name in file_fn_names:
                file_code = self.sd.get("ch_dic")["ch_parsed_codes"][file_index]
                if not file_code:
                    print(f"{self.ch_filenames[file_index]} 文件代码为空")
                    return
                func_start = file_code.find(f"def {full_func_name}")
                if func_start == -1:
                    print(
                        f"无法找到 {full_func_name} 在 {self.ch_filenames[file_index]} 文件代码中的起始位置"
                    )
                    return

                # 从函数定义的下一行开始查找缩进为 0 的行
                next_line_start = file_code.find("\n", func_start) + 1
                func_end = -1
                while next_line_start != 0:
                    next_line = file_code[
                        next_line_start : file_code.find("\n", next_line_start)
                    ]
                    if next_line.strip() and len(next_line) == len(next_line.lstrip()):
                        func_end = next_line_start
                        break
                    next_line_start = file_code.find("\n", next_line_start) + 1

                if func_end == -1:
                    # 未找到缩进为 0 的行，说明函数到文件末尾结束
                    func_code = file_code[func_start:]
                else:
                    func_code = file_code[func_start:func_end]
                print(func_code)
                return
        print(f"函数 {full_func_name} 不在 ch_fn_names 列表中")

    def parse_zm(self, data):
        return data.split(";")

    # * 自动升级
    def auto_up(self, data):
        """自动升级"""
        up_way = self.sd.get("gui.tk_up_way").get()
        # print(up_way)
        func = self.auto_functions[up_way]
        if up_way == 0:
            if self.sd.get("gui.ch_match_box").get() in data:
                self.statusbox_append(f'\n读取到 {self.sd.get("gui.ch_match_box").get()}')
                func()
        # if up_way == 1:
        #     if self.sd.get("gui.normal_match_box").get() in data:
        #         self.statusbox_append(f'\n读取到 {self.sd.get("gui.normal_match_box").get()}')
        #         func()
        elif up_way == 1:
            if "ROM#" in data:
                self.statusbox_append(f"\n读取到 ROM#")
                func()
        elif up_way == 2:
            if self.sd.get("gui.ch_match_box").get() in data:
                self.statusbox_append(f'\n读取到 {self.sd.get("gui.ch_match_box").get()}')
                func()
