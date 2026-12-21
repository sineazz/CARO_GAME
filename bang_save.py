import pygame
import save_game
import audio

class BangSave:
    def __init__(self, screen_width=1280, screen_height=720):
        self.is_active = False
        
        # Font chữ
        self.font_title = pygame.font.SysFont("segoe ui,arial, tahoma", 32, bold=True)
        self.font_input = pygame.font.SysFont("segoe ui,arial, tahoma", 24)
        self.font_btn = pygame.font.SysFont("segoe ui,arial, tahoma", 22, bold=True)
        
        # Lớp phủ mờ toàn màn hình
        self.overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 150))  # Chỉnh lại 150 để làm tối nền rõ hơn
        
        # Tăng chiều cao khung bảng thông báo để chứa thêm ô nhập tên
        box_w, box_h = 480, 280
        self.box_rect = pygame.Rect((screen_width - box_w) // 2, (screen_height - box_h) // 2, box_w, box_h)
        
        # --- PHẦN Ô NHẬP TÊN FILE ---
        input_w, input_h = 360, 44
        self.input_rect = pygame.Rect((screen_width - input_w) // 2, self.box_rect.top + 105, input_w, input_h)
        self.file_name = "save_1"      # Tên mặc định
        self.input_active = True       # Mặc định cho phép gõ luôn khi mở bảng
        self.max_length = 20           # Giới hạn số ký tự tối đa
        
        btn_w, btn_h, gap = 120, 48, 20
        btn_y = self.box_rect.bottom - 75
        start_x = self.box_rect.left + 40

        self.save_btn = pygame.Rect(start_x, btn_y, btn_w, btn_h)
        self.dont_btn = pygame.Rect(start_x + btn_w + gap, btn_y, btn_w, btn_h)
        self.cancel_btn = pygame.Rect(start_x + (btn_w + gap) * 2, btn_y, btn_w, btn_h)

    def handle_event(self, event):
        if not self.is_active:
            return None
            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Kiểm tra click vào ô nhập text
            if self.input_rect.collidepoint(event.pos):
                self.input_active = True
            else:
                self.input_active = False

            # Kiểm tra click 3 nút Save / Don't / Cancel
            if self.save_btn.collidepoint(event.pos):
                audio.UI_game("click")
                pygame.time.delay(150)
                final_name = self.file_name.strip() or "save_1" # Tránh trường hợp để trống
                self.is_active = False
                return ("SAVE", final_name)
            elif self.dont_btn.collidepoint(event.pos):
                audio.UI_game("click")
                pygame.time.delay(150)
                self.is_active = False
                return ("DONT", None)
            elif self.cancel_btn.collidepoint(event.pos):
                audio.UI_game("click")
                self.is_active = False
                return ("CANCEL", None)

                
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                audio.UI_game("click")
                final_name = self.file_name.strip() or "save_1"
                return ("SAVE", final_name)
            elif event.key == pygame.K_ESCAPE:
                audio.UI_game("click")
                self.is_active = False
                return ("CANCEL", None)
                
            # Xử lý gõ phím khi đang chọn ô nhập tên
            elif self.input_active:
                if event.key == pygame.K_BACKSPACE:
                    self.file_name = self.file_name[:-1]
                else:
                    # Lọc các ký tự hợp lệ cho tên file (chữ, số, gạch dưới, gạch ngang)
                    if len(self.file_name) < self.max_length and (event.unicode.isalnum() or event.unicode in "_- "):
                        self.file_name += event.unicode
                        
        return None

    def draw(self, screen):
        if not self.is_active:
            return
            
        # 1. Vẽ nền mờ
        screen.blit(self.overlay, (0, 0))
        
        # 2. Vẽ khung bảng và viền
        pygame.draw.rect(screen, (245, 245, 245), self.box_rect, border_radius=12)
        pygame.draw.rect(screen, (50, 50, 50), self.box_rect, width=3, border_radius=12)
        
        # 3. Vẽ tiêu đề
        title_surf = self.font_title.render("Save game?", True, (30, 30, 30))
        title_rect = title_surf.get_rect(center=(self.box_rect.centerx, self.box_rect.top + 50))
        screen.blit(title_surf, title_rect)
        
        # 4. Vẽ ô nhập tên file
        border_color = (30, 130, 230) if self.input_active else (160, 160, 160)
        pygame.draw.rect(screen, (255, 255, 255), self.input_rect, border_radius=6)
        pygame.draw.rect(screen, border_color, self.input_rect, width=2, border_radius=6)
        
        # Hiển thị chữ hoặc placeholder mờ nếu ô trống
        if self.file_name:
            text_surf = self.font_input.render(self.file_name, True, (20, 20, 20))
        else:
            text_surf = self.font_input.render("Nhập tên file...", True, (160, 160, 160))
            
        text_rect = text_surf.get_rect(midleft=(self.input_rect.left + 12, self.input_rect.centery))
        screen.blit(text_surf, text_rect)

        # Vẽ con trỏ nhấp nháy `|` khi đang nhập
        if self.input_active and (pygame.time.get_ticks() // 500) % 2 == 0:
            cursor_x = text_rect.right + 2 if self.file_name else self.input_rect.left + 12
            pygame.draw.line(
                screen, (20, 20, 20),
                (cursor_x, self.input_rect.top + 10),
                (cursor_x, self.input_rect.bottom - 10),
                2
            )
        
        # 5. Vẽ 3 nút "Save", "Don't", "Cancel"
        mouse_pos = pygame.mouse.get_pos()
        buttons = [
            (self.save_btn, "Save", (46, 204, 113), (39, 174, 96)),      # Xanh lá
            (self.dont_btn, "Don't", (220, 60, 60), (190, 40, 40)),       # Đỏ
            (self.cancel_btn, "Cancel", (130, 130, 130), (100, 100, 100)) # Xám
        ]

        for rect, label, hover_color, normal_color in buttons:
            color = hover_color if rect.collidepoint(mouse_pos) else normal_color
            pygame.draw.rect(screen, color, rect, border_radius=8)
            txt = self.font_btn.render(label, True, (255, 255, 255))
            screen.blit(txt, txt.get_rect(center=rect.center))


        # # 5. Vẽ nút "Yes" và "No"
        # mouse_pos = pygame.mouse.get_pos()
        
        # yes_color = (220, 60, 60) if self.yes_btn.collidepoint(mouse_pos) else (190, 40, 40)
        # pygame.draw.rect(screen, yes_color, self.yes_btn, border_radius=8)
        # yes_text = self.font_btn.render("Yes", True, (255, 255, 255))
        # screen.blit(yes_text, yes_text.get_rect(center=self.yes_btn.center))
        
        # no_color = (120, 120, 120) if self.no_btn.collidepoint(mouse_pos) else (90, 90, 90)
        # pygame.draw.rect(screen, no_color, self.no_btn, border_radius=8)
        # no_text = self.font_btn.render("No", True, (255, 255, 255))
        # screen.blit(no_text, no_text.get_rect(center=self.no_btn.center))