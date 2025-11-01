import time
import threading

# from xmodem import XMODEM
from pathlib import Path

# import core.com_ini as com_ini, TFTP_sever
from core.com_script_core import ScriptCore

# from core.com_parse import Parse


class Script(ScriptCore):
    def __init__(self):
        ScriptCore.__init__(self)

    # * 脚本, 名子头部带 th_ 的是在线程中运行的脚本 ====================

    # * 短脚本 ====================
    def loop_send(self, item, index=1, sleep=None):
        """循环发送"""
        def send_items(items):
            for i in items:
                self.send_command(i)
                if sleep is not None:
                    time.sleep(sleep)

        if isinstance(item, str):
            items = [item] * index
        elif isinstance(item, list):
            items = item * index
        else:
            return

        send_items(items)

    # @ScriptCore.dis_output
    def nand_erase(self, nands, interval=0.5):
        """清配置(发送列表项并等待字符)"""
        rs = []
        for n in nands:
            time.sleep(interval)
            self.send_command(n, 1)
            r = self.WaitForString("OK", 7)
            rs.append(r)
            if r == 0:
                break

        time.sleep(interval)
        self.send_command("")

        result = (0 not in rs)
        
        if result:
            self.statusbox_append("清配置完成", "green")
        else:
            self.statusbox_append("清配置有失败", "red")
            self.fail("请重试一次")

        return int(result)

    @ScriptCore.run_in_thread() # type: ignore
    def th_nand_erase_zxic(self):
        self.nand_erase_zxic()

    def nand_erase_zxic(self, sleep=0.5):
        """清配置组合"""
        if self.sd.get("gui.tk_zxic_type").get() == 1:
            self.statusbox_append("127-128清配置", "purple")
            return self.nand_erase(self.settings.nand_erase_127_128, sleep)
        elif self.sd.get("gui.tk_zxic_type").get() == 2:
            self.statusbox_append("127s-128s清配置", "purple")
            return self.nand_erase(self.settings.nand_erase_127s_128s, sleep)

    @ScriptCore.run_in_thread()
    def th_nand_erase_chip(self):
        self.nand_erase_chip()

    # @ScriptCore.dis_output
    def nand_erase_chip(self):
        """nand erase.chip"""
        self.send_command("nand erase.chip", 1)
        self.WaitForString("=>", 15)
        # self.outputbox_append("nand erase.chip 完成")

    # * 完整脚本 ====================

    @ScriptCore.run_in_thread()
    def th_downverboot(self):
        self.downver("boot", 5)

    @ScriptCore.run_in_thread()
    def th_downverversion(self):
        self.downver("version", 30)

    def downver(self, downver, wait, setenv=1):
        """downver"""
        # 更改ip
        if setenv == 1:
            self.send_command(self.setenv_serverip)
            self.send_command("")
            time.sleep(0.3)

        # 尝试 downver
        counter = 0
        downver_count = self.sd.get("script.downver_count")
        while counter < downver_count:
            self.send_command(f"downver {downver}")
            self.statusbox_append(f"尝试 {counter + 1}/{downver_count}", "brown")
            if self.WaitForString("##", 2) == 0:
                self.send_ctrl_c()
                time.sleep(0.5)
            else:
                break
            counter += 1

        def re_setenv():
            if self.setenv_serverip != self.setenv_serverip_default:
                self.send_command("")
                self.send_command(self.setenv_serverip_default)

        if counter != downver_count:
            r = self.WaitForString("=>", wait)
            if r != 0:
                if "Retry" in self.received_data:
                    self.statusbox_append("读取到 Retry, 请重启重试一次", "red")
                    self.fail("请重启重试一次")
                    re = 0
                elif "BootLoader" in self.received_data:
                    self.statusbox_append("读取到 BootLoader, 无法升级", "red")
                    self.fail("无法升级")
                    re = 0
                elif "Skipping bad block" in self.received_data:
                    self.statusbox_append("读取到 Skipping bad block, 可能无法使用", "red")
                    self.fail("需尝试是否能正常启动")
                    re = 1
                else:
                    re = 1
            else:
                self.fail("可能失败, 建议重试一次")
                re = 1
        elif counter == downver_count:
            self.fail("请检查网线是否插紧")
            re = 0

        if setenv == 1:
            re_setenv()
        return re

    @ScriptCore.run_in_thread()
    def th_login(self):
        self.login()

    def login(self, waitstr="=>", event=None):
        """登录"""
        if event:
            event.set()

        target_username = self.sd.get("script.target_username")
        username = self.sd.get("script.username")
        target_password = self.sd.get("script.target_password")
        password = self.sd.get("script.password")

        def login_password(index):
            self.send_command(password[index])
            response = self.WaitForString(waitstr, 3)
            if response != 0:
                """密码正确"""
                self.statusbox_append("登录成功", "green")
                return 1
            else:
                """密码错误"""
                self.fail("密码错误")
                return 0

        self.loop_send("", 2, 0.3)

        if target_username:
            response = self.WaitForString(target_username + [waitstr], 4)
            if response == waitstr:
                self.statusbox_append("已登录", "green")
                return 2
            elif response in target_username:
                """开始账密登录"""
                self.send_command(username[target_username.index(response)], 1)
                response = self.WaitForString(target_password, 2)
                if response != 0:
                    """账号正确"""
                    return login_password(target_password.index(response))
                else:
                    self.statusbar_set(2, "账号错误", "red")
                    self.fail()
                    return 0
            else:
                self.fail("引脚接触不良")
                return 0
        else:
            response = self.WaitForString(target_password + [waitstr], 4)
            if response == waitstr:
                self.statusbox_append("已登录", "green")
                return 2
            elif response in target_password:
                return login_password(target_password.index(response))
            else:
                self.fail("引脚接触不良")
                return 0

    @ScriptCore.run_in_thread()
    def th_normal_upgrade(self):
        self.normal_upgrade()

    def normal_upgrade(self):
        """downver boot, reset, 清配置, downver version"""
        self.stop_auto_upgrade()

        # * 登录
        login_result = self.login()
        if login_result == 0:
            self.start_auto_upgrade()
            return

        # * 延时, 防止bug
        time.sleep(0.3)
        self.output_bg_color(self.settings.color_purple)
        time.sleep(1)
        # * downver boot
        downver_boot_result = self.downver("boot", 3)
        if downver_boot_result == 0:
            self.start_auto_upgrade()
            return

        time.sleep(1)
        self.output_bg_color(self.settings.color_light_yellow)
        # * 重启
        self.send_command("reset", 1)
        reboot_result = self.WaitForString(self.sd.get("gui.normal_match_box").get(), 4)
        if reboot_result == 0:
            self.fail("重启失败")
            self.start_auto_upgrade()
            return

        time.sleep(1)
        if self.login()==0:
            self.start_auto_upgrade()
            return
        time.sleep(0.5)

        # * 清配置组合
        self.send_command("")
        if self.nand_erase_zxic() == 0:
            self.start_auto_upgrade()
            return

        self.output_bg_color(self.settings.color_light_blue)
        # * downver version
        downver_version_result = self.downver("version", 30)
        if downver_version_result != 0:
            self.loop_send("", 5)
            self.success()

        # * 重置auto_upgrade
        self.start_auto_upgrade()

    # xmodem相关 ========================================
    @ScriptCore.run_in_thread()
    def th_auto_xmodem(self):
        self.stop_auto_upgrade()
        self.auto_xmodem()
        self.start_auto_upgrade()

    def auto_xmodem(self):
        """自动x g modem"""
        bin_path = Path(self.sd.get("script.bin_path"))

        self.send_command("x", 1)
        if self.WaitForString("C", 3) == 0:
            self.fail("引脚接触不良")
            return 0

        eventx = threading.Event()
        if self.th_send_xmodem(bin_path / "uboot_uart.bin", event=eventx) == 0:
            return 0
        eventx.wait()
        time.sleep(0.5)

        self.send_command("g", 1)
        if self.WaitForString("C", 3) == 0:
            self.fail("无法升级")
            return 0

        eventg = threading.Event()
        if self.th_send_xmodem(bin_path / "uboot.bin", event=eventg) == 0:
            return 0
        eventg.wait()
        time.sleep(1)

        if self.login() == 0:
            return 0
        self.output_bg_color(self.settings.color_purple)
        
        if self.downver("boot", 5) == 1:
            self.output_bg_color(self.settings.color_light_yellow)
            self.loop_send("", 3)
            self.play_sound(self.settings.sound_success)
            return 1

    # tftp相关 ========================================
    @ScriptCore.run_in_thread()
    def th_up_112z(self):
        """112z升级"""
        r_login = self.login("bldr>")
        if r_login != 0:
            tftp_upload = self.tftp_upload(
                f"{self.bin_path_112z}\\tclinux_allinone_nand"
            )
            if tftp_upload == 1:
                self.send_command("")
                if self.WaitForString("bldr>") == 1:
                    if r_login == 1:
                        self.output_bg_color(self.settings.color_light_blue)
                        # self.statusbox_append(f"请用 flash 0 0x80020000 0x2000000")
                        self.flash_0("flash 0 0x80020000 0x2000000")
                    elif r_login == 2:
                        self.output_bg_color(self.settings.color_light_yellow)
                        # self.statusbox_append(f"请用 flash 0 80020000 2000000")
                        self.flash_0("flash 0 80020000 2000000")
            else:
                self.fail("TFTP文件上传失败")

    @ScriptCore.run_in_thread()
    def th_flash_0(self, flash_0):
        self.flash_0(flash_0)

    def flash_0(self, flash_0):
        self.send_command(flash_0, 0)
        self.send_command("")
        w = self.WaitForString(
            "Write to flash from 80020000 to 0 with 2000000 bytes", 12
        )
        if w == 1:
            self.WaitForString("bldr>", 30)
            self.success()
        else:
            self.fail("命令错误")

    # * 其它 ==================================
    @ScriptCore.run_in_thread()
    def th_try_mm(self):
        # * 尝试账号和密码
        for i in self.settings.zm_known[1]:
            username = i
            for j in self.settings.zm_known[3]:
                self.password = j
                self.statusbox_append(f">{username} >{self.password}")
                r = self.login("bldr>")
                if r != 0:
                    return

        # # * 尝试账号
        # for j in self.settings.zm_known[3]:
        #     self.password = j
        #     self.statusbox_append(f">{username} >{self.password}")
        #     r = self.login("bldr>")
        #     if r != 0:
        #         return

        # # * 尝试密码
        # for j in self.settings.zm_known[1]:
        #     username = j
        #     self.statusbox_append(f">{username} >{self.password}")
        #     r = self.login("bldr>")
        #     if r != 0:
        #         return


# ? ////////////////////////////////////////////////////////////////////////////

    # def old_normal_upgrade(self):
    #     """downver boot, reset, 清配置, downver version"""
    #     self.stop_auto_upgrade()
    #     # * 登录
    #     r = self.login()
    #     # * 延时, 防止bug
    #     time.sleep(0.3)
    #     if r != 0:
    #         self.output_bg_color(self.settings.color_purple)
    #         time.sleep(1)
    #         # * downver boot
    #         r = self.downver("boot", 3)
    #         time.sleep(1)
    #         if r == 1:
    #             self.output_bg_color(self.settings.color_light_yellow)
    #             # * 重启
    #             self.send_command("reset", 1)
    #             r = self.WaitForString(self.sd.get("gui.normal_match_box").get(), 4)
    #             if r != 0:
    #                 # self.output_bg_color()
    #                 self.loop_send("", 2)
    #                 self.login()

    #                 time.sleep(0.5)
    #                 # * 清配置组合
    #                 self.send_command("")
    #                 if self.nand_erase_zxic() == 0:
    #                     self.fail("清配置失败")
    #                     return

    #                 time.sleep(0.5)
    #                 self.send_command("")
    #                 if self.WaitForString("=>") == 1:
    #                     self.output_bg_color(self.settings.color_light_blue)
    #                     # * downver version
    #                     r = self.downver("version", 30)
    #                     if r != 0:
    #                         self.loop_send("", 5)
    #                         self.success()
    #                 else:
    #                     self.fail("引脚接触不良")
    #             else:
    #                 self.fail("重启失败")
    #     # * 重置auto_upgrade
    #     self.start_auto_upgrade()

    # @ScriptCore.run_in_thread()
    # def th_erase_version(self):
    #     """清配置 + version"""
    #     self.send_command("")
    #     self.nand_erase_zxic()
    #     r_downver1 = self.downver("version", 30)
    #     if r_downver1 == 1:
    #         self.success()


