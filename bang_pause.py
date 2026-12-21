import pygame
import sys
import audio
from setting_screen import Slider
class BangPause:
    def __init__(self, width = 1280, height = 720):
        self.is_active = False
        fonts = ["segoe ui", "arial", "tahoma"]
        self.font_title = pygame.font.SysFont(fonts, 28, bold=True)
        self.font_btn = pygame.font.SysFont(fonts, 21, bold=True)

        # Nền tối mờ dịu
        self.overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 150))

        # kích thước cửa sổ hộp thoại
        box_w, box_h = 340, 470
        self.box_rect = pygame.Rect((width - box_w) // 2, (height - box_h) // 2, box_w, box_h)

        # kích thước nút bấm
        btn_w, btn_h, gap_btn = 220, 54, 16
        btn_x = self.box_rect.left + (box_w - btn_w) // 2
        first_y = self.box_rect.top + 96

        self.resume_btn = pygame.Rect(btn_x, first_y, btn_w, btn_h)
        self.restart_btn = pygame.Rect(btn_x, first_y + (btn_h + gap_btn), btn_w, btn_h)
        self.exit_btn = pygame.Rect(btn_x, first_y + 2 * (btn_h + gap_btn), btn_w, btn_h)

        # Thanh trượt âm lượng (chừa ~50px bên phải cho chữ "100%")
        slider_y = first_y + 3 * (btn_h + gap_btn) + 18
        self.volume_slider = Slider(btn_x, slider_y, btn_w - 50, 10, initial_val=audio.volume)

        # Nút bật/tắt nhạc nền
        self.music_btn = pygame.Rect(btn_x, slider_y + 32, btn_w, 44)

    def handle_event(self,event):
        if not self.is_active:
            return None
        self.volume_slider.handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.music_btn.collidepoint(event.pos):
                audio.UI_game("click")
                if hasattr(audio, "toggle_music"):
                    audio.toggle_music()
                return None
            if self.resume_btn.collidepoint(event.pos):
                audio.UI_game("click")
                return "RESUME"
            elif self.restart_btn.collidepoint(event.pos):
                audio.UI_game("click")
                return "RESTART"
            elif self.exit_btn.collidepoint(event.pos):
                audio.UI_game("click")
                return "EXIT"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.is_active = False
            audio.UI_game("click")
            return "RESUME"
        return None

    
    def draw(self, screen):
        if not self.is_active:
            return

        # Phủ nền tối mờ
        screen.blit(self.overlay, (0, 0))

        # Đổ bóng, tô màu và vẽ khung hộp thoại
        pygame.draw.rect(screen, (90, 82, 78), self.box_rect.move(0, 5), border_radius=18)
        pygame.draw.rect(screen, (250, 247, 242), self.box_rect, border_radius=18)
        pygame.draw.rect(screen, (214, 206, 196), self.box_rect, width=2, border_radius=18)

        # Vẽ nút pause 
        title_surf = self.font_title.render("PAUSED", True, (62, 56, 52))
        screen.blit(title_surf, title_surf.get_rect(center=(self.box_rect.centerx, self.box_rect.top + 42)))
        # Vẽ đường phân cách
        pygame.draw.line(screen, (224, 217, 208),(self.box_rect.left + 40, self.box_rect.top + 72),(self.box_rect.right - 40, self.box_rect.top + 72),2)

        # Vẽ 3 nút chức năng:
        mouse_pos = pygame.mouse.get_pos()

        # Resume button
        res_bg = (230, 126, 34) if self.resume_btn.collidepoint(mouse_pos) else (243, 156, 18)
        pygame.draw.rect(screen, res_bg, self.resume_btn, border_radius=10)
        res_txt = self.font_btn.render("Resume", True, (255, 255, 255))
        screen.blit(res_txt, res_txt.get_rect(center=self.resume_btn.center))

        # Restart button
        rst_bg = (38, 166, 91) if self.restart_btn.collidepoint(mouse_pos) else (46, 204, 113)
        pygame.draw.rect(screen, rst_bg, self.restart_btn, border_radius=10)
        rst_txt = self.font_btn.render("Restart", True, (255, 255, 255))
        screen.blit(rst_txt, rst_txt.get_rect(center=self.restart_btn.center))

        # Exit button 
        exit_bg = (204, 43, 25) if self.exit_btn.collidepoint(mouse_pos) else (231, 76, 60)
        pygame.draw.rect(screen, exit_bg, self.exit_btn, border_radius=10)
        exit_txt = self.font_btn.render("Exit", True, (255,255,255))
        screen.blit(exit_txt, exit_txt.get_rect(center=self.exit_btn.center))

        if not self.volume_slider.is_dragging:
            self.volume_slider.set_value(audio.volume)
        self.volume_slider.draw(screen)

        # Nút Nhạc nền
        music_on = getattr(audio, "music_enabled", True)
        music_bg_color = (41, 128, 185) if music_on else (149, 165, 166)
        pygame.draw.rect(screen, music_bg_color, self.music_btn, border_radius=10)
        music_label = "Nhạc nền: BẬT" if music_on else "Nhạc nền: TẮT"
        music_txt = self.font_btn.render(music_label, True, (255, 255, 255))
        screen.blit(music_txt, music_txt.get_rect(center=self.music_btn.center))

if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Caro Game")
    clock = pygame.time.Clock()

    Pause = BangPause()
    Pause.is_active = True
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            action = Pause.handle_event(event)
            if action is not None:
                print("--> Chọn:", action)

        screen.fill((255, 194, 203))
        Pause.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()
    sys.exit()