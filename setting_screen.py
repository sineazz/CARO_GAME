import pygame
import sys
import audio

# =======================================================
# 1. COMPONENT: CHỌN CHẾ ĐỘ CHƠI (OPTION SELECTOR)
# =======================================================
class OptionSelector:
    def __init__(self, options, x, y, btn_width=130, btn_height=42, gap=15):
        self.options = options
        self.selected_index = 0
        self.font = pygame.font.SysFont(["segoe ui", "arial", "tahoma"], 19, bold=True)
        self.rects = []
        for i in range(len(options)):
            btn_x = x + i * (btn_width + gap)
            self.rects.append(pygame.Rect(btn_x, y, btn_width, btn_height))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.rects):
                if rect.collidepoint(event.pos) and self.selected_index != i:
                    self.selected_index = i
                    audio.UI_game("click")
                    return True  # Báo hiệu có thay đổi chế độ
        return False

    def draw(self, screen):
        for i, rect in enumerate(self.rects):
            bg_color = (41, 128, 185) if i == self.selected_index else (210, 215, 220)
            text_color = (255, 255, 255) if i == self.selected_index else (60, 60, 60)
            border_color = (31, 97, 141) if i == self.selected_index else (160, 160, 160)

            pygame.draw.rect(screen, bg_color, rect, border_radius=8)
            pygame.draw.rect(screen, border_color, rect, 2, border_radius=8)

            text_surf = self.font.render(self.options[i], True, text_color)
            screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def get_value(self):
        return self.options[self.selected_index]


# =======================================================
# 2. COMPONENT: Ô NHẬP TÊN NGƯỜI CHƠI (NHAPTEN)
# =======================================================
class Nhapten:
    def __init__(self, x, y, box_width=275, box_height=42, gap=58):
        self.x = x
        self.y = y
        self.box_width = box_width
        self.box_height = box_height
        self.gap = gap

        fonts = ["segoe ui", "arial", "tahoma"]
        self.font_sub = pygame.font.SysFont(fonts, 14, bold=True)
        self.font_text = pygame.font.SysFont(fonts, 19)

        self.names = ["Player 1", "Player 2"]
        self.max_length = 18
        self.active_index = 0
        self.num_boxes = 1

        self.rects = [
            pygame.Rect(x, y, box_width, box_height),
            pygame.Rect(x, y + gap, box_width, box_height),
        ]

    def set_mode(self, mode):
        """Cập nhật số lượng ô nhập tên theo chế độ chơi"""
        if mode == "1 Player":
            self.num_boxes = 1
            if self.active_index == 1:
                self.active_index = 0
        else:
            self.num_boxes = 2
            self.active_index = 1

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.active_index = -1
            for i in range(self.num_boxes):
                if self.rects[i].collidepoint(event.pos):
                    self.active_index = i

        if event.type == pygame.KEYDOWN and self.active_index != -1:
            idx = self.active_index
            if event.key == pygame.K_BACKSPACE:
                self.names[idx] = self.names[idx][:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_TAB):
                if self.num_boxes == 2:
                    self.active_index = (idx + 1) % 2
            else:
                if len(self.names[idx]) < self.max_length and event.unicode.isprintable():
                    self.names[idx] += event.unicode

    def draw(self, screen):
        sub_labels = ["Player 1 (X)", "Player 2 (O)"]

        for i in range(self.num_boxes):
            rect = self.rects[i]

            # Nhãn nhỏ gợi ý ngay sát mép trên ô nhập
            sub_surf = self.font_sub.render(sub_labels[i], True, (110, 110, 110))
            screen.blit(sub_surf, (rect.x + 2, rect.y - 18))

            if i == self.active_index:
                border_color = (41, 128, 185)
                bg_color = (255, 255, 255)
                border_thickness = 3
            else:
                border_color = (180, 180, 180)
                bg_color = (255, 255, 255)
                border_thickness = 2

            pygame.draw.rect(screen, bg_color, rect, border_radius=6)
            pygame.draw.rect(screen, border_color, rect, border_thickness, border_radius=6)

            display_text = self.names[i] + ("|" if i == self.active_index else "")
            text_surf = self.font_text.render(display_text, True, (30, 30, 30))
            text_y = rect.y + (rect.height - text_surf.get_height()) // 2
            screen.blit(text_surf, (rect.x + 12, text_y))

    def get_names(self):
        if self.num_boxes == 1:
            return [self.names[0], "AI"]
        return [self.names[0], self.names[1]]


