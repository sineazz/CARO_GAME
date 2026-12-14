import pygame
import sys
import setting_screen,start_screen,play_screen, bang_thoat, bang_save, gamehistory_screen, load_game, save_game
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1280, 720), pygame.SCALED | pygame.RESIZABLE)
    pygame.display.set_caption("Caro Game")
    clock = pygame.time.Clock()

    # Trạng thái ban đầu và khởi tạo các màn hình
    next_state = "START"
    start_screen = start_screen.StartScreen()
    setting_screen = setting_screen.SettingsScreen()
    play_screen = play_screen.PlayScreen()
    gamehistory_screen = gamehistory_screen.GameHistory()
    popup_thoat = bang_thoat.BangThoat(1280, 720)
    save_box = bang_save.BangSave(1280 , 720)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if play_screen.active:
                    save_box.is_active = True
                else:
                    popup_thoat.is_active = True
    
            if save_box.is_active:
                res = save_box.handle_event(event)
                if res is not None:
                    action, file_name = res
                    if action == "SAVE":
                        saver = save_game.SaveGame(file_name , play_screen)
                        saver.SaveCurrentGame()
                        
                    if action == "SAVE" or action == "DONT":
                        running = False
                continue
            
            if popup_thoat.is_active:
                ket_qua = popup_thoat.handle_event(event)
                if ket_qua == "YES":
                    running = False  
                continue

            if next_state == "START":
                next_state = start_screen.handle_event(event)
            elif next_state == "HISTORY":
                nxt, file_chosen = gamehistory_screen.handle_event(event)
                next_state = nxt
                if next_state == "GAME":
                    # PHAT save du lieu tro choi vao folder savegame nha
                    # play_screen.load_game_data(file_chosen) PHAT lay duong dan DAY DU tu bien: file_chosen
                    loader = load_game.LoadGame(file_chosen, play_screen)
                    loader.LoadSaveGame()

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
                    play_screen.rounds += 1
                elif option == "Space":
                    play_screen.player = 0
                    play_screen.rounds = 1
                elif option == "BACK":
                    if play_screen.ai_enabled == False and play_screen.history[play_screen.player ^ 1]:
                        [x , y] = play_screen.history[play_screen.player ^ 1].pop()
                        play_screen.mark[play_screen.player ^ 1][x][y] = 0
                        play_screen.player ^= 1
                        play_screen.rounds -= 1
                    elif play_screen.ai_enabled == True and play_screen.player == 0:
                        if play_screen.history[play_screen.player ^ 1]:
                            [x , y] = play_screen.history[play_screen.player ^ 1].pop()
                            play_screen.mark[play_screen.player ^ 1][x][y] = 0
                            play_screen.player ^= 1
                            play_screen.rounds -= 1
                            [x , y] = play_screen.history[play_screen.player ^ 1].pop()
                            play_screen.mark[play_screen.player ^ 1][x][y] = 0
                            play_screen.player ^= 1
                            play_screen.rounds -= 1
                        
                

        if next_state == "GAME":
            play_screen.active = True
        else:
            play_screen.active = False
        if next_state == "START":
            start_screen.draw(screen)
        elif next_state == "HISTORY":
            gamehistory_screen.draw(screen)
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
        save_box.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()
