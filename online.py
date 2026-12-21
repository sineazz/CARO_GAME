
import pygame
import audio
import socket
import threading


# =======================================================
# 1. CLASS MÀN HÌNH ONLINE
# =======================================================
class OnlineScreen:
    def __init__(self):
        fonts = ["segoe ui", "arial", "tahoma"]

        self.title_font = pygame.font.SysFont(fonts, 32, bold=True)
        self.label_font = pygame.font.SysFont(fonts, 21, bold=True)
        self.input_font = pygame.font.SysFont(fonts, 19)

        # 1. Nút Back và Connect
        self.rect_back = pygame.Rect(40, 30, 200, 60)
        self.rect_connect = pygame.Rect(1040, 30, 200, 60)

        # 2. Ô nhập IP đối thủ
        self.ip_rect = pygame.Rect(440, 330, 400, 50)
        self.opponent_id = ""
        self.max_length = 45
        self.input_active = False

        # 3. Hộp thoại xác nhận lời mời
        self.accept_rect = pygame.Rect(480, 410, 140, 50)
        self.decline_rect = pygame.Rect(660, 410, 140, 50)

        self.invitation_active = False
        self.invitation_ip = None

        self.status_message = ""

        # 4. Trạng thái game
        self.next_state = None
        self.opponent_ip = None

        # 5. Khởi tạo UDP Socket
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind(("0.0.0.0", 5000))

        self.running = True

        # Khởi chạy luồng nhận tin nhắn
        self.recv_thread = threading.Thread(
            target=self.receive_messages,
            daemon=True
        )
        self.recv_thread.start()

    # =======================================================
    # 2. TRUYỀN NHẬN DỮ LIỆU
    # =======================================================

    # Gửi tin nhắn đến đối thủ
    def send_message(self, message, ip):
        self.s.sendto(
            message.encode("utf-8"),
            (ip, 5000)
        )

    # Nhận tin nhắn từ đối thủ
    def receive_messages(self):
        while self.running:
            try:
                data, addr = self.s.recvfrom(1024)
                message = data.decode("utf-8")

                if message == "INVITE":
                    self.invitation_ip = addr[0]
                    self.invitation_active = True

                elif message == "OK":
                    # Bên gửi lời mời mặc định là X
                    self.opponent_ip = addr[0]
                    self.next_state = "OGAME"

                elif message == "DECLINE":
                    self.status_message = "Opponent declined!"

            except:
                break

    # =======================================================
    # 3. XỬ LÝ KẾT NỐI
    # =======================================================

    # Gửi lời mời đến đối thủ
    def connect(self):
        ip = self.opponent_id.strip()

        if not ip:
            self.status_message = "Please enter Opponent IP!"
            return

        self.opponent_ip = ip
        self.send_message("INVITE", ip)
        self.status_message = "Waiting for response..."

    # Đồng ý lời mời
    def accept_invitation(self):
        ip = self.invitation_ip

        self.send_message("OK", ip)

        self.invitation_active = False
        self.invitation_ip = None

        # Bên nhận lời mời mặc định là Y
        return "OGAME", ip, 1

    # Từ chối lời mời
    def decline_invitation(self):
        self.send_message("DECLINE", self.invitation_ip)

        self.invitation_active = False
        self.invitation_ip = None
        self.status_message = "Invitation declined!"

    # =======================================================
    # 4. XỬ LÝ SỰ KIỆN
    # =======================================================
    def handle_event(self, event):

        # Kiểm tra phản hồi OK từ đối thủ
        if self.next_state == "OGAME":
            self.next_state = None

            # Bên gửi lời mời mặc định là X
            return "OGAME", self.opponent_ip, 0

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            # Nút Back
            if self.rect_back.collidepoint(event.pos):
                audio.UI_game("click")
                pygame.key.stop_text_input()
                self.input_active = False
                return "START"

            # Nút Accept
            if self.invitation_active and self.accept_rect.collidepoint(event.pos):
                audio.UI_game("click")
                return self.accept_invitation()

            # Nút Decline
            if self.invitation_active and self.decline_rect.collidepoint(event.pos):
                audio.UI_game("click")
                self.decline_invitation()
                return None

            # Nút Connect
            if self.rect_connect.collidepoint(event.pos):
                audio.UI_game("click")
                self.connect()
                return None

            # Click vào ô nhập IP
            self.input_active = self.ip_rect.collidepoint(event.pos)

            if self.input_active:
                pygame.key.start_text_input()
            else:
                pygame.key.stop_text_input()

        # Nhập IP
        elif event.type == pygame.TEXTINPUT and self.input_active:
            if len(self.opponent_id) + len(event.text) <= self.max_length:
                self.opponent_id += event.text

        # Xử lý phím
        elif event.type == pygame.KEYDOWN and self.input_active:
            if event.key == pygame.K_BACKSPACE:
                self.opponent_id = self.opponent_id[:-1]

            elif event.key == pygame.K_RETURN:
                self.connect()

        return None

    # =======================================================
    # 5. VẼ GIAO DIỆN
    # =======================================================
    def draw(self, surface):
        surface.fill((255, 194, 203))

        mouse_pos = pygame.mouse.get_pos()

        # 1. Nút Back
        back_color = (
            (230, 126, 34)
            if self.rect_back.collidepoint(mouse_pos)
            else (243, 156, 18)
        )

        pygame.draw.rect(surface, back_color, self.rect_back, border_radius=10)
        pygame.draw.rect(surface, (180, 110, 10), self.rect_back, 2, border_radius=10)

        txt_back = self.label_font.render("Back", True, (255, 255, 255))
        surface.blit(txt_back, txt_back.get_rect(center=self.rect_back.center))

        # 2. Tiêu đề
        title = self.title_font.render("ONLINE", True, (41, 128, 185))
        surface.blit(title, title.get_rect(center=(640, 56)))

        # 3. Nút Connect
        connect_color = (
            (39, 174, 96)
            if self.rect_connect.collidepoint(mouse_pos)
            else (46, 204, 113)
        )

        pygame.draw.rect(surface, connect_color, self.rect_connect, border_radius=10)
        pygame.draw.rect(surface, (30, 132, 73), self.rect_connect, 2, border_radius=10)

        txt_connect = self.label_font.render("Connect", True, (255, 255, 255))
        surface.blit(txt_connect, txt_connect.get_rect(center=self.rect_connect.center))

        # 4. Ô nhập IP đối thủ
        lbl_id = self.label_font.render("Opponent IP", True, (50, 50, 50))
        surface.blit(lbl_id, (self.ip_rect.x, self.ip_rect.y - 35))

        pygame.draw.rect(surface, (255, 255, 255), self.ip_rect, border_radius=6)

        border_color = (
            (41, 128, 185)
            if self.input_active
            else (180, 180, 180)
        )

        pygame.draw.rect(
            surface,
            border_color,
            self.ip_rect,
            3 if self.input_active else 2,
            border_radius=6
        )

        display_text = self.opponent_id
        if self.input_active:
            display_text += "|"

        txt_id = self.input_font.render(display_text, True, (30, 30, 30))

        surface.blit(
            txt_id,
            (
                self.ip_rect.x + 12,
                self.ip_rect.centery - txt_id.get_height() // 2
            )
        )

        # 5. Thông báo trạng thái
        if self.status_message:
            status = self.input_font.render(
                self.status_message, True, (50, 50, 50)
            )
            surface.blit(status, status.get_rect(center=(640, 420)))

        # 6. Hộp thoại xác nhận lời mời
        if self.invitation_active:
            overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            surface.blit(overlay, (0, 0))

            dialog = pygame.Rect(340, 260, 600, 250)

            pygame.draw.rect(surface, (255, 255, 255), dialog, border_radius=12)
            pygame.draw.rect(surface, (41, 128, 185), dialog, 3, border_radius=12)

            title = self.label_font.render(
                "GAME INVITATION", True, (41, 128, 185)
            )
            surface.blit(title, title.get_rect(center=(640, 305)))

            info = self.input_font.render(
                f"{self.invitation_ip} wants to play with you!",
                True, (50, 50, 50)
            )
            surface.blit(info, info.get_rect(center=(640, 365)))

            # Nút Accept
            accept_color = (
                (39, 174, 96)
                if self.accept_rect.collidepoint(mouse_pos)
                else (46, 204, 113)
            )

            pygame.draw.rect(surface, accept_color, self.accept_rect, border_radius=8)

            accept_text = self.label_font.render(
                "Accept", True, (255, 255, 255)
            )
            surface.blit(
                accept_text,
                accept_text.get_rect(center=self.accept_rect.center)
            )

            # Nút Decline
            decline_color = (
                (192, 57, 43)
                if self.decline_rect.collidepoint(mouse_pos)
                else (231, 76, 60)
            )

            pygame.draw.rect(surface, decline_color, self.decline_rect, border_radius=8)

            decline_text = self.label_font.render(
                "Decline", True, (255, 255, 255)
            )
            surface.blit(
                decline_text,
                decline_text.get_rect(center=self.decline_rect.center)
            )