# =======================================================
# 3. COMPONENT: THANH TRƯỢT ÂM LƯỢNG (SLIDER)
# =======================================================
class Slider:
    def __init__(self, x, y, width, height, initial_val=0.5):
        self.rect = pygame.Rect(x, y, width, height)
        self.value = initial_val
        self.is_dragging = False

        self.handle_radius = height // 2 + 6
        self.handle_x = x + int(self.value * width)
        self.handle_y = y + height // 2

        fonts = ["segoe ui", "arial", "tahoma"]
        self.font = pygame.font.SysFont(fonts, 18, bold=True)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            handle_rect = pygame.Rect(
                self.handle_x - self.handle_radius,
                self.handle_y - self.handle_radius,
                self.handle_radius * 2,
                self.handle_radius * 2
            )
            if handle_rect.collidepoint(event.pos) or self.rect.collidepoint(event.pos):
                self.is_dragging = True
                self._update_val(event.pos[0])
                self.update_audio(event.pos[0])

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_dragging = False

        elif event.type == pygame.MOUSEMOTION and self.is_dragging:
            self._update_val(event.pos[0])
            self.update_audio(event.pos[0])

    def _update_val(self, mouse_x):
        self.handle_x = max(self.rect.left, min(mouse_x, self.rect.right))
        self.value = (self.handle_x - self.rect.left) / self.rect.width

    def update_audio(self, mouse_x):
        self._update_val(mouse_x)
        audio.set_volume(self.value)

    def draw(self, surface):
        pygame.draw.rect(surface, (200, 200, 200), self.rect, border_radius=6)

        filled_w = self.handle_x - self.rect.left
        if filled_w > 0:
            filled_rect = pygame.Rect(self.rect.left, self.rect.top, filled_w, self.rect.height)
            pygame.draw.rect(surface, (46, 204, 113), filled_rect, border_radius=6)

        knob_color = (39, 174, 96) if self.is_dragging else (255, 255, 255)
        pygame.draw.circle(surface, knob_color, (self.handle_x, self.handle_y), self.handle_radius)
        pygame.draw.circle(surface, (100, 100, 100), (self.handle_x, self.handle_y), self.handle_radius, width=2)

        text_surf = self.font.render(f"{int(self.value * 100)}%", True, (50, 50, 50))
        surface.blit(text_surf, (self.rect.right + 14, self.rect.centery - text_surf.get_height() // 2))
    def set_value(self, value):
        self.value = max(0.0, min(1.0, value))
        self.handle_x = self.rect.left + int(self.value * self.rect.width)

# =======================================================
# 4. CLASS MÀN HÌNH SETTINGS (CĂN CHỈNH THEO BẢN VẼ)
# =======================================================
class SettingsScreen:
    def __init__(self):
        fonts = ["segoe ui", "arial", "tahoma"]
        self.title_font = pygame.font.SysFont(fonts, 32, bold=True)
        self.label_font = pygame.font.SysFont(fonts, 21, bold=True)

        # Tọa độ căn chỉnh cân đối trên khung 601x601
        label_x = 340     # Cột nhãn bên trái
        control_x = 540  # Cột điều khiển bên phải
        control_w = 400  # Độ rộng chuẩn của khối bên phải

        self.label_x = label_x

        # 1. Nút Back (Góc trên bên trái) & Nút Start (Góc trên bên phải)
        self.rect_back = pygame.Rect(40, 30, 200, 60)
        self.rect_play = pygame.Rect(1280 - 40 - 200, 30, 200, 60)  # x = 1090

        # 2. Nhapten (Nickname - 2 ô xếp dọc)
        self.name_input = Nhapten(x=control_x, y=200, box_width=control_w, box_height=42, gap=62)

        # 3. OptionSelector (Game mode - 2 nút ngang hàng, tổng rộng = 130 + 15 + 130 = 275)
        self.mode_selector = OptionSelector(
            options=["1 Player", "2 Player"],
            x=control_x,
            y=375,
            btn_width=190,
            btn_height=48,
            gap=20
        )

        # OptionSelector (Luật chơi)
        self.rule_selector = OptionSelector(
            options=["Tự do", "Chặn 2 đầu"],
            x=control_x,
            y=455,
            btn_width=190,
            btn_height=48,
            gap=20
        )

        # Đồng bộ trạng thái ban đầu
        self.name_input.set_mode(self.mode_selector.get_value())

        # 4. Slider (Âm lượng - chừa 50px bên phải cho chữ "100%")
        self.volume_slider = Slider(
            x=control_x,
            y=555,
            width=control_w - 60,
            height=12,
            initial_val=0.5
        )

        # Lưu cấu hình cuối cùng khi bấm Start
        self.last_config = None

    def handle_event(self, event):
        # Liên kết OptionSelector -> Nhapten
        if self.mode_selector.handle_event(event):
            self.name_input.set_mode(self.mode_selector.get_value())
        self.rule_selector.handle_event(event)
        self.name_input.handle_event(event)
        self.volume_slider.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect_play.collidepoint(event.pos):
                self.last_config = self.get_config()
                audio.UI_game("click")
                return "GAME", self.last_config
            elif self.rect_back.collidepoint(event.pos):
                audio.UI_game("click")
                return "START",None
        return None, None


    # Cấu hình của ván chơi
    def get_config(self):
        return {
            "players": self.name_input.get_names(),
            "mode": self.mode_selector.get_value(),
            "rule": 1 if self.rule_selector.get_value() == "Chặn 2 đầu" else 0,
            "volume": self.volume_slider.value
        }

    def update(self):
        pass

    def draw(self, surface):
        surface.fill((255, 194, 203))

        # --- HÀNG TRÊN CÙNG: BACK & START ---
        mouse_pos = pygame.mouse.get_pos()

        # Nút Back (trái)
        back_color = (230, 126, 34) if self.rect_back.collidepoint(mouse_pos) else (243, 156, 18)
        pygame.draw.rect(surface, back_color, self.rect_back, border_radius=10)
        pygame.draw.rect(surface, (180, 110, 10), self.rect_back, 2, border_radius=10)
        txt_back = self.label_font.render("Back", True, (255, 255, 255))
        surface.blit(txt_back, txt_back.get_rect(center=self.rect_back.center))

        # Tiêu đề ở giữa 2 nút trên cùng
        title = self.title_font.render("SETTINGS", True, (41, 128, 185))
        surface.blit(title, title.get_rect(center=(640, 56)))

        # Nút Start (phải)
        play_color = (39, 174, 96) if self.rect_play.collidepoint(mouse_pos) else (46, 204, 113)
        pygame.draw.rect(surface, play_color, self.rect_play, border_radius=10)
        pygame.draw.rect(surface, (30, 132, 73), self.rect_play, 2, border_radius=10)
        txt_play = self.label_font.render("Start", True, (255, 255, 255))
        surface.blit(txt_play, txt_play.get_rect(center=self.rect_play.center))

        # --- KHU VỰC GIỮA MÀN HÌNH ---
        # 1. Nickname
        lbl_nick = self.label_font.render("Nickname", True, (50, 50, 50))
        surface.blit(lbl_nick, (self.label_x, self.name_input.rects[0].centery - lbl_nick.get_height() // 2))
        self.name_input.draw(surface)

        # 2. Game mode
        lbl_mode = self.label_font.render("Game mode", True, (50, 50, 50))
        surface.blit(lbl_mode, (self.label_x, self.mode_selector.rects[0].centery - lbl_mode.get_height() // 2))
        self.mode_selector.draw(surface)

        # 3. Luật chơi
        lbl_rule = self.label_font.render("Luật chơi",True,(50,50,50))
        surface.blit(lbl_rule,(self.label_x,self.rule_selector.rects[0].centery-lbl_rule.get_height()//2))
        self.rule_selector.draw(surface)

        # 4. Âm lượng
        lbl_vol = self.label_font.render("Âm lượng", True, (50, 50, 50))
        surface.blit(lbl_vol, (self.label_x, self.volume_slider.rect.centery - lbl_vol.get_height() // 2))
        self.volume_slider.draw(surface)


# =======================================================
# KHỐI TEST CHẠY THỬ ĐỘC LẬP
# =======================================================
if __name__ == "__main__":
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Settings Screen")
    clock = pygame.time.Clock()

    setting_page = SettingsScreen()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            action = setting_page.handle_event(event)
            if action == "GAME":
                #vì ở handle_event của settingscreen đã return nên bấm start sẽ ko in ra dòng dưới
                #nếu kiểm tra thì xóa phần trong {} 

                #chưa có pygame.mixer nên ko chỉnh âm thanh được
                print("--> Bấm Start! Cấu hình:", setting_page.last_config)
            elif action == "START":
                print("--> Bấm Back!")

        setting_page.update()
        setting_page.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()