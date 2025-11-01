import serial
import threading, inspect, pyte
import os, time
from pathlib import Path


# from serial.threaded import ReaderThread, Protocol

import core.com_ini as com_ini


class Core:
    def __init__(self):
        self.encoding = self.sd.get("serial.encoding")

        # pyte
        self.screen = pyte.Screen(80, 24)  # 添加pyte屏幕
        self.stream = pyte.ByteStream(self.screen)  # 添加pyte流处理器

        # 串口运行
        self.running = False

        # 读取串口数据
        # self.received = False
        # 串口数据
        self.received_data = ""
        self.waitString = False
        # 显示到Gui
        self.output_display = True
        # 读取串口线程, 用于xmodem
        self.pause_reading = False

        # 是否处于自动升级
        self.auto_upgrade = True

        # 启动TFTP服务器
        # self.TftpServer.start()

        # 定时器
        self.timer_CleanArea_start()
        self.timer_CleanCmd_start()

    def open_serial_port(self, com):
        """打开并初始化串口"""
        try:
            # print(com.get())
            self.ser = serial.Serial(
                # *串口号
                port=com.get(),
                # *波特率
                baudrate=self.sd.get("serial.baudrate"),
                # *数据时的超时
                timeout=self.sd.get("serial.timeout"),
                # *停止位
                stopbits=self.sd.get("serial.stopbits"),
                # *数据位
                bytesize=self.sd.get("serial.bytesize"),
                # *校验位
                parity=self.sd.get("serial.parity"),
            )
            self.running = True
            self.read_thread = threading.Thread(target=self.read_serial)
            self.read_thread.daemon = True
            self.read_thread.start()
            return True
        except Exception as e:
            # print(f"打开串口失败: {e}")
            self.statusbox_append(f"打开串口失败: {e}", "red")
            return False

    ''' 
    def read_serial(self):
        """读取串口数据"""
        while self.running:
            if self.ser.is_open and not self.pause_reading:
                try:
                    # data = self.ser.readline()
                    # print(data)
                    data = self.ser.readline().decode(self.encoding)
                    if data:
                        # self.received = True
                        self.while_data(data)
                    else:
                        # self.received = False
                except Exception as e:
                    print(f"\n接收串口数据失败: {e}")
                    data = ""

    def while_data(self, data):
        """如果读到了数据"""
        # * 将数据追加到字符串中
        if self.waitString == True:
            self.received_data += data
        # * 显示到Gui
        if self.var_output.get() == 1 and self.output_display:
            self.outputbox_append_NoEnter(data)
        # * log
        if self.var_log.get() == 1:
            self.log(data)
        # * 自动升级
        if self.auto_upgrade:
            self.auto_up(data)
    '''

    def read_serial(self):
        """读取串口数据"""
        while self.running:
            if self.ser.is_open and not self.pause_reading:
                try:
                    raw_data = self.ser.readline()
                    # 仅对NAND擦除进度等特殊输出使用stream处理
                    if b"NAND erase" in raw_data or b"Erasing at" in raw_data:
                        self.stream.feed(raw_data)
                        processed = self.screen.display[-1].rstrip()  # 只取最后一行
                        if processed:
                            self._process_data(processed)
                    else:
                        # 普通数据直接处理
                        decoded = raw_data.decode(self.encoding, errors="replace")
                        if decoded:
                            self.while_data(decoded)
                except Exception as e:
                    print(f"\n接收串口数据出错: '{e}'")

    def while_data(self, data):
        """统一处理数据"""
        # self.received = True
        if self.waitString:
            self.received_data += data
        if self.var_output.get() == 1 and self.output_display:
            self.outputbox_append_NoEnter(data)
        if self.var_log.get() == 1:
            self.log(data)
        if self.auto_upgrade:
            self.auto_up(data)

    def close_serial_port(self):
        """关闭串口"""
        self.running = False
        if hasattr(self, "ser") and self.ser.is_open:
            self.ser.close()

    def log(self, data, file_name=None):
        file_name_prefix = Path(com_ini.current_dir_path) / "日志"
        if file_name is None:
            file_name = file_name_prefix / f"{self.com_var.get()}_输出信息.log"
        else:
            file_name = file_name_prefix / f"{self.com_var.get()}_{file_name}.log"

        """输出日志"""
        try:
            with open(file_name, "a", encoding="UTF-8") as file:
                file.write(data.rstrip('\r\n') + "\n")
        except Exception as e:
            print(f"\n写入日志文件时发生错误: {e}")

    def timer_CleanArea_start(self):
        """启动清除定时器"""

        def CleanArea(area, max_line=100):
            """检测输出框"""
            line_count = int(area.index("end-1c").split(".")[0])
            if line_count > max_line:
                # 删除早期的行
                area.delete(1.0, f"{line_count - max_line}.0")

        if self.running:
            CleanArea(self.output_area, 200)
            CleanArea(self.status_area, 50)
            # 格式化时间戳为可读的日期时间字符串
            formatted_time = time.strftime("%H:%M:%S", time.localtime(time.time()))
            print(f"[{formatted_time}] 清除area定时器运行")
        self.sd.get("var.root").after(60_000, self.timer_CleanArea_start)

    def timer_CleanCmd_start(self):
        if self.running:
            os.system("cls")
            print(f"清除cmd定时器运行")
        self.sd.get("var.root").after(5 * 60_000, self.timer_CleanCmd_start)

    # ===============================================
    # def func_script_thread(self, func_name, func):
    #     """脚本线程"""

    #     # ? 线程开始前
    #     # 重置一些状态
    #       *
    #       *
    #     # * 提示开始
    #     self.statusbar_set(1, f"执行{func_name}中...", "blue")

    #     def script():
    #         # 脚本
    #         func()
    #         # ? 脚本结束后
    #         # 防止bug
    #         self.statusbar_set(3, self.auto_upgrade)
    #         # * 提示完成
    #         self.statusbar_set(1, f"{func_name}完毕", "green")

    #     script_thread = threading.Thread(target=script)
    #     script_thread.start()
