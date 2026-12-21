
import pygame
import audio


class OnlineScreen:
    def __init__(self):
        fonts = ["segoe ui", "arial", "tahoma"]

        self.title_font = pygame.font.SysFont(fonts, 32, bold=True)
        self.label_font = pygame.font.SysFont(fonts, 21, bold=True)
        self.input_font = pygame.font.SysFont(fonts, 19)

        # --- BUTTONS ---
        self.rect_back = pygame.Rect(40, 30, 200, 60)
        self.rect_connect = pygame.Rect(1040, 30, 200, 60)

        # --- OPPONENT ID INPUT ---
        self.ip_rect = pygame.Rect(440, 330, 400, 50)
        self.opponent_id = ""
        self.max_length = 45
        self.input_active = False

        # --- STATUS ---
        self.status_message = ""

    # ===================================================
    # CONNECT
    # ===================================================
    def connect(self):
        opponent_id = self.opponent_id.strip()

        if not opponent_id:
            self.status_message = "Please enter Opponent ID!"
            return

        self.status_message = "Connecting..."

        # TODO: Xử lý kết nối đối thủ tại đây
        print("Opponent ID:", opponent_id)

    # ===================================================
    # HANDLE EVENT
    # ===================================================
    def handle_event(self, event):

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            # BACK
            if self.rect_back.collidepoint(event.pos):
                audio.UI_game("click")
                pygame.key.stop_text_input()
                self.input_active = False
                return "START"

            # CONNECT
            elif self.rect_connect.collidepoint(event.pos):
                audio.UI_game("click")
                self.connect()
                return None

            # INPUT FOCUS
            self.input_active = self.ip_rect.collidepoint(event.pos)

            if self.input_active:
                pygame.key.start_text_input()
            else:
                pygame.key.stop_text_input()

        # TEXT INPUT
        elif event.type == pygame.TEXTINPUT and self.input_active:
            if len(self.opponent_id) + len(event.text) <= self.max_length:
                self.opponent_id += event.text

        # KEYBOARD
        elif event.type == pygame.KEYDOWN and self.input_active:

            if event.key == pygame.K_BACKSPACE:
                self.opponent_id = self.opponent_id[:-1]

            elif event.key == pygame.K_RETURN:
                self.connect()

        return None

    # ===================================================
    # DRAW
    # ===================================================
    def draw(self, surface):
        surface.fill((255, 194, 203))

        mouse_pos = pygame.mouse.get_pos()

        # --- BACK BUTTON ---
        back_color = (
            (230, 126, 34)
            if self.rect_back.collidepoint(mouse_pos)
            else (243, 156, 18)
        )

        pygame.draw.rect(
            surface,
            back_color,
            self.rect_back,
            border_radius=10
        )

        pygame.draw.rect(
            surface,
            (180, 110, 10),
            self.rect_back,
            2,
            border_radius=10
        )

        txt_back = self.label_font.render(
            "Back", True, (255, 255, 255)
        )

        surface.blit(
            txt_back,
            txt_back.get_rect(center=self.rect_back.center)
        )

        # --- TITLE ---
        title = self.title_font.render(
            "ONLINE", True, (41, 128, 185)
        )

        surface.blit(
            title,
            title.get_rect(center=(640, 56))
        )

        # --- CONNECT BUTTON ---
        connect_color = (
            (39, 174, 96)
            if self.rect_connect.collidepoint(mouse_pos)
            else (46, 204, 113)
        )

        pygame.draw.rect(
            surface,
            connect_color,
            self.rect_connect,
            border_radius=10
        )

        pygame.draw.rect(
            surface,
            (30, 132, 73),
            self.rect_connect,
            2,
            border_radius=10
        )

        txt_connect = self.label_font.render(
            "Connect", True, (255, 255, 255)
        )

        surface.blit(
            txt_connect,
            txt_connect.get_rect(center=self.rect_connect.center)
        )

        # --- OPPONENT ID LABEL ---
        lbl_id = self.label_font.render(
            "Opponent ID", True, (50, 50, 50)
        )

        surface.blit(
            lbl_id,
            (self.ip_rect.x, self.ip_rect.y - 35)
        )

        # --- INPUT BOX ---
        pygame.draw.rect(
            surface,
            (255, 255, 255),
            self.ip_rect,
            border_radius=6
        )

        border_color = (
            (41, 128, 185)
            if self.input_active
            else (180, 180, 180)
        )

        border_width = 3 if self.input_active else 2

        pygame.draw.rect(
            surface,
            border_color,
            self.ip_rect,
            border_width,
            border_radius=6
        )

        display_text = self.opponent_id

        if self.input_active:
            display_text += "|"

        txt_id = self.input_font.render(
            display_text,
            True,
            (30, 30, 30)
        )

        surface.blit(
            txt_id,
            (
                self.ip_rect.x + 12,
                self.ip_rect.centery - txt_id.get_height() // 2
            )
        )

        # --- STATUS MESSAGE ---
        if self.status_message:
            status = self.input_font.render(
                self.status_message,
                True,
                (50, 50, 50)
            )

            surface.blit(
                status,
                status.get_rect(center=(640, 420))
            )
