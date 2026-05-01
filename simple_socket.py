from socket import socket, AF_INET, SOCK_STREAM, SOL_SOCKET, SO_REUSEADDR, IPPROTO_TCP, TCP_NODELAY

HEADER, FORMAT = 64, "utf-8"

class Client:
    def __init__(self, servip: str, port: int) -> None:
        self.servip = servip
        self.port = port
        self.client = None
        self.connected = False # BIẾN QUAN TRỌNG ĐỂ APP KHÔNG BỊ LỖI

    def connect(self) -> None:
        try:
            self.client = socket(AF_INET, SOCK_STREAM)
            # Tối ưu đường truyền giống gốc của bạn
            self.client.setsockopt(IPPROTO_TCP, TCP_NODELAY, 1)
            ADDR = (self.servip, self.port)
            self.client.connect(ADDR)
            self.connected = True
            print("[SOCKET] Đã kết nối tới Server của Phong!")
        except Exception as e:
            self.connected = False
            print(f"[SOCKET] Kết nối thất bại: {e}")

    def send(self, msg: str) -> None:
        if not self.connected: return
        try:
            message = msg.encode(FORMAT)
            msg_length = len(message)
            send_length = str(msg_length).encode(FORMAT)
            send_length += b" " * (HEADER - len(send_length))
            
            self.client.sendall(send_length)
            self.client.sendall(message)
        except:
            self.connected = False

    def rcv(self) -> str:
        if not self.connected: return ""
        try:
            raw_length = self.client.recv(HEADER).decode(FORMAT).strip()
            if not raw_length: return ""
            
            msg_length = int(raw_length)
            msg = []
            total_received = 0
            while total_received < msg_length:
                # Nhận dữ liệu theo từng khối để tránh bị thiếu
                data = self.client.recv(min(msg_length - total_received, 4096))
                if not data: break
                total_received += len(data)
                msg.append(data)
            return b"".join(msg).decode(FORMAT)
        except:
            self.connected = False
            return ""

    def close(self) -> None:
        if self.client:
            self.client.close()
        self.connected = False


class Server:
    def __init__(self, ip: str, port: int) -> None:
        self.ip = ip
        self.port = port
        self.conns = []

    def start(self) -> None:
        self.server = socket(AF_INET, SOCK_STREAM)
        # Fix lỗi "Address already in use" thần thánh
        self.server.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        ADDR = (self.ip, self.port)
        self.server.bind(ADDR)
        print(f"[SERVER] Đang chạy tại {self.ip}:{self.port}")

    def lsn(self, num_conns: int = 0) -> None:
        self.server.listen(num_conns)

    def accept(self) -> tuple[socket, str]:
        conn, addr = self.server.accept()
        conn.setsockopt(IPPROTO_TCP, TCP_NODELAY, 1)
        self.conns.append(conn)
        return conn, addr

    def send(self, conns: list[socket], msg: str) -> None:
        message = msg.encode(FORMAT)
        msg_length = len(message)
        send_length = str(msg_length).encode(FORMAT)
        send_length += b" " * (HEADER - len(send_length))
        
        for conn in conns[:]: # Dùng bản sao để tránh lỗi khi remove
            try:
                conn.sendall(send_length)
                conn.sendall(message)
            except:
                self.close(conn)

    def rcv(self, conn: socket) -> str:
        try:
            raw_length = conn.recv(HEADER).decode(FORMAT).strip()
            if not raw_length: return ""
            
            msg_length = int(raw_length)
            msg = []
            total_received = 0
            while total_received < msg_length:
                data = conn.recv(min(msg_length - total_received, 4096))
                if not data: break
                total_received += len(data)
                msg.append(data)
            return b"".join(msg).decode(FORMAT)
        except:
            self.close(conn)
            return ""

    def close(self, conn: socket) -> None:
        if conn in self.conns:
            conn.close()
            self.conns.remove(conn)
            print("[SERVER] Đã dọn dẹp một kết nối lỗi.")

