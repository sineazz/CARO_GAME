import pygame
import sys
import audio
import setting_screen,start_screen,play_screen, bang_thoat, bang_save, gamehistory_screen, load_game, save_game, bang_pause, online , play_screen_multiplayer
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1280, 720), pygame.SCALED | pygame.RESIZABLE)
    pygame.display.set_caption("Caro Game")
    clock = pygame.time.Clock()
    audio.music_bg()

    # Trạng thái ban đầu và khởi tạo các màn hình
    next_state = "START"
    start_screen = start_screen.StartScreen()
    online_screen = online.OnlineScreen()
    setting_screen = setting_screen.SettingsScreen()
    play_screen = play_screen.PlayScreen()
    play_screen_multiplayer = play_screen_multiplayer.PlayScreenMultiplayer()
    gamehistory_screen = gamehistory_screen.GameHistory()
    popup_thoat = bang_thoat.BangThoat(1280, 720)
    save_box = bang_save.BangSave(1280 , 720)
    Pause = bang_pause.BangPause()
    running = True

    # Kiem tra bat hop thoai save khi an thoat ra man hinh chinh hay thoat game
    click_out = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if play_screen.active:
                    save_box.is_active = True
                    click_out = True
                else:
                    popup_thoat.is_active = True
    
            # Cua so save game
            if save_box.is_active:
                res = save_box.handle_event(event)
                if res is not None:
                    action, file_name = res
                    if action == "SAVE":
                        saver = save_game.SaveGame(file_name , play_screen)
                        saver.SaveCurrentGame()
                        
                    if action == "SAVE" or action == "DONT":
                        if click_out:
                            running = False
                        else:
                            next_state = "START"
                            click_out = True
                    elif action == "CANCEL":
                        # khong phai la thoat ra thi mo lai bang pause
                        if not click_out:
                            Pause.is_active = True
                            click_out = True
                continue
            
            # Cua so thoat
            if popup_thoat.is_active:
                ket_qua = popup_thoat.handle_event(event)
                if ket_qua == "YES":
                    running = False  
                continue

            # Bang pause
            if Pause.is_active:
                sk = Pause.handle_event(event)
                if sk == "RESUME":
                    Pause.is_active = False
                elif sk == "RESTART":
                    Pause.is_active = False
                    play_screen.reset()
                elif sk == "EXIT":
                    Pause.is_active = False
                    click_out = False
                    save_box.is_active = True
                continue


            if next_state == "START":
                gamehistory_screen.reload();
                next_state = start_screen.handle_event(event)
            elif next_state == "ONLINE":
                res = online_screen.handle_event(event)
                if res is not None:
                    next_state = res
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
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    Pause.is_active = True
                    continue
                option = play_screen.handle_event(event)
                if option == "XO":
                    if play_screen.ai_enabled == False:
                        play_screen.player ^= 1
                        play_screen.rounds += 1
                elif option == "Space":
                    play_screen.player = 0
                    play_screen.rounds = 1
                elif option == "BACK":
                    play_screen.Back()
                elif option == "Quit":
                    popup_thoat.is_active = True
                elif option == "PAUSE":
                    Pause.is_active = True
                        
                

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
            play_screen.draw(screen)
        elif next_state == "ONLINE":
            online_screen.draw(screen)
        elif next_state == "OGAME":
            play_screen_multiplayer.draw(screen);

        popup_thoat.draw(screen)
        save_box.draw(screen)
        Pause.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()
