import os

# 当前文件的绝对路径
current_file_path = os.path.abspath(__file__)
# 当前文件所在目录的绝对路径
current_dir_path = os.path.dirname(current_file_path)
# ini配置文件的绝对路径
config_file = os.path.dirname(current_dir_path) + "\\config.ini"

import configparser

# * 创建对象
config = configparser.ConfigParser(interpolation=None)
config.read(config_file, encoding="utf-8")


def ini_read(section, key, default=None):
    try:
        value = config.get(section, key)
        # print(f"获取了: {key}: {value}")
        return value
    except:
        return default


def ini_set(section, key, value):
    config.read(config_file, encoding="utf-8")
    config.set(section, key, str(value))
    with open(config_file, "w", encoding="utf-8") as configfile:
        config.write(configfile)
    # print(f"设置了: {key}: {value}")


# * 读取配置
# * self.zm = com_ini.config.get("settings", "settings")

# * 修改配置
# * com_ini.config.set("settings", "radio", str(self.radio_var.get()))
# * with open(com_ini.ini, "w") as configfile:
# *     com_ini.config.write(configfile)

# * com_ini.config['settings']['key1'] = 'new_value'
# * com_ini.config.write()

# def read_ini_with_comments(file_path, encoding='utf-8'):
#     """读取 INI 文件并保存注释"""
#     config = configparser.ConfigParser()
#     with open(file_path, 'r', encoding=encoding) as file:
#         lines = file.readlines()

#     comments = []
#     content_lines = []
#     for i, line in enumerate(lines):
#         if line.strip().startswith('#') or line.strip().startswith(';'):
#             comments.append((i, line.strip()))
#         else:
#             content_lines.append(line)

#     # 将内容合并成一个字符串，然后读取
#     content = ''.join(content_lines)
#     config.read_string(content)

#     return config, comments

# def write_ini_with_comments(file_path, config, comments, encoding='utf-8'):
#     """写入 INI 文件并恢复注释"""
#     with open(file_path, 'w', encoding=encoding) as file:
#         lines = []
#         for section in config.sections():
#             lines.append(f"[{section}]\n")
#             for key, value in config.items(section):
#                 lines.append(f"{key} = {value}\n")
#             lines.append('\n')

#         # 插入注释
#         for i, comment in comments:
#             if i < len(lines):
#                 lines.insert(i, comment + '\n')

#         file.writelines(lines)

# # * 读取 INI 文件并保存注释
# config, comments = read_ini_with_comments(ini)

# # * 修改配置
# config.set('settings', 'block', '3')

# # * 写入 INI 文件并恢复注释
# write_ini_with_comments(ini, config, comments)
