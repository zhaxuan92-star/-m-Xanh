import json
import zlib

class FastSync:
    """Bộ nén và tăng tốc đường truyền cho Phong OS"""
    @staticmethod
    def compress(data):
        """Nén dữ liệu JSON để gửi đi nhanh gấp 5 lần"""
        json_str = json.dumps(data, separators=(',', ':'))
        return zlib.compress(json_str.encode('utf-8'))

    @staticmethod
    def decompress(binary_data):
        """Giải nén dữ liệu nhận được"""
        try:
            json_str = zlib.decompress(binary_data).decode('utf-8')
            return json.loads(json_str)
        except:
            return None

    @staticmethod
    def optimize_buffer(sock):
        """Mở rộng băng thông Socket cho Note 8"""
        import socket
        # Ép Socket dùng Buffer lớn hơn (1MB thay vì 4KB mặc định)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1048576)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 1048576)

