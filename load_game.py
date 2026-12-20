# Format Input
# Mode (0/1 - 0: 2 players. 1: 1 player)
# Name Player 1
# Name Player 2 (Nếu mode == 0)
# n (Tổng số bước đi)
# [x, y] (n dòng, X đi trước 0 đi sau)
# volume_val (giá trị volume)
# rule_mode


import pygame
import play_screen
import sys, os


class LoadGame:

    def __init__(self, filename, game):

        self.filename = filename 
        self.game = game

    def LoadSaveGame(self):

        with open(self.filename, "r", encoding = "utf-8") as savegame:
            lines = savegame.readlines()
        
        #Read file_chosen.bin

        mode = int(lines[0].strip())    
        player1 = lines[1].strip()

        index_line = 2
        if mode == 0:
            player2 = lines[index_line].strip()
            index_line += 1
        else:
            player2 = "AI"

        n = int(lines[index_line].strip())
        
        index_line += 1

        moves = []

        for i in range(n):
            x, y = map(int, lines[index_line + i].split())  
            moves.append([x, y])
        index_line += n

        volume_val = float(lines[index_line].strip())
        rule_mode = int(lines[index_line + 1].strip())

        #Apply config
        config = {
            "players": [player1, player2],
            "mode": "1 Player" if mode == 1 else "2 Players",
            "volume": volume_val,
            "rule" : rule_mode
        }
        self.game.apply_config(config)
        self.game.rounds = n + 1
        #Tao lai ban co
        for i in range(n):
            x, y = moves[i]
            player= i % 2

            self.game.mark[player][x][y] = True
            self.game.history[player].append([x, y])

            if mode == 1:
                if player == 0:
                    self.game.ai.apply_Human_move(x, y)
                else:
                    self.game.ai.apply_AI_move(x, y)
        
        # Cap nhat nuoc di hien tai
        self.game.player = n % 2
        
if __name__ == "__main__":
    print("Run load_game.py")

    
