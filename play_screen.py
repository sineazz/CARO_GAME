import pygame
from ai import GomokuAI
import sys
import os

# Màu
BACKGROUND = (255 , 194 , 203)
BLACK = (0 , 0 , 0)
WHITE = (255 , 255 , 255)
RED = (255 , 0 , 0)
BLUE = (0 , 0 , 255)

# kích thước
NUM_ROW = 20 # số lượng hàng trong bảng
NUM_COL = 20 # số lượng cột trong bảng
NUM_ROW_CELL = 30 # số lượng hàng mỗi ô (pixel)
NUM_COL_CELL = 30 # số lượng cột mỗi ô (pixel)

def Inside(x , y):
    return x >= 0 and x < NUM_COL and y >= 0 and y < NUM_ROW

def Valid(x , y , mark):
    return Inside(x , y) and mark[0][x][y] == False and mark[1][x][y] == False

class PlayScreen:
    def __init__(self):
         # Khởi tạo phông chữ và tài nguyên giao diện
        VIETNAMESE_FONTS = ["segoe ui", "arial", "tahoma"]
        self.fontGameOver = pygame.font.SysFont(VIETNAMESE_FONTS , 50 , bold = True)
        self.fontPressSpace = pygame.font.SysFont(VIETNAMESE_FONTS , 20 , italic = True)
        self.fontDraw = pygame.font.SysFont(VIETNAMESE_FONTS , 30 , bold = True)
        self.fontRedBlue = pygame.font.SysFont(VIETNAMESE_FONTS , 30 , bold = True)
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.Xicon = pygame.image.load(os.path.join(BASE_DIR, "image", "caroX.png")).convert_alpha()
        self.Oicon = pygame.image.load(os.path.join(BASE_DIR, "image", "caroO.png")).convert_alpha()

        # khởi tạo thông số mặc định của setting
        self.players = ["Player1", "Player2"]
        self.mode = "1 Player"
        self.volume = 0.5
        self.ai_enabled = True
        self.ai = GomokuAI(NUM_ROW,NUM_COL)
        self.reset()


    # reset thông số mặc định của game màn hình 3
    def reset(self):
        self.pausing = False
        self.player = 0
        self.history = [[], []]
        self.mark = [
            [[False for j in range(NUM_COL)] for j in range(NUM_ROW)],
            [[False for j in range(NUM_COL)] for j in range(NUM_ROW)],
        ]
        self.pos = [-1, -1]
        self.ai.reset()
    

    # đọc thông số setting được truyền vào từ màn hình setting
    def apply_config(self, config):
        self.players = config["players"]
        self.mode = config["mode"]
        self.volume = config["volume"]
        if self.mode == "1 Player":
            self.ai_enabled = True
        else: self.ai_enabled = False
        self.reset()
        
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return "QUIT"
       
        if self.ai_enabled == False or self.player == 0:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == pygame.BUTTON_LEFT: # click chuột trái để chọn tọa độ nước đi tiếp theo
                    [x , y] = event.pos
                    x = x // NUM_COL_CELL
                    y = y // NUM_ROW_CELL
                    if Valid(x , y , self.mark):
                        self.pos[0] = x
                        self.pos[1] = y
                elif event.button == pygame.BUTTON_RIGHT: # click chuột phải để hủy chọn tọa độ nước đi tiếp theo
                    [x , y] = event.pos
                    x = x // NUM_COL_CELL
                    y = y // NUM_ROW_CELL
                    if x == self.pos[0] and y == self.pos[1]:
                        self.pos[0] = -1
                        self.pos[1] = -1
        
        if self.ai_enabled == False or self.player == 0:
            if self.pausing == False and event.type == pygame.KEYDOWN:
                if (event.key == pygame.K_x and self.player == 0) or (event.key == pygame.K_o and self.player == 1): # người chơi 0 là X , người chơi 1 là O
                    [x , y] = self.pos
                    if Valid(x , y , self.mark):
                        self.mark[self.player][x][y] = True
                        self.history[self.player].append([x , y])
                        if self.ai_enabled == True:
                            self.ai.apply_Human_move(x, y) 
                        # sau khi đi nước tọa độ điểm đi nước tiếp theo sẽ được hủy
                        self.pos[0] = -1
                        self.pos[1] = -1
                        return "XO"
        elif self.ai_enabled == True and self.player == 1:
            if self.pausing == False:
                [x , y] = self.ai.best_move()
                if Valid(x , y , self.mark):
                    self.mark[self.player][x][y] = True
                    self.history[self.player].append([x , y])
                    self.ai.apply_AI_move(x, y)
                    # sau khi đi nước tọa độ điểm đi nước tiếp theo sẽ được hủy
                    self.pos[0] = -1
                    self.pos[1] = -1
                    return "XO"
        
        if self.pausing:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.reset()
                    return "Space"
                            
        
    def update(self):
        pass

    
        
    def draw(self , screen):
        screen.fill(BACKGROUND) # tô nền màu đen
        
        # Vẽ bảng 
        # mỗi ô trong bảng chiếm 30x30 pixel
        # nên bảng có 20x20 ô
            
        for i in range(NUM_ROW + 1): # kẻ NUM_ROW + 1 đường kẻ ngang
            pygame.draw.line(screen , WHITE , (0 , NUM_ROW_CELL * i) , (600 , NUM_ROW_CELL * i)) # trên "screen" màu trắng bắt đầu tại điểm (0 , 30 * i) đến (600 , 30 * i)
            
        for i in range(NUM_COL + 1): # kẻ NUM_COL + 1 đường kẻ dọc
            pygame.draw.line(screen , WHITE , (NUM_COL_CELL * i , 0) , (NUM_COL_CELL * i , 600)) # trên "screen" màu trắng bắt đầu tại điểm (30 * i , 0) đến (30 * i , 600)
    
        for [x , y] in self.history[0]: # tô màu các ô người chơi 1 đã chọn
            screen.blit(self.Xicon ,  (x * NUM_COL_CELL + 1 , y * NUM_ROW_CELL + 1))
            
        for [x , y] in self.history[1]: # tô màu các ô người chơi 1 đã chọn
            screen.blit(self.Oicon ,  (x * NUM_COL_CELL + 1 , y * NUM_ROW_CELL + 1))
            
        if Inside(self.pos[0] , self.pos[1]):
            pygame.draw.rect(screen , WHITE , (self.pos[0] * NUM_COL_CELL + 1 , self.pos[1] * NUM_ROW_CELL + 1 , 29 , 29))

    def Win(self , grid , mark):
        
        # check 5 ô liên tiếp trên hàng
        for i in range(NUM_ROW):
            cur = 0
            for j in range(NUM_COL):
                if grid[i][j] == True:
                    cur += 1
                else:
                    cur = 0
                if cur >= 5:
                    return "Win"
            
        # check 5 ô liên tiếp trên cột
        for j in range(NUM_COL):
            cur = 0
            for i in range(NUM_ROW):
                if grid[i][j] == True:
                    cur += 1
                else:
                    cur = 0
                if cur >= 5:
                    return "Win"
            
        # check 5 ô liên tiếp trên đường chéo chính
        
        for s in range(0 , NUM_ROW + NUM_COL - 1):
            cur = 0
            for i in range(NUM_ROW):
                j = s - i
                if Inside(i , j) and grid[i][j] == True:
                    cur += 1
                else:
                    cur = 0
                if cur >= 5:
                    return "Win"
                
        # check 5 ô liên tiếp trên đường chéo phụ
        
        for s in range(- NUM_ROW + 1 , NUM_COL):
            cur = 0
            for i in range(NUM_ROW):
                j = i - s
                if Inside(i , j) and grid[i][j]:
                    cur += 1
                else:
                    cur = 0
                if cur >= 5:
                    return "Win"
        
        NumCellUnMarked = 0
        
        for i in range(NUM_ROW):
            for j in range(NUM_COL):
                if Valid(i , j , mark):
                    NumCellUnMarked += 1
                    
        if NumCellUnMarked == 0:
            return "Draw"
        
        return "ToBeContinue"
    
    def WhoIsWinner(self):
        RedIsWinner = self.Win(self.mark[0] , self.mark)
        BlueIsWinner = self.Win(self.mark[1] , self.mark)
        if RedIsWinner == "Win":
            return "Red"
        
        if BlueIsWinner == "Win":
            return "Blue"
        
        if RedIsWinner == "Draw" and BlueIsWinner == "Draw":
            return "Draw"
        
        return "ToBeContinue"
                
    def GameOver(self , screen , Winner):
        screen.fill(BLACK)
        GameOverText = self.fontGameOver.render("Game Over!", True, WHITE)
        PressSpace = self.fontPressSpace.render("Press Space to Continue" , True , WHITE)
        DrawText = self.fontDraw.render("Draw" , True , WHITE)
        RedBlueText = self.fontRedBlue.render(Winner , True , Winner)
        screen.blit(GameOverText , (175 ,220 ,200 ,60))
        if Winner == "Draw":
           screen.blit(DrawText , (275 , 300 , 200 , 60))
        else:
            screen.blit(RedBlueText , (275 , 300 , 200 , 60))
        screen.blit(PressSpace , (210 , 370 , 200 , 60))
        
        

if __name__ == "__main__":
    
    pygame.init()
    screen = pygame.display.set_mode((601 , 601))
    pygame.display.set_caption('Caro Game')
    clock = pygame.time.Clock()
    running = True
    
    playscreen = PlayScreen()
    
    while running:
        
        Winner = playscreen.WhoIsWinner()
        if Winner != "ToBeContinue":
            playscreen.pausing = True
            playscreen.GameOver(screen , Winner)    
        else:
            playscreen.draw(screen)
        
        for event in pygame.event.get():
            option = playscreen.handle_event(event);   
            if option == "QUIT":
                running = False
            elif option == "XO":
                playscreen.player ^= 1
            elif option == "Space":
                playscreen.player = 0
    
                
        pygame.display.flip()
        clock.tick(60)
        
        
    pygame.quit()
    sys.exit()