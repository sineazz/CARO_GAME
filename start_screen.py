import pygame
import sys
import audio
class StartScreen:
    def __init__(self):
        # Khởi tạo phông chữ và tài nguyên giao diện màn hình Start
        VIETNAMESE_FONTS = ["segoe ui", "arial", "tahoma"]
        self.font = pygame.font.SysFont(VIETNAMESE_FONTS, 28, bold=True)

        # Tạo 2 hình chữ nhật của 2 nút play và quit
        self.continue_rect = pygame.Rect(540, 240, 200, 60)
        self.play_rect = pygame.Rect(540, 320, 200, 60)
        self.online_rect = pygame.Rect(540, 400, 200, 60)
        self.quit_rect = pygame.Rect(540, 480, 200, 60)

    # Kiểm tra xem con trỏ chuột click vào ô continue hay play hay quit
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if (self.play_rect.collidepoint(event.pos)): 
                audio.UI_game("click")
                return "SETTING"
            if (self.quit_rect.collidepoint(event.pos)): 
                audio.UI_game("click")
                return "QUIT"
            if (self.continue_rect.collidepoint(event.pos)): 
                audio.UI_game("click")
                return "HISTORY"
            if (self.online_rect.collidepoint(event.pos)):
                audio.UI_game("click")
                return "ONLINE"
        return "START"
    

    # Vẽ ra màn hình 2 nút bấm
    def draw(self, surface):
        surface.fill((255, 194, 203))
        continue_color = (230, 126, 34) if self.continue_rect.collidepoint(pygame.mouse.get_pos()) else (243, 156, 18) # Màu cam
        pygame.draw.rect(surface,continue_color,self.continue_rect,border_radius=8)
        continue_text = self.font.render("CONTINUE",True, (255,255,255))
        continue_text_rect = continue_text.get_rect(center=self.continue_rect.center)
        surface.blit(continue_text,continue_text_rect)

        play_color =  (38, 166, 91) if self.play_rect.collidepoint(pygame.mouse.get_pos()) else (46, 204, 113) # Màu xanh lá
        pygame.draw.rect(surface, play_color, self.play_rect,border_radius=8)

        play_text = self.font.render("NEW GAME", True, (255, 255, 255))
        play_text_rect = play_text.get_rect(center=self.play_rect.center)
        surface.blit(play_text,play_text_rect)


        online_color = (52, 152, 219) if self.online_rect.collidepoint(pygame.mouse.get_pos()) else (41, 128, 185)
        pygame.draw.rect(surface, online_color, self.online_rect, border_radius=8)

        online_text = self.font.render("ONLINE", True, (255, 255, 255))
        online_text_rect = online_text.get_rect(center=self.online_rect.center)
        surface.blit(online_text, online_text_rect)

        quit_color =  (204, 43, 25) if self.quit_rect.collidepoint(pygame.mouse.get_pos()) else (231, 76, 60) # Màu đỏ
        pygame.draw.rect(surface,quit_color,self.quit_rect,border_radius=8)

        quit_text = self.font.render("QUIT", True, (255, 255, 255))
        quit_text_rect = quit_text.get_rect(center=self.quit_rect.center)
        surface.blit(quit_text,quit_text_rect)


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Caro Game")
    clock = pygame.time.Clock()

    start_page = StartScreen()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            next_state = start_page.handle_event(event)
            if next_state == "SETTING":
                print("--> Click PLAY: Chuyển sang màn hình GAME")
            elif next_state == "QUIT":
                print("--> Click QUIT: Thoát game")
                running = False

        start_page.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()