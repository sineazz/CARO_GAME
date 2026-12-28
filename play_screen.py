import pygame
from ai import GomokuAI
import sys
import os
import threading
import audio

# Màu
BACKGROUND = (255, 194, 203)
BOARD = (255, 248, 245)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
LINE = (215, 145, 160)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
BORDER_COLOR = (175, 95, 115)
SHADOW_COLOR = (220, 155, 170)
BTN_HOVER = (250, 232, 236)  # Màu khi di chuột vào nút Back

# Kích thước
NUM_ROW = 22  # số lượng hàng trong bảng
NUM_COL = 22  # số lượng cột trong bảng
NUM_ROW_CELL = 30  # số lượng hàng mỗi ô (pixel)
NUM_COL_CELL = 30  # số lượng cột mỗi ô (pixel)


def Inside(x, y):
    return x >= 2 and x < NUM_COL and y >= 2 and y < NUM_ROW


def Valid(x, y, mark):
    return Inside(x, y) and mark[0][x - 2][y - 2] == False and mark[1][x - 2][y - 2] == False


class PlayScreen:
    def __init__(self):
        # Khởi tạo phông chữ và tài nguyên giao diện
        VIETNAMESE_FONTS = ["segoe ui", "arial", "tahoma"]
        self.fontGameOver = pygame.font.SysFont(VIETNAMESE_FONTS, 50, bold=True)
        self.fontPressSpace = pygame.font.SysFont(VIETNAMESE_FONTS, 20, italic=True)
        self.fontDraw = pygame.font.SysFont(VIETNAMESE_FONTS, 30, bold=True)
        self.fontRedBlue = pygame.font.SysFont(VIETNAMESE_FONTS, 30, bold=True)
        self.fontRoundLabel = pygame.font.SysFont(VIETNAMESE_FONTS, 20, bold=True)
        self.fontRounds = pygame.font.SysFont(VIETNAMESE_FONTS, 44, bold=True)
        self.fontPlayerName = pygame.font.SysFont(VIETNAMESE_FONTS, 24, bold=True)
        self.fontTurnStatus = pygame.font.SysFont(VIETNAMESE_FONTS, 15, italic=True)
        self.fontBackBtn = pygame.font.SysFont(VIETNAMESE_FONTS, 18, bold=True)

        # # Khung hình chữ nhật của nút Back (Góc trên bên trái, nằm gọn phía trên bàn cờ)
        # self.back_rect = pygame.Rect(20, 12, 95, 36)
        # Nút Pause (góc trên bên trái, dạng vuông vẽ icon ||)
        self.pause_rect = pygame.Rect(20, 12, 42, 36)

        # Nút Back / Undo (căn giữa bên dưới 2 thẻ Player)
        self.back_rect = pygame.Rect(890, 430, 160, 46)



        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.Xicon = pygame.image.load(os.path.join(BASE_DIR, "image", "caroX.png")).convert_alpha()
        self.Oicon = pygame.image.load(os.path.join(BASE_DIR, "image", "caroO.png")).convert_alpha()
        self.rounds = 1
        self.active = False

        # Khởi tạo thông số mặc định của setting
        self.rule = 0
        self.players = ["Player1", "Player2"]
        self.mode = "1 Player"
        self.volume = 0.5
        self.ai_enabled = True
        self.ai_thinking = False
        self.ai = GomokuAI(NUM_ROW - 2, NUM_COL - 2)
        self.reset()
        

    # Reset thông số mặc định của game màn hình 3
    def reset(self):
        self.pausing = False
        self.ai_thinking = False
        self.end_sound_player = False
        self.player = 0
        self.rounds = 1
        self.history = [[], []]
        self.mark = [
            [[False for j in range(NUM_COL)] for i in range(NUM_ROW)],
            [[False for j in range(NUM_COL)] for i in range(NUM_ROW)],
        ]
        self.pos = [-1, -1]
        self.ai.reset()

    # Đọc thông số setting được truyền vào từ màn hình setting
    def apply_config(self, config):
        self.players = config["players"]
        self.mode = config["mode"]
        self.volume = config["volume"]
        if self.mode == "1 Player":
            self.ai_enabled = True
        else:
            self.ai_enabled = False
        self.rule = config["rule"]
        self.reset()

    def ai_running(self):
        [x, y] = self.ai.best_move()
        if Valid(x + 2, y + 2, self.mark):
            self.mark[1][x][y] = True
            self.lastmove = (x, y)
            self.history[1].append([x, y])
            self.ai.apply_AI_move(x, y)
            audio.Gameplay("draw")
            # sau khi đi nước tọa độ điểm đi nước tiếp theo sẽ được hủy
            self.pos[0] = -1
            self.pos[1] = -1
        self.player ^= 1
        self.rounds += 1
        self.ai_thinking = False

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return "QUIT"

        # Kiểm tra click nút Back (hoạt động cả khi đang chơi lẫn lúc Game Over)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
            if self.back_rect.collidepoint(event.pos):
                audio.UI_game("click")
                return "BACK"
            if self.pause_rect.collidepoint(event.pos):
                audio.UI_game("click")
                return "PAUSE"

        if self.ai_enabled == False or self.player == 0:
            [x, y] = pygame.mouse.get_pos()
            x = x // NUM_COL_CELL
            y = y // NUM_ROW_CELL
            if Valid(x, y, self.mark):
                self.pos[0] = x - 2
                self.pos[1] = y - 2
            else:
                self.pos[0] = -1
                self.pos[1] = -1

        if self.ai_thinking == True:
            return None

        if self.ai_enabled == False or self.player == 0:
            if self.pausing == False and event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == pygame.BUTTON_LEFT:  # người chơi 0 là X , người chơi 1 là O
                    [x, y] = event.pos
                    x = x // NUM_COL_CELL
                    y = y // NUM_ROW_CELL
                    if Valid(x, y, self.mark):
                        audio.Gameplay("draw")
                        self.mark[self.player][x - 2][y - 2] = True
                        self.history[self.player].append([x - 2, y - 2])
                        if self.ai_enabled == True:
                            self.ai.apply_Human_move(x - 2, y - 2)
                        # sau khi đi nước tọa độ điểm đi nước tiếp theo sẽ được hủy
                        self.pos[0] = -1
                        self.pos[1] = -1

                        if self.ai_enabled == True:
                            winner, _, _ = self.WhoIsWinner()
                            if winner == "ToBeContinue": 
                                self.ai_thinking = True
                                # self.player ^= 1
                                # self.rounds += 1
                                threading.Thread(target=self.ai_running, daemon=True).start()

                        return "XO"

        if self.pausing:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.rounds += 1
                    self.reset()
                    audio.UI_game("click")
                    return "Space"

        if self.pausing and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.replay_rect.collidepoint(event.pos):
                self.reset()
                audio.UI_game("click")
                return "Space"
            if self.quit_rect.collidepoint(event.pos):
                audio.UI_game("click")
                return "Quit"

    def update(self):
        pass
    
    def Back(self):
        self.pausing = False
        if self.ai_enabled == False and self.history[self.player ^ 1]:
            [x , y] = self.history[self.player ^ 1].pop()
            self.mark[self.player ^ 1][x][y] = 0
            self.player ^= 1
            self.rounds -= 1
        elif self.ai_enabled == True:
            if self.history[self.player ^ 1]:
                self.ai.undo()
                [x , y] = self.history[self.player ^ 1].pop()
                self.mark[self.player ^ 1][x][y] = 0
                self.player ^= 1
                self.rounds -= 1
                if self.player == 1:
                    self.ai.undo()
                    [x , y] = self.history[self.player ^ 1].pop()
                    self.mark[self.player ^ 1][x][y] = 0
                    self.player ^= 1
                    self.rounds -= 1

    def draw_back_button(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = self.back_rect.collidepoint(mouse_pos)
        bg_color = BTN_HOVER if is_hovered else BOARD

        # Đổ bóng nhẹ
        shadow_rect = self.back_rect.move(0, 3)
        pygame.draw.rect(screen, SHADOW_COLOR, shadow_rect, border_radius=10)

        # Nền và viền nút
        pygame.draw.rect(screen, bg_color, self.back_rect, border_radius=10)
        pygame.draw.rect(screen, BORDER_COLOR, self.back_rect, width=2, border_radius=10)

        # Vẽ chữ "Undo" căn giữa
        text_surf = self.fontBackBtn.render("Undo", True, BORDER_COLOR)
        text_rect = text_surf.get_rect(center=self.back_rect.center)
        screen.blit(text_surf, text_rect)

    def draw_pause_button(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = self.pause_rect.collidepoint(mouse_pos)
        bg_color = BTN_HOVER if is_hovered else BOARD

        # Đổ bóng nhẹ + nền + viền
        pygame.draw.rect(screen, SHADOW_COLOR, self.pause_rect.move(0, 3), border_radius=10)
        pygame.draw.rect(screen, bg_color, self.pause_rect, border_radius=10)
        pygame.draw.rect(screen, BORDER_COLOR, self.pause_rect, width=2, border_radius=10)

        # Vẽ 2 gạch dọc "||" căn giữa nút
        bar_w, bar_h, gap = 4, 16, 5
        left_x = self.pause_rect.centerx - gap // 2 - bar_w
        right_x = self.pause_rect.centerx + gap // 2 + 1
        top_y = self.pause_rect.centery - bar_h // 2

        pygame.draw.rect(screen, BORDER_COLOR, (left_x, top_y, bar_w, bar_h), border_radius=2)
        pygame.draw.rect(screen, BORDER_COLOR, (right_x, top_y, bar_w, bar_h), border_radius=2)
    
    def draw_round_card(self, screen):
        card_rect = pygame.Rect(850, 60, 240, 105)
        shadow_rect = card_rect.move(0, 4)

        # Đổ bóng nhẹ
        pygame.draw.rect(screen, SHADOW_COLOR, shadow_rect, border_radius=18)

        # Nền thẻ & viền bo góc
        pygame.draw.rect(screen, BOARD, card_rect, border_radius=18)
        pygame.draw.rect(screen, BORDER_COLOR, card_rect, width=3, border_radius=18)

        # Nhãn "ROUND"
        label_surf = self.fontRoundLabel.render("ROUND", True, BORDER_COLOR)
        label_rect = label_surf.get_rect(center=(card_rect.centerx, card_rect.top + 28))
        screen.blit(label_surf, label_rect)

        # Đường kẻ phân cách
        pygame.draw.line(
            screen,
            LINE,
            (card_rect.left + 40, card_rect.top + 46),
            (card_rect.right - 40, card_rect.top + 46),
            2,
        )

        # Số vòng đấu căn giữa
        round_surf = self.fontRounds.render(f"{self.rounds:02d}", True, BLACK)
        round_rect = round_surf.get_rect(center=(card_rect.centerx, card_rect.top + 76))
        screen.blit(round_surf, round_rect)

    def draw_turn_cards(self, screen):
        icons = [self.Xicon, self.Oicon]

        for i in range(2):
            card_rect = pygame.Rect(790, 200 + i * 110, 360, 90)
            is_turn = (self.player == i)

            if is_turn:
                bg_color = BOARD
                name_color = BLACK
            else:
                bg_color = (245, 225, 230)
                name_color = (140, 120, 130)

            pygame.draw.rect(screen, bg_color, card_rect, border_radius=16)

            big_icon = pygame.transform.smoothscale(icons[i], (42, 42))
            screen.blit(big_icon, (card_rect.x + 22, card_rect.centery - 21))

            name_surf = self.fontPlayerName.render(self.players[i], True, name_color)
            name_rect = name_surf.get_rect(midleft=(card_rect.x + 80, card_rect.centery))
            screen.blit(name_surf, name_rect)


    def draw(self, screen):
        screen.fill(BACKGROUND)

        # Vẽ nút Back ở góc trên trái
        self.draw_back_button(screen)

        self.draw_pause_button(screen)

        # Vẽ thẻ hiển thị Round & Turn
        self.draw_round_card(screen)
        self.draw_turn_cards(screen)

        # Vẽ bảng (mỗi ô 30x30 pixel -> bảng 20x20 ô)
        pygame.draw.rect(screen, BOARD, (60, 60, 600, 600))

        for i in range(3, NUM_ROW):
            pygame.draw.line(screen, LINE, (60, NUM_ROW_CELL * i), (660, NUM_ROW_CELL * i))

        for i in range(3, NUM_COL):
            pygame.draw.line(screen, LINE, (NUM_COL_CELL * i, 60), (NUM_COL_CELL * i, 660))

        for i in {2, NUM_ROW}:
            pygame.draw.line(screen, BORDER_COLOR, (60, NUM_ROW_CELL * i), (660, NUM_ROW_CELL * i))

        for i in {2, NUM_COL}:
            pygame.draw.line(screen, BORDER_COLOR, (NUM_COL_CELL * i, 60), (NUM_COL_CELL * i, 660))

        for [x, y] in self.history[0]:
            screen.blit(self.Xicon, ((x + 2) * NUM_COL_CELL + 1, (y + 2) * NUM_ROW_CELL + 1))

        for [x, y] in self.history[1]:
            screen.blit(self.Oicon, ((x + 2) * NUM_COL_CELL + 1, (y + 2) * NUM_ROW_CELL + 1))

        if Inside(self.pos[0] + 2, self.pos[1] + 2):
            pygame.draw.rect(
                screen,
                LINE,
                ((self.pos[0] + 2) * NUM_COL_CELL + 1, (self.pos[1] + 2) * NUM_ROW_CELL + 1, 29, 29),
            )

        # Xem ai là người thắng
        winner, first, last = self.WhoIsWinner()
        if winner != "ToBeContinue":
            if not self.end_sound_player:
                audio.Gameplay("end")
                self.end_sound_player = True
            self.pausing = True
            self.GameOver(screen, winner, first, last)
        else:
            self.end_sound_player = False;


        #Draw nước đi mới nhất
        lastmove = None
        if self.history[0] or self.history[1]:
            if self.history[0] and self.history[1]:
                if self.player == 0:
                    lastmove = self.history[1][-1]
                else:
                    lastmove = self.history[0][-1]
            elif self.history[0]:
                lastmove = self.history[0][-1]
            else:
                lastmove = self.history[1][-1]
        if lastmove is not None:
            x, y = lastmove

            pygame.draw.rect(
                screen,
                (255, 215, 0),
                (
                    (x + 2) * NUM_COL_CELL,
                    (y + 2) * NUM_ROW_CELL,
                    NUM_COL_CELL,
                    NUM_ROW_CELL
                ),
                3
            )

    def Win(self, grid, mark):

        # Check 5 ô liên tiếp trên hàng
        for i in range(NUM_ROW - 2):
            cur = 0
            for j in range(NUM_COL - 2):
                if grid[i][j] == True:
                    cur += 1
                else:
                    cur = 0
                if cur >= 5:
                    if self.rule == False:
                        return "Win", (i, j - 4), (i, j)
                    if Valid(i + 2, j - cur + 2, mark) or Valid(i + 2, j + 1 + 2, mark):
                        return "Win", (i, j - 4), (i, j)

        # Check 5 ô liên tiếp trên cột
        for j in range(NUM_COL - 2):
            cur = 0
            for i in range(NUM_ROW - 2):
                if grid[i][j] == True:
                    cur += 1
                else:
                    cur = 0
                if cur >= 5:
                    if self.rule == False:
                        return "Win", (i - 4, j), (i, j)
                    if Valid(i - cur + 2, j + 2, mark) or Valid(i + 1 + 2, j + 2, mark):
                        return "Win", (i - 4, j), (i, j)

        # Check 5 ô liên tiếp trên đường chéo chính
        for s in range(0, NUM_ROW - 2 + NUM_COL - 2 - 1):
            cur = 0
            for i in range(NUM_ROW - 2):
                j = s - i
                if Inside(i + 2, j + 2) and grid[i][j] == True:
                    cur += 1
                else:
                    cur = 0
                if cur >= 5:
                    if self.rule == False:
                        return "Win", (i - 4, j + 4), (i, j)
                    if Valid(i - cur + 2, j + cur + 2, mark) or Valid(i + 1 + 2, j - 1 + 2, mark):
                        return "Win", (i - 4, j + 4), (i, j)

        # Check 5 ô liên tiếp trên đường chéo phụ
        for s in range(-NUM_ROW + 2 + 1, NUM_COL - 2):
            cur = 0
            for i in range(NUM_ROW - 2):
                j = i - s
                if Inside(i + 2, j + 2) and grid[i][j]:
                    cur += 1
                else:
                    cur = 0
                if cur >= 5:
                    if self.rule == False:
                        return "Win", (i - 4, j - 4), (i, j)
                    if Valid(i - cur + 2, j - cur + 2, mark) or Valid(i + 1 + 2, j + 1 + 2, mark):
                        return "Win", (i - 4, j - 4), (i, j)

        NumCellUnMarked = 0
        for i in range(NUM_ROW - 2):
            for j in range(NUM_COL - 2):
                if Valid(i, j, mark):
                    NumCellUnMarked += 1

        if NumCellUnMarked == 0:
            return "Draw", None, None

        return "ToBeContinue", None, None

    def WhoIsWinner(self):
        RedIsWinner, red_first, red_last = self.Win(self.mark[0], self.mark)
        BlueIsWinner, blue_first, blue_last = self.Win(self.mark[1], self.mark)
        if RedIsWinner == "Win":
            return "Red", red_first, red_last

        if BlueIsWinner == "Win":
            return "Blue", blue_first, blue_last

        if RedIsWinner == "Draw" and BlueIsWinner == "Draw":
            return "Draw", None, None

        return "ToBeContinue", None, None

    def GameOver(self, screen, Winner, first, last):

        # Highlight 2 ô đầu cuối
        for cell in (first, last):
            if cell is not None:
                x, y = cell
                rect = pygame.Rect(
                    (x + 2) * NUM_COL_CELL,
                    (y + 2) * NUM_ROW_CELL,
                    NUM_COL_CELL,
                    NUM_ROW_CELL,
                )
                pygame.draw.rect(screen, (255, 215, 0), rect, 3)

        # Vẽ Line xuyên qua 5 con
        if first is not None and last is not None:
            x1, y1 = first
            x2, y2 = last

            # Tọa độ center
            start = (
                (x1 + 2) * NUM_COL_CELL + NUM_COL_CELL // 2,
                (y1 + 2) * NUM_ROW_CELL + NUM_ROW_CELL // 2,
            )

            end = (
                (x2 + 2) * NUM_COL_CELL + NUM_COL_CELL // 2,
                (y2 + 2) * NUM_ROW_CELL + NUM_ROW_CELL // 2,
            )

            pygame.draw.line(screen, (255, 215, 0), start, end, 4)


        # Vẽ winner
        if Winner == "Red":
            text = f"{self.players[0]} thắng!"
        elif Winner == "Blue":
            text = f"{self.players[1]} thắng!"
        else:
            text = "Hòa!"

        label = self.fontPlayerName.render(text, True, BORDER_COLOR)
        screen.blit(label, label.get_rect(center = (970, 520)))

        # Vẽ 2 nút quit, replay

        mouse_pos = pygame.mouse.get_pos()
        self.quit_rect = pygame.Rect(810, 570, 150, 55)
        self.replay_rect = pygame.Rect((990 + 810) // 2, 570, 170, 55)

        buttons = [
            # (self.quit_rect, "Quit", (190, 50, 65), (220, 70, 80)),
            (self.replay_rect, "Replay", (45, 145, 95), (60, 170, 110)),
        ]

        for rect, label, normal_color, hover_color in buttons:
            color = hover_color if rect.collidepoint(mouse_pos) else normal_color
            pygame.draw.rect(screen, color, rect, border_radius = 8)

            text = self.fontBackBtn.render(label, True, WHITE)
            screen.blit(text, text.get_rect(center = rect.center))


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Caro Game")
    clock = pygame.time.Clock()
    running = True

    playscreen = PlayScreen()

    while running:
        Winner = playscreen.WhoIsWinner()
        if Winner != "ToBeContinue":
            playscreen.pausing = True
            playscreen.GameOver(screen, Winner)
            #audio.Gameplay("end");
        else:
            playscreen.draw(screen)

        for event in pygame.event.get():
            option = playscreen.handle_event(event)
            if option == "QUIT":
                running = False
            elif option == "BACK":
                # Khi ghép với file main quản lý nhiều màn hình, bạn dùng tín hiệu "BACK" này để chuyển về Menu/Setting
                print("Back button clicked!")
                playscreen.reset()
            elif option == "XO":
                playscreen.player ^= 1
            elif option == "Space":
                playscreen.player = 0

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()