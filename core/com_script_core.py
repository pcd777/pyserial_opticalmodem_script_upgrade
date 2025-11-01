import time, os, sys
import threading
import queue
from xmodem import XMODEM

import core.com_ini as com_ini
# import TFTP_sever

# sys_v = sys.version_info
# sys_v_index = None
# try:
#     if sys_v < (3, 9):
#         sys_v_index = 1
#         import simpleaudio as sa
#     elif sys_v >= (3, 9):
#         sys_v_index = 2
#         from playsound import playsound
# except Exception as e:
#     print(e)
try:
    import simpleaudio as sa
except Exception as e:
    print(e)


class ScriptCore:
    def __init__(self):
        self.received_data = ""
        self.waitString = False

        self.setenv_serverip_default = "setenv serverip 192.168.1.100"
        self.setenv_serverip = self.setenv_serverip_default

        self.start_auto_upgrade()

    def start_auto_upgrade(self):
        """开始自动升级"""
        self.auto_upgrade = True
        self.statusbar_set(3, self.auto_upgrade)

    def stop_auto_upgrade(self):
        """停止自动升级"""
        self.auto_upgrade = False
        self.statusbar_set(3, self.auto_upgrade)

    def send_command(self, command, enter=1, info=1):
        """发送响应到串口"""
        try:
            # 将命令转换为 ASCII 字节流
            command_bytes = command.encode("ascii", errors="ignore")
            # 发送命令
            self.ser.write(command_bytes)
            # 发送回车和换行符
            if enter == 1:
                self.ser.write(b"\r")
                if info == 1:
                    if command == "":
                        self.statusbox_append(f"发送了: 回车", "blue")
                    else:
                        self.statusbox_append(f"发送了: {command} + 回车", "blue")
            else:
                self.statusbox_append(f"发送了: {command}", "blue")
        except Exception as e:
            self.statusbox_append(f"发送发生错误: {str(e)}", "red")

    def send_ctrl_c(self):
        """发送 Ctrl + C 到串口"""
        if self.ser.is_open:
            self.ser.write("\x03".encode("utf-8"))
            self.statusbox_append(f"发送了: Ctrl + C")

    def WaitForString(self, target_chars, timeout=5):
        """等待直到从串口读取到指定的字符，如果超时则返回0"""
        self.received_data = ""
        self.waitString = True
        start_time = time.time()

        def display_time():
            time_ = time.time() - start_time
            remaining_time = timeout - time_
            if remaining_time > 0:
                self.statusbar_set(4, "{:.1f}".format(remaining_time))
            else:
                self.statusbar_set(4, "0.0")
            return time_

        def reset(string, color):
            self.statusbox_append(f"    {string}", color,False)
            self.statusbar_set(4, "")
            self.waitString = False
            # self.received_data = ""

        self.statusbox_append(f"开始等待 {target_chars}", "brown")
        if isinstance(target_chars, str):
            # target_char 是字符串
            while True:
                time_ = display_time()
                if time_ < timeout:
                    # 获取新增的数据
                    if target_chars in self.received_data:
                        reset(f"读取 {target_chars} 成功", "green")
                        return 1
                    time.sleep(0.1)  # 避免CPU占用过高
                else:
                    break
        elif isinstance(target_chars, list):
            # target_char 是列表
            while True:
                time_ = display_time()
                if time_ < timeout:
                    for sub_char in target_chars:
                        if sub_char in self.received_data:
                            reset(f"读取 {sub_char} 成功", "green")
                            return sub_char
                    time.sleep(0.1)  # 避免CPU占用过高
                else:
                    break
        reset(f"读取 {target_chars} 超时", "red")
        return 0

    # * 装饰器 ====================
    def run_in_thread(enter=True):
        """装饰器，使函数在线程中运行"""
        def real_decorator(func): 
            def decorator(self, *args, **kwargs):
                # 获取函数名
                func_name = func.__name__

                def wrapper():
                    # *线程开始前
                    # 重置一些状态
                    self.statusbar_set(2, "")
                    self.output_bg_color(self.statusbox_bg)
                    # 提示开始
                    self.statusbar_set(1, f"执行{func_name}中...", bootstyle="primary")
                    if enter:
                        self.statusbox_append("")
                    self.statusbox_append(f"开始执行{func_name}=========", "brown")

                    # func(self, *args, **kwargs)
                    try:
                        # *脚本
                        func(self, *args, **kwargs)
                        # 提示完成
                        self.statusbar_set(1, f"{func_name}完毕", bootstyle="success")
                    except Exception as e:
                        # 处理异常
                        self.statusbar_set(1, f"{func_name}出错: {e}", bootstyle="danger")
                        # self.log(f"{func_name}出错: {e}", "run_in_thread")
                    finally:
                        # *线程结束后
                        self.statusbar_set(3, self.auto_upgrade)

                script_thread = threading.Thread(target=wrapper)
                script_thread.start()

            return decorator
        return real_decorator

    def dis_output(func):
        """装饰器, 使函数不显示输出到Gui"""

        def wrapper(self, *args, **kwargs):
            self.output_display = False
            func(self, *args, **kwargs)
            self.output_display = True

        return wrapper

    # xmodem相关 ========================================
    @run_in_thread(False)
    def th_send_xmodem(self, file_path, event=None):
        """发送XMODEM文件"""
        # file_path = str(file_path)
        self.statusbox_append(f"xmodem文件: {file_path}")
        self.pause_reading = True
        self.running = False
        self.read_thread.join(timeout=1)  # 等待读取线程结束

        # 计算文件大小
        file_size = os.path.getsize(file_path)
        # 创建 XMODEM 发送器
        modem = XMODEM(self.getc, self.putc, mode="xmodem1k")
        # 打开文件
        with open(file_path, "rb") as file:
            # 发送文件
            if modem.send(
                file,
                retry=10,
                quiet=False,
                callback=lambda p, t, *args, **kwargs: self.xmodem_callback(
                    p, file_size
                ),
            ):
                self.statusbox_append(f"xmodem文件发送成功", "green")
                r = 1
            else:
                self.statusbox_append(f"xmodem文件发送失败", "red")
                r = 0

        # 恢复读取线程
        self.pause_reading = False
        self.running = True
        self.read_thread = threading.Thread(target=self.read_serial)
        self.read_thread.daemon = True
        self.read_thread.start()

        if event:
            event.set()

        return r

    def getc(self, size, timeout=1):
        return self.ser.read(size) or None

    def putc(self, data, timeout=1):
        return self.ser.write(data)

    def xmodem_callback(self, packet_num, file_size):
        """XMODEM 发送进度回调"""
        packet_size = 1024  # 使用 1K 数据包
        bytes_sent = packet_num * packet_size

        if file_size == 0:
            progress = 0
        else:
            progress = (bytes_sent / file_size) * 100

        self.statusbar_set(1, f"发送进度: {progress:.1f}%", bootstyle="primary")

    # tftp相关 ========================================
    @run_in_thread(False)
    def th_tftp_upload(self, file_path, event=None):
        self.tftp_upload(file_path)

    def tftp_upload(self, file_path, event=None):
        """tftp上传"""
        # if event:
        #     event.set()
        # ip = self.cm112z_ip.get()
        # self.statusbox_append("TFTP上传中,请等待...", "blue")
        # send_file = TFTP_sever.TftpServer.send_file(ip, 69, file_path)
        # if send_file == 1:
        #     self.statusbox_append("TFTP文件上传成功", "green")
        #     return 1
        # else:
        #     self.statusbox_append("TFTP文件上传失败", "red")
        #     return 0

    # * 提示信息 ====================
    def success(self):
        """成功提示"""
        self.blink(self.settings.color_success)
        self.play_sound(self.settings.sound_success)

    def info(self, color="blue", message=None):
        """提示信息"""
        if message:
            self.statusbar_set(1, message, bootstyle="warning")
        self.blink(color)
        self.play_sound(self.settings.sound_info)

    def fail(self, message=None):
        """失败提示"""
        if message:
            self.statusbar_set(2, message, bootstyle="danger")
        self.output_bg_color(self.settings.color_red)
        self.play_sound(self.settings.sound_fail)

    def blink(self, color, duration=0.5, interval=0.1):
        # 创建一个线程来控制闪烁
        blink_thread = threading.Thread(
            target=self._blink, args=(color, duration, interval)
        )
        blink_thread.start()

    def _blink(self, color, duration, interval):
        start_time = time.time()
        while time.time() - start_time < duration:
            self.output_bg_color(color)
            time.sleep(interval)
            self.output_bg_color(self.statusbox_bg)
            time.sleep(interval)
        self.output_bg_color(color)

    def play_sound(self, wave_path):
        # print(self.sd.get("gui.tk_sound_enabled").get())
        if self.sd.get("gui.tk_sound_enabled").get():
            try:
                # if sys_v_index == 1:
                #     wave_obj = sa.WaveObject.from_wave_file(str(wave_path))
                #     play_obj = wave_obj.play()
                #     play_obj.wait_done()
                # elif sys_v_index == 2:
                #     playsound(str(wave_path))
                wave_obj = sa.WaveObject.from_wave_file(str(wave_path))
                play_obj = wave_obj.play()
                play_obj.wait_done()
            except Exception as e:
                pass
                # self.statusbox_append(f"播放声音出错: {e}", "red")

    # def run_in_thread_return(func):
    #     """装饰器，使函数在线程中运行,带返回值"""

    #     def decorator(self, *args, **kwargs):
    #         # 获取函数名
    #         func_name = func.__name__

    #         # 创建一个队列来存储返回值
    #         result_queue = queue.Queue()

    #         def wrapper():
    #             # *线程开始前
    #             # 重置一些状态
    #             self.statusbar_set(2, "")
    #             self.output_bg_color("White")
    #             # 提示开始
    #             self.statusbar_set(1, f"执行{func_name}中...", "blue")

    #             try:
    #                 # *脚本
    #                 result = func(self, *args, **kwargs)
    #                 result_queue.put(result)  # 将结果放入队列
    #             except Exception as e:
    #                 # 处理异常
    #                 self.statusbar_set(1, f"{func_name}出错: {e}", "red")
    #                 result_queue.put(e)  # 将异常放入队列
    #             finally:
    #                 # *线程结束后
    #                 # 防止bug
    #                 self.statusbar_set(3, self.auto_upgrade)
    #                 # 提示完成
    #                 self.statusbar_set(1, f"{func_name}完毕", "green")

    #         script_thread = threading.Thread(target=wrapper)
    #         script_thread.start()

    #         # 等待线程完成并获取结果
    #         script_thread.join()
    #         result = result_queue.get()  # 从队列中获取结果

    #         # 如果结果是一个异常，重新抛出
    #         if isinstance(result, Exception):
    #             raise result

    #         return result

    #     return decorator
