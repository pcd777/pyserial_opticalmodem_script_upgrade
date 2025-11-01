import os, inspect, json, pprint, time

import core.com_ini as com_ini
from core.com_script_core import ScriptCore


class Parse:
    def __init__(self, ch_dic, A_sub_class, sd, ch_funcs_box):
        self.keyword_map = {
            "如果": "if",
            "否则": "else",
            "如则": "elif",
            "当": "while",
            "循环": "for",
            "在": "in",
            "返回": "return",
            "中断": "break",
            "继续": "continue",
            "跳过": "pass",
            #
            "删除": "del",
            "拉姆达": "lambda",
            "非本地": "nonlocal",
            "抛出异常": "raise",
            "上下文": "with",
            "生成": "yield",
            #
            "真": "True",
            "假": "False",
            "是": "is",
            "且": "and",
            "或": "or",
            "不": "not",
            "断言": "assert",
            #
            "定义函数": "def",
            "类": "class",
            "自身": "self",
            "初始化": "init",
            "导入": "import",
            "从": "from",
            "作为": "as",
            "全局": "global",
            #
            "尝试": "try",
            "捕获": "except",
            "最终": "finally",
            #
            "类型": "type",
            "空": "None",
            "字符串": "str",
            "整数": "int",
            "浮点数": "float",
            "列表": "list",
            "元组": "tuple",
            "字典": "dict",
            "集合": "set",
            #
            "打印": "print",
            "延时": "time.sleep",
            ###
            "暂停自动升级": "self.stop_auto_upgrade",
            "开启自动升级": "self.start_auto_upgrade",
            "发送命令": "self.send_command",
            "发送CtrlC": "self.send_ctrl_c",
            "等待字符": "self.WaitForString",
            "循环发送": "self.loop_send",
            #
            "downver升级": "self.downver",
            "清配置单个": "self.nand_erase",
            "清配置组合": "self.nand_erase_zxic",
            "nand_chip": "self.nand_erase_chip",
            "登录": "self.login",
            "普通升级": "self.normal_upgrade",
            #
            "写入输出框": "self.outputbox_append",
            "写入状态框": "self.statusbox_append",
            "写入状态栏": "self.statusbar_set",
            "设置输出框颜色": "self.output_bg_color",
            #
            "@在线程中运行": "@Script2.run_in_thread",
            "@不显示输出": "@Script2.dis_output",
            "提示成功": "self.success",
            "提示信息": "self.info",
            "提示失败": "self.fail",
            #
            "暂停显示": "self.output_display = False",
            "恢复显示": "self.output_display = True",
            #
            "白色": "white",
            "黑色": "black",
            "蓝色": "blue",
            "黄色": "yellow",
            "绿色": "green",
            "红色": "red",
            "紫色": "purple",
            #
            "预设黄色": "self.settings.color_light_yellow",
            "预设紫色": "self.settings.color_purple",
            "预设蓝色": "self.settings.color_light_blue",
            "预设绿色": "self.settings.color_success",
            "预设红色": "self.settings.color_red",
        }
        # 按关键词长度排序，确保长词优先匹配
        self.sorted_keywords = sorted(self.keyword_map.keys(), key=len, reverse=True)

        # self.ch_filenames=["中文_库.py", "中文.py"]
        # self.ch_paths = [self.A_ScriptDir / ch_file for ch_file in self.ch_filenames]

        self.ch_dic = ch_dic
        self.A_sub_class = A_sub_class
        self.sd = sd
        self.ch_funcs_box = ch_funcs_box

    def tokenize(self, line):
        """分词"""
        tokens = []
        i = 0
        while i < len(line):
            # 处理行首缩进及中间空格
            if line[i].isspace():
                space = ""
                while i < len(line) and line[i].isspace():
                    space += line[i]
                    i += 1
                tokens.append(space)
            # 处理字符串
            elif line[i] in ('"', "'"):
                quote = line[i]
                i += 1
                string = quote
                while i < len(line) and line[i] != quote:
                    string += line[i]
                    i += 1
                string += quote
                i += 1
                tokens.append(string)
            # 处理数字（整数和浮点数）
            elif line[i].isdigit() or (
                line[i] == "." and i + 1 < len(line) and line[i + 1].isdigit()
            ):
                num = ""
                while i < len(line) and (line[i].isdigit() or line[i] == "."):
                    num += line[i]
                    i += 1
                tokens.append(num)
            # 处理标识符和关键字
            elif line[i].isalpha() or line[i] == "_":
                ident = ""
                while i < len(line) and (line[i].isalnum() or line[i] == "_"):
                    ident += line[i]
                    i += 1
                tokens.append(ident)
            # 处理运算符和标点符号
            elif line[i] in (
                "=",
                "(",
                ")",
                ",",
                ".",
                ":",
                "[",
                "]",
                "{",
                "}",
                "+",
                "-",
                "*",
                "/",
                "%",
                "!",
                "<",
                ">",
                "@",
            ):
                tokens.append(line[i])
                i += 1
            else:
                i += 1
        # print(tokens)
        return tokens

    def parse_script(self, lines):
        """解析代码块"""
        # in_multiline_comment = False
        # self.parsed_code = {"other": ""}
        ch_fn_names = []
        combined_code = ""

        for line in lines:
            # * 处理单行注释
            # line = line.split("#", 1)[0]
            if line.lstrip().startswith("#"):
                continue
            # # * 处理 """ 和 '''
            # if '"""' in line or "'''" in line:
            #     in_multiline_comment = not in_multiline_comment
            #     line = line.replace('"""', "").replace("'''", "")
            #     translated_line = "".join(translated_tokens)
            #     continue
            # if in_multiline_comment or not line.strip():
            #     translated_line = "".join(translated_tokens)
            #     continue

            # * 分词处理
            tokens = self.tokenize(line)
            translated_tokens = []
            for token in tokens:
                # 严格匹配，仅当整个分词和中文关键字完全相同时才替换
                if token in self.keyword_map:
                    translated_token = self.keyword_map[token]
                else:
                    translated_token = token
                translated_tokens.append(translated_token)
            # 拼接分词结果
            translated_line = "".join(translated_tokens)
            # print(translated_line, end="")

            # * 检查行
            if translated_line.startswith("def"):
                func_name = (
                    translated_line.strip().split("def ")[1].split("(")[0].strip()
                )
                ch_fn_names.append(func_name)
                combined_code += translated_line
            elif translated_line.startswith("设置"):
                dic_str = translated_line.strip().split("=")[1].strip()
                self.ch_dic["ch_settings"] = json.loads(dic_str)
            else:
                combined_code += translated_line
        combined_code += "\n"

        if self.ch_dic["ch_settings"].get("打印所有", 0) == 1:
            pprint.pprint(f"脚本 ==> {combined_code}")
            pprint.pprint(f"\n函数 ==> {ch_fn_names}")

        return combined_code, ch_fn_names

    def parse_file(self, force=False):
        """读取解析文件"""
        # 获取每个文件的当前修改时间
        current_modified_time = {}
        for filename, path in zip(self.ch_dic["ch_filenames"], self.ch_dic["ch_paths"]):
            current_modified_time[filename] = os.path.getmtime(path)

        # 找出发生改变的文件的索引位置
        changed_indices = []
        for index, filename in enumerate(self.ch_dic["ch_filenames"]):
            last_time = self.ch_dic["ch_last_modified_time"].get(filename)
            current_time = current_modified_time[filename]
            if last_time is None or last_time != current_time:
                changed_indices.append(index)

        if not force:
            # 如果没有文件改变，直接返回
            if not changed_indices:
                return None

        # 仅在检测到文件更改后更新修改时间
        self.ch_dic["ch_last_modified_time"] = current_modified_time

        # 仅读取发生改变的文件内容
        for index in changed_indices:
            file_name = self.ch_dic["ch_filenames"][index]
            path = self.ch_dic["ch_paths"][index]
            with open(path, "r", encoding="utf-8") as file:
                lines = file.readlines()
                self.A_sub_class.statusbox_append(
                    f"已重新读取  {file_name}  文件", "blue"
                )

            # 解析文件
            self.ch_dic["ch_parsed_codes"][index], self.ch_dic["ch_fn_names"][index] = (
                self.parse_script(lines)
            )

        # 添加到下拉框
        self.ch_dic["flattened_ch_fn_names"] = [
            name for sublist in self.ch_dic["ch_fn_names"] for name in sublist
        ]
        self.ch_funcs_box["values"] = [
            key.replace(self.ch_dic["ch_prefix"], "")
            for key in self.ch_dic["flattened_ch_fn_names"]
            if key.startswith(self.ch_dic["ch_prefix"])
        ]
        # 下拉框未选时更新选择
        if self.ch_funcs_box.get() == "":
            try:
                self.ch_funcs_box.current(
                    int(com_ini.ini_read("settings", "select_ch_func"))
                )
            except Exception as e:
                print(f"读取 select_ch_func 失败: {e}")

        combined_code = "".join(
            [code for code in self.ch_dic["ch_parsed_codes"] if code]
        )
        self.ch_dic["combined_code"] = combined_code
        for c in self.sd.get("var.instance").sub_classes:
            c.add_namespace()

        return True
