import pygame
import sys
import setting_screen, start_screen, play_screen

import os
# import pygame
from pygame._sdl2.video import Window

# Làm mịn hình ảnh và chữ khi thu nhỏ cửa sổ (bỏ dòng này nếu làm game Pixel Art)
os.environ["SDL_HINT_RENDER_SCALE_QUALITY"] = "1"

pygame.init()
screen = pygame.display.set_mode((601, 601), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("Phóng to và thu nhỏ đều giữ 16:9")

# Chặn không cho người dùng thu cửa sổ nhỏ hơn 640x360
window = Window.from_display_module()
window.minimum_size = (201, 201)


if __name__ == "__main__":
    # --- GIAI ĐOẠN 1: KHỞI TẠO & THIẾT LẬP ---
    # pygame.init()
    # screen = pygame.display.set_mode((Screen_Width, Screen_Height))
    # pygame.display.set_caption("Caro Game")
    clock = pygame.time.Clock()

    # --- GIAI ĐOẠN 2: KHỞI TẠO CÁC MÀN HÌNH ---
    next_state = "START"
    start_screen = start_screen.StartScreen()
    setting_screen = setting_screen.SettingsScreen()
    play_screen = play_screen.PlayScreen()

    # --- GIAI ĐOẠN 3: NẠP CÁC TÀI NGUYÊN BÊN NGOÀI ---
    # img = pygame.image.load("anh.png")
    # font = pygame.font.SysFont("Arial", 30)
    # sound = pygame.mixer.Sound("nhac.wav")

    # --- GIAI ĐOẠN 4: VÒNG LẶP CHÍNH (GAME LOOP) ---
    running = True
    while running:
        for event in pygame.event.get():
            # Bấm dấu x góc cửa sổ
            if event.type == pygame.QUIT:
                running = False

            if next_state == "START":
                next_state = start_screen.handle_event(event)
            elif next_state == "SETTING":
                res,config_data = setting_screen.handle_event(event)
                if res is not None:
                    next_state = res
                    if res == "GAME" and config_data is not None:
                        play_screen.apply_config(config_data)
            elif next_state == "QUIT":
                running = False
            elif next_state == "GAME":
                option = play_screen.handle_event(event)
                if option == "XO":
                    play_screen.player ^= 1
                elif option == "Space":
                    play_screen.player = 0
            
        if next_state == "START":
            start_screen.draw(screen)
        elif next_state == "SETTING":
            setting_screen.draw(screen)
        elif next_state == "GAME":
            Winner = play_screen.WhoIsWinner()
            if Winner != "ToBeContinue":
                play_screen.pausing = True
                play_screen.GameOver(screen, Winner)
            else:
                play_screen.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()