# def func_script_thread(self, func_name, func):
#     """脚本线程"""

#     # 线程开始前
#     # 重置一些状态
#     self.statusbar_set(2, "")
#     self.output_bg_color("White")
#     self.statusbar_set(1, f"执行{func_name}中...", "blue")

#     def script():
#         # 脚本
#         func()
#         # 脚本结束后
#         # 防止bug
#         self.statusbar_set(3, self.auto_upgrade)
#         self.statusbar_set(1, f"{func_name}完毕", "green")

#     script_thread = threading.Thread(target=script)
#     script_thread.start()

# self.func_script_thread(inspect.currentframe().f_code.co_name, run_script)

# @ScriptCore.run_in_thread()
# async def th_up_112z(self):
#     """112z升级"""
#     self.statusbox_append('0')
#     r_login = self.login("bldr>")
#     if r_login != 0:
#         self.statusbox_append('1')
#         task = asyncio.create_task(self.tftp_upload("tclinux_allinone_nand"))
#         if self.WaitForString("Starting The TFTP download", 2) == 1:
#             tftp_upload = await task
#             self.statusbox_append('2')
#             self.statusbox_append(tftp_upload)
#             self.send_command("")
#             self.output_bg_color(self.settings.color_purple)

# if r_login == 1:
#     self.send_command("flash 0 0x80020000 0x2000000", 1)
# elif r_login == 2:
#     self.send_command("flash 0 80020000 2000000", 1)
# self.statusbox_append("flash 0 中……", "blue")
# self.send_command("")
# self.WaitForString("bldr>", 30)
# self.output_bg_color(self.settings.color_success)
# else:
#         self.statusbar_set(2,"TFTP文件上传失败", "red")
#         self.output_bg_color(self.settings.color_red)

# Starting = self.th_WaitForString("Starting the TFTP download", 10)

#
# "整数": "int",
# "浮点数": "float",
# "列表": "list",
# "元组": "tuple",
# "字符串": "str",
# "集合": "set",
# "字典": "dict",
# "导入模块": "import",
# "输入": "input",
