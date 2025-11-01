import os
from tftpy.TftpClient import TftpClient

def upload_file(local_file_path, remote_ip='192.168.1.1', remote_port=69, local_ip='192.168.1.101'):
    """
    上传文件到远程开发板
    :param local_file_path: 本地文件路径
    :param remote_ip: 远程开发板的 IP 地址，默认为 192.168.1.1
    :param remote_port: 远程开发板的端口号，默认为 69
    :param local_ip: 本地电脑的 IP 地址，默认为 192.168.1.101
    """
    try:
        # 从本地文件路径中提取文件名
        remote_file_name = os.path.basename(local_file_path)
        # 初始化客户端
        client = TftpClient(host=remote_ip, port=remote_port, localip=local_ip)
        # 执行上传操作
        client.upload(remote_file_name, local_file_path)
        return 1, "文件上传成功"
    except Exception as e:
        return 0, f"文件上传失败: {e}"


if __name__ == '__main__':
    # 示例用法
    local_path = 'path/to/local/file.txt'
    status, msg = upload_file(local_path)
    print(msg)

