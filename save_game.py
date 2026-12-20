# Format Input
# Mode (0/1 - 0: 2 players. 1: 1 player)
# Name Player 1
# Name Player 2 (Nếu mode == 0)
# n (Tổng số bước đi)
# [x, y] (n dòng, X đi trước 0 đi sau)
# volume_val (giá trị volume)

import pygame
import play_screen
import sys, os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TARGET_FOLDER = os.path.join(BASE_DIR, "savegame")

class SaveGame:
    def __init__(self, filename, game):
        filename += ".bin"
        self.filename = os.path.join(TARGET_FOLDER, filename)
        print(filename)
        self.game = game

    def SaveCurrentGame(self):
        mode = 1 if self.game.mode == "1 Player" else 0
        
        player1 = self.game.players[0]
        player2 = self.game.players[1]

        moves = []
        history_x = self.game.history[0]
        history_o = self.game.history[1]
        
        total_moves = len(history_x) + len(history_o)
        
        for i in range(total_moves):
            if i % 2 == 0:
                moves.append(history_x[i // 2])
            else:
                moves.append(history_o[i // 2])

        volume_val = self.game.volume
        rule_mode = self.game.rule

        with open(self.filename, "w", encoding="utf-8") as savegame:
            savegame.write(f"{mode}\n")
            
            savegame.write(f"{player1}\n")
            
            if mode == 0:
                savegame.write(f"{player2}\n")
            
            savegame.write(f"{total_moves}\n")
            
            for x, y in moves:
                savegame.write(f"{x} {y}\n")
                
            savegame.write(f"{volume_val}\n")
            savegame.write(f"{rule_mode}\n")
        


if __name__ == "__main__":
    print("Run save_game.py")