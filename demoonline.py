import socket
import threading

# Khởi tạo socket UDP
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Bind (gắn) socket vào tất cả địa chỉ IP của máy trên cổng 5000 để lắng nghe tin nhắn đến
s.bind(('0.0.0.0', 5000))

ipop = input('Friend IP: ')
port = 5000
run = True

# Hàm dùng cho luồng nhận tin nhắn
def receive_messages():
    while run:
        try:
            data, addr = s.recvfrom(1024)
            # In tin nhắn nhận được mà không làm hỏng dòng đang nhập
            print(f"\n[{addr[0]}]: {data.decode('utf-8')}\nNhap tin nhan: ", end="")
        except:
            break

# Tạo và khởi chạy luồng nhận tin nhắn chạy ngầm (daemon=True để tự tắt khi thoát chương trình)
recv_thread = threading.Thread(target=receive_messages, daemon=True)
recv_thread.start()

print("Bat dau tro chuyen (go 'exit' de thoat)...")

# Luồng chính dùng để gửi tin nhắn
while run:
    data = input('Nhap tin nhan: ')
    if data.lower() == 'exit':
        run = False
        break
    s.sendto(
        data.encode('utf-8'),
        (ipop, port)
    )

s.close()
