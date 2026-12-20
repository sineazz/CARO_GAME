import pygame
import save_game
import audio

class BangThoat:
    def __init__(self, screen_width=1280, screen_height=720):
        self.is_active = False
        
        # Khởi tạo font chữ (dùng SysFont hỗ trợ tiếng Việt cơ bản hoặc thay bằng file .ttf của bạn)
        self.font_title = pygame.font.SysFont("arial", 32, bold=True)
        self.font_btn = pygame.font.SysFont("arial", 26, bold=True)
        
        # Lớp phủ mờ toàn màn hình
        self.overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 32))  # Màu đen, độ trong suốt 150/255
        
        # Khung bảng thông báo ở chính giữa
        box_w, box_h = 460, 220
        self.box_rect = pygame.Rect((screen_width - box_w) // 2, (screen_height - box_h) // 2, box_w, box_h)
        
        # Tọa độ 2 nút Có / Không
        btn_w, btn_h = 130, 50
        self.yes_btn = pygame.Rect(self.box_rect.left + 60, self.box_rect.bottom - 75, btn_w, btn_h)
        self.no_btn = pygame.Rect(self.box_rect.right - 60 - btn_w, self.box_rect.bottom - 75, btn_w, btn_h)

    def handle_event(self, event):
        if not self.is_active:
            return None
            
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.yes_btn.collidepoint(event.pos):
                audio.UI_game("click")
                pygame.time.delay(150)
                return "YES"
            elif self.no_btn.collidepoint(event.pos):
                audio.UI_game("click")
                pygame.time.delay(150)
                self.is_active = False
                return "NO"
                
        # Hỗ trợ bấm phím tắt Enter (Có) hoặc ESC (Không)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                audio.UI_game("click")
                pygame.time.delay(150)
                return "YES"
            elif event.key == pygame.K_ESCAPE:
                audio.UI_game("click")
                pygame.time.delay(150)
                self.is_active = False
                return "NO"
                
        return None

    def draw(self, screen):
        if not self.is_active:
            return
            
        # 1. Vẽ nền mờ đè lên màn hình hiện tại
        screen.blit(self.overlay, (0, 0))
        
        # 2. Vẽ khung bảng và viền
        pygame.draw.rect(screen, (245, 245, 245), self.box_rect, border_radius=12)
        pygame.draw.rect(screen, (50, 50, 50), self.box_rect, width=3, border_radius=12)
        
        # 3. Vẽ câu hỏi xác nhận
        title_surf = self.font_title.render("Quit game?", True, (30, 30, 30))
        title_rect = title_surf.get_rect(center=(self.box_rect.centerx, self.box_rect.top + 65))
        screen.blit(title_surf, title_rect)
        
        # Lấy vị trí chuột để làm hiệu ứng đổi màu khi di chuột (hover)
        mouse_pos = pygame.mouse.get_pos()
        
        # 4. Vẽ nút "Có" (Màu đỏ)
        yes_color = (220, 60, 60) if self.yes_btn.collidepoint(mouse_pos) else (190, 40, 40)
        pygame.draw.rect(screen, yes_color, self.yes_btn, border_radius=8)
        yes_text = self.font_btn.render("Yes", True, (255, 255, 255))
        screen.blit(yes_text, yes_text.get_rect(center=self.yes_btn.center))
        
        # 5. Vẽ nút "Không" (Màu xám/xanh)
        no_color = (120, 120, 120) if self.no_btn.collidepoint(mouse_pos) else (90, 90, 90)
        pygame.draw.rect(screen, no_color, self.no_btn, border_radius=8)
        no_text = self.font_btn.render("No", True, (255, 255, 255))
        screen.blit(no_text, no_text.get_rect(center=self.no_btn.center))