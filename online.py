
import pygame
import socket
import threading
import audio


# =========================================================
# 1. CORE - NETWORK
# =========================================================

class OnlineCore:
    def __init__(self):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind(("0.0.0.0", 5000))

        self.running = True
        self.invitation_ip = None
        self.result = None
        self.status = None

        self.recv_thread = threading.Thread(
            target=self.receive,
            daemon=True
        )
        self.recv_thread.start()

    def send(self, message, ip):
        self.s.sendto(message.encode("utf-8"), (ip, 5000))

    def receive(self):
        while self.running:
            try:
                data, addr = self.s.recvfrom(1024)
                message = data.decode("utf-8")

                if message == "INVITE":
                    self.invitation_ip = addr[0]

                elif message == "OK":
                    self.result = ("OGAME", addr[0], 0)

                elif message == "DECLINE":
                    self.status = "Opponent declined!"

            except OSError:
                break

    def close_network(self):
        self.running = False

        try:
            self.s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        self.s.close()
        self.recv_thread.join()


# =========================================================
# 2. UI - GIAO DIỆN
# =========================================================

class OnlineScreen:
    def __init__(self):
        fonts = ["segoe ui", "arial", "tahoma"]

        self.title_font = pygame.font.SysFont(fonts, 32, bold=True)
        self.label_font = pygame.font.SysFont(fonts, 21, bold=True)
        self.input_font = pygame.font.SysFont(fonts, 19)

        self.rect_back = pygame.Rect(40, 30, 200, 60)
        self.rect_connect = pygame.Rect(1040, 30, 200, 60)

        self.ip_rect = pygame.Rect(440, 330, 400, 50)
        self.opponent_id = ""
        self.max_length = 45
        self.input_active = False

        self.accept_rect = pygame.Rect(480, 410, 140, 50)
        self.decline_rect = pygame.Rect(660, 410, 140, 50)

        self.status_message = ""

        self.core = OnlineCore()

    def handle_event(self, event):

        # Người gửi nhận OK
        if self.core.result is not None:
            result = self.core.result
            self.core.close_network()
            return result

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            # Back
            if self.rect_back.collidepoint(event.pos):
                audio.UI_game("click")
                pygame.key.stop_text_input()
                self.input_active = False

                self.core.close_network()
                return "START", None, None

            # Accept
            if (
                self.core.invitation_ip is not None
                and self.accept_rect.collidepoint(event.pos)
            ):
                audio.UI_game("click")

                ip = self.core.invitation_ip
                self.core.send("OK", ip)
                self.core.close_network()

                return "OGAME", ip, 1

            # Decline
            elif (
                self.core.invitation_ip is not None
                and self.decline_rect.collidepoint(event.pos)
            ):
                audio.UI_game("click")

                self.core.send("DECLINE", self.core.invitation_ip)
                self.core.invitation_ip = None

            # Connect
            elif self.rect_connect.collidepoint(event.pos):
                audio.UI_game("click")

                ip = self.opponent_id.strip()

                if ip:
                    self.core.send("INVITE", ip)
                    self.status_message = "Waiting for response..."
                else:
                    self.status_message = "Please enter Opponent IP!"

            # Input
            else:
                self.input_active = self.ip_rect.collidepoint(event.pos)

                if self.input_active:
                    pygame.key.start_text_input()
                else:
                    pygame.key.stop_text_input()

        elif event.type == pygame.TEXTINPUT and self.input_active:
            if len(self.opponent_id) + len(event.text) <= self.max_length:
                self.opponent_id += event.text

        elif event.type == pygame.KEYDOWN and self.input_active:
            if event.key == pygame.K_BACKSPACE:
                self.opponent_id = self.opponent_id[:-1]

            elif event.key == pygame.K_RETURN:
                ip = self.opponent_id.strip()

                if ip:
                    self.core.send("INVITE", ip)
                    self.status_message = "Waiting for response..."

        # Status
        if self.core.status is not None:
            self.status_message = self.core.status
            self.core.status = None

        return "ONLINE", None, None

    def draw(self, surface):
        surface.fill((255, 194, 203))

        mouse_pos = pygame.mouse.get_pos()

        # Back
        back_color = (
            (230, 126, 34)
            if self.rect_back.collidepoint(mouse_pos)
            else (243, 156, 18)
        )

        pygame.draw.rect(surface, back_color, self.rect_back, border_radius=10)

        txt = self.label_font.render("Back", True, (255, 255, 255))
        surface.blit(txt, txt.get_rect(center=self.rect_back.center))

        # Title
        title = self.title_font.render("ONLINE", True, (41, 128, 185))
        surface.blit(title, title.get_rect(center=(640, 56)))

        # Connect
        connect_color = (
            (39, 174, 96)
            if self.rect_connect.collidepoint(mouse_pos)
            else (46, 204, 113)
        )

        pygame.draw.rect(
            surface, connect_color, self.rect_connect, border_radius=10
        )

        txt = self.label_font.render("Connect", True, (255, 255, 255))
        surface.blit(txt, txt.get_rect(center=self.rect_connect.center))

        # IP input
        lbl = self.label_font.render("Opponent IP", True, (50, 50, 50))
        surface.blit(lbl, (self.ip_rect.x, self.ip_rect.y - 35))

        pygame.draw.rect(
            surface, (255, 255, 255), self.ip_rect, border_radius=6
        )

        border_color = (
            (41, 128, 185) if self.input_active else (180, 180, 180)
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

        txt = self.input_font.render(display_text, True, (30, 30, 30))

        surface.blit(
            txt,
            (
                self.ip_rect.x + 12,
                self.ip_rect.centery - txt.get_height() // 2
            )
        )

        # Status
        if self.status_message:
            txt = self.input_font.render(
                self.status_message, True, (50, 50, 50)
            )
            surface.blit(txt, txt.get_rect(center=(640, 470)))

        # Invitation
        if self.core.invitation_ip is not None:
            overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            surface.blit(overlay, (0, 0))

            dialog = pygame.Rect(340, 260, 600, 250)

            pygame.draw.rect(
                surface, (255, 255, 255), dialog, border_radius=12
            )

            pygame.draw.rect(
                surface, (41, 128, 185), dialog, 3, border_radius=12
            )

            title = self.label_font.render(
                "GAME INVITATION", True, (41, 128, 185)
            )
            surface.blit(title, title.get_rect(center=(640, 305)))

            info = self.input_font.render(
                f"{self.core.invitation_ip} wants to play with you!",
                True, (50, 50, 50)
            )
            surface.blit(info, info.get_rect(center=(640, 365)))

            # Accept
            pygame.draw.rect(
                surface, (46, 204, 113), self.accept_rect, border_radius=8
            )

            txt = self.label_font.render(
                "Accept", True, (255, 255, 255)
            )
            surface.blit(txt, txt.get_rect(center=self.accept_rect.center))

            # Decline
            pygame.draw.rect(
                surface, (231, 76, 60), self.decline_rect, border_radius=8
            )

            txt = self.label_font.render(
                "Decline", True, (255, 255, 255)
            )
            surface.blit(txt, txt.get_rect(center=self.decline_rect.center))
