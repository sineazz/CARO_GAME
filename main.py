import pygame
import sys
import setting_screen,UI.start_screen
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((600, 600))
    pygame.display.set_caption("Caro Game")
    clock = pygame.time.Clock()
    next_state = "START"
    start_screen = UI.start_screen.StartScreen()
    setting_screen = setting_screen.SettingsScreen()
    running = True
    
    config_data = {}
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if next_state == "START":
                next_state = start_screen.handle_event(event)
            elif next_state == "SETTING":
                res,config_data = setting_screen.handle_event(event)
                if (res != None):
                    next_state = res
            elif next_state == "QUIT":
                print("--> Click QUIT: Thoát game")
                running = False
            
        if next_state == "START":
            start_screen.draw(screen)
        elif next_state == "SETTING":
            setting_screen.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()