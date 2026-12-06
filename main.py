import pygame
import sys
import setting_screen,start_screen,play_screen
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((601, 601))
    pygame.display.set_caption("Caro Game")
    clock = pygame.time.Clock()

    # --- GIAI ĐOẠN 2: KHỞI TẠO CÁC MÀN HÌNH ---
    next_state = "START"
    start_screen = start_screen.StartScreen()
    setting_screen = setting_screen.SettingsScreen()
    play_screen = play_screen.PlayScreen()

    popup_thoat = bang_thoat.BangThoat(1280, 720)

    # --- GIAI ĐOẠN 3: NẠP CÁC TÀI NGUYÊN BÊN NGOÀI ---
    # img = pygame.image.load("anh.png")
    # font = pygame.font.SysFont("Arial", 30)
    # sound = pygame.mixer.Sound("nhac.wav")

    # --- GIAI ĐOẠN 4: VÒNG LẶP CHÍNH (GAME LOOP) ---
    running = True
    while running:
        for event in pygame.event.get():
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

                popup_thoat.is_active = True
                next_state = "START"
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
        popup_thoat.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()