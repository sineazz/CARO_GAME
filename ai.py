"""
ai.py - AI cho game Caro (Gomoku, 5 quân liên tiếp) trên bàn NxM.

Thuật toán:
    Minimax + Alpha-Beta + Iterative Deepening (giới hạn thời gian)
    + đánh giá tăng dần (incremental) theo mẫu hình trên từng đường.

Quy ước (khớp với main.py):
                            -> giá trị 0 trong bàn cờ của AI là ô trống
    - mark[0] là người (X)  -> giá trị 1 trong bàn cờ của AI
    - mark[1] là máy   (O)  -> giá trị 2 trong bàn cờ của AI
    - Toạ độ board[x][y]: x = cột (0..NUM_COL-1), y = hàng (0..NUM_ROW-1)
      (giống mark[p][x][y])
    # Board pygame (Toa do Descartes)
    #   y
    # x 0 1 2 3 ... (NUM_COL)
    #   1
    #   2
    #   3
    #   ...
    #   (NUM_ROW)

Cách dùng với main.py (cập nhật liên tục, KHÔNG load lại mỗi lượt):
    ai = GomokuAI(NUM_ROW, NUM_COL)
    ai.apply_Human_move(x, y)      # mỗi khi người đánh xong
    x, y = ai.best_move()          # tới lượt máy
    ai.apply_AI_move(x, y)         # báo lại cho AI biết nước máy vừa đánh
    ai.reset()                     # khi bắt đầu ván mới
"""

# Thư viện thời gian (để limit thgian AI suy nghĩ nước đi)
import time
class TimeUp(Exception):
    pass


EMPTY, HUMAN, AI = 0, 1, 2

# Bảng đổi ký tự: chuỗi gốc dùng '1' = người, '2' = máy
_T_AI = str.maketrans("12", "ox")   # nhìn từ máy: 2 là 'x', 1 là 'o'
_T_HU = str.maketrans("12", "xo")   # nhìn từ người: 1 là 'x', 2 là 'o'
_CH = ".12"

WIN = 10_000_000          # điểm "thắng chắc"
INF = float("inf")
ATT, DEF = 10, 11         # trọng số tấn công / phòng thủ (phòng thủ nhỉnh hơn một chút)

# Mẫu hình viết theo góc nhìn của 1 người chơi:
#   x = quân mình, o = quân địch hoặc ngoài biên, . = ô trống
# (cố ý chấp nhận một chút đếm trùng, vì đây chỉ là heuristic)
PATTERNS = [
    ("xxxxx",  1_000_000),   # 5 liên tiếp: thắng
    (".xxxx.",   100_000),   # 4 mở: thắng chắc
    ("xxxx.",     10_000),   # 4 bị chặn một đầu: buộc đối thủ phải chặn
    (".xxxx",     10_000),
    ("x.xxx",     10_000),   # 4 bị hở giữa
    ("xxx.x",     10_000),
    ("xx.xx",     10_000),
    (".xxx.",      5_000),   # 3 mở
    (".xx.x.",     4_000),   # 3 hở giữa
    (".x.xx.",     4_000),
    ("oxxx.",        400),   # 3 bị chặn một đầu
    (".xxxo",        400),
    (".xx.",         150),   # 2 mở
    (".x.x.",         60),
    (".x.",            5),
]
# Tính điểm của chuỗi theo quy ước Patterns
def _score_str(s):
    total = 0
    for pat, val in PATTERNS:
        c = s.count(pat)
        if c:
            total += c * val
    return total



class GomokuAI:
    # Khởi tạo
    def __init__(self, NUM_ROW = 20, NUM_COL = 20, breadth = 5, root_breadth = 8):
        self.NUM_ROW = NUM_ROW
        self.NUM_COL = NUM_COL
        self.breadth = breadth            # số nước ứng viên tối đa ở các tầng trong
        self.root_breadth = root_breadth  # số nước ứng viên tối đa ở gốc
        self.deadline = 0
        # near[x][y] = các ô trong bán kính 2 quanh (x, y)
        self.near = [[[(a, c)
                for a in range(max(0, x - 2), min(NUM_COL, x + 3))
                for c in range(max(0, y - 2), min(NUM_ROW, y + 3))]
                for y in range(NUM_ROW)] for x in range(NUM_COL)]
        self.reset()

    # Reset GomokuAI
    def reset(self):
        NUM_ROW = self.NUM_ROW
        NUM_COL = self.NUM_COL
        self.board = [[0] * NUM_ROW for _ in range(NUM_COL)]
        self.near_count = [[0] * NUM_ROW for _ in range(NUM_COL)] # số quân nằm trong bán kính 2
        # điểm (AI, HUMAN) của từng đường: hàng (0), cột (1), chéo chính (2), chéo phụ (3)
        self.line_scores = [[(0, 0)] * NUM_ROW,     # tren -> duoi: y
                            [(0, 0)] * NUM_COL,     # trai -> phai: x
                            [(0, 0)] * (NUM_ROW + NUM_COL - 1), # trai duoi -> phai tren : x - y + (NUM_ROW - 1)
                            [(0, 0)] * (NUM_ROW + NUM_COL - 1)] # trai tren -> phai duoi : x + y

        self.total = 0      # tổng điểm thế cờ (góc nhìn máy)
        self.stack = []
        self.stones = 0

    # Lấy hàng / côt / chéo chính / chéo phụ
    def get_line(self, dir, i):
        NUM_ROW = self.NUM_ROW
        NUM_COL = self.NUM_COL
        board = self.board

        if dir == 0: # Hang y = i
            return [board[x][i] for x in range(NUM_COL)]
        if dir == 1: # Cot x = i
            return board[i]
        if dir == 2: # Cheo chinh: (x, y) | x - y + NUM_ROW - 1 = i
            k = i - (NUM_ROW - 1)
            # (x0, y0) trai tren
            x0 = max(k, 0)
            y0 = x0 - k

            return [board[x0 + t][y0 + t] for t in range(min(NUM_COL - x0, NUM_ROW - y0))]
        if dir == 3: # Cheo phu: (x, y) | x + y = i
            # (x0, y0) phai tren
            x0 = min(i, NUM_COL - 1)
            y0 = i - x0
            return [board[x0 - t][y0 + t] for t in range(min(x0 + 1, NUM_ROW - y0))]
        return []

    def calc_line_score(self, dir, i):
        line = self.get_line(dir, i)
        if(len(line) < 5): # Line không đủ 5 phần tử thì giá trị bằng 0
            return (0, 0)

        # Chuyển line thành chuỗi
        raw = "".join([_CH[v] for v in line])
        AI_scorce = HUMAN_scorce = 0

        # Thêm "o" 2 đầu vì limit bảng cũng tương đương đối thủ chặn
        if "2" in raw:
            AI_scorce = _score_str("o" + raw.translate(_T_AI) + "o")
        if "1" in raw:
            HUMAN_scorce = _score_str("o" + raw.translate(_T_HU) + "o")
        return (AI_scorce, HUMAN_scorce)

    # Đặt trạng thái của ô vào bảng
    def place(self, x, y, player):
        NUM_ROW = self.NUM_ROW
        NUM_COL = self.NUM_COL

        saved = []
        old_total = self.total
        self.board[x][y] = player

        for dir, i in ((0, y), (1, x), (2, x - y + NUM_ROW - 1), (3, x + y)):
            # Cập nhật điểm các hàng khi đặt player vào x, y
            old_scorce = self.line_scores[dir][i]
            new_scorce = self.calc_line_score(dir, i)
            self.line_scores[dir][i] = new_scorce

            saved.append((dir, i, old_scorce))
            self.total += ATT * (new_scorce[0] - old_scorce[0]) - DEF * (new_scorce[1] - old_scorce[1])

        for u, v in self.near[x][y]:
            self.near_count[u][v] += 1
        self.stack.append((x, y, saved, old_total))

    def undo(self):
        x, y, saved, old_total = self.stack.pop()
        self.board[x][y] = 0
        for dir, i, old in saved:
            self.line_scores[dir][i] = old
        self.total = old_total
        for u, v in self.near[x][y]:
            self.near_count[u][v] -= 1

    def _is_win(self, x, y, player):
        NUM_ROW, NUM_COL, board = self.NUM_ROW, self.NUM_COL, self.board

        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)): # 4 trục | - / \
            cnt = 1
            for s in (1, -1): # Mỗi trục đi 2 hướng từ ô (x, y)
                u, v = x + dx * s, y + dy * s
                while 0 <= u < NUM_COL and 0 <= v < NUM_ROW and board[u][v] == player:
                    cnt += 1
                    u += dx * s
                    v += dy * s
            if cnt >= 5:
                return True
        return False


    def gen_moves(self, player):
        """Trả về [(điểm, x, y)] đã sắp xếp: nước tốt nhất cho người đi 'player' đứng đầu."""
        NUM_ROW, NUM_COL, board, near_count = self.NUM_ROW, self.NUM_COL, self.board, self.near_count
        res = []
        for x in range(NUM_COL):
            row_board, row_near = board[x], near_count[x]
            for y in range(NUM_ROW):
                if row_board[y] == 0 and row_near[y]:
                    self.place(x, y, player)
                    if self._is_win(x, y, player):
                        score = WIN if player == AI else -WIN
                        self.undo()
                        return [(score, x, y)]       # có nước thắng ngay -> khỏi xét tiếp
                    score = self.total
                    self.undo()
                    res.append((score, x, y))
        res.sort(reverse=(player == AI))
        return res

    # ------------------------------------------------------------------ #
    # Minimax + Alpha-Beta
    # ------------------------------------------------------------------ #
    def search(self, depth, alpha, beta, player):
        if time.time() > self.deadline:
            raise TimeUp
        moves = self.gen_moves(player)
        if not moves:
            return 0                                  # bàn đầy: hòa
        best = moves[0][0]
        if abs(best) >= WIN:                          # người đi có nước thắng ngay
            return best + (depth if player == AI else -depth)   # thắng càng sớm càng tốt, thua càng chậm càng tốt
        if depth == 1:
            return best                               # lá: điểm tĩnh của nước tốt nhất
        if player == AI:
            v = -INF
            for _, x, y in moves[:self.breadth]:
                self.place(x, y, AI)
                v = max(v, self.search(depth - 1, alpha, beta, HUMAN))
                self.undo()
                alpha = max(alpha, v)
                if alpha >= beta:
                    break
            return v
        else:  
            v = INF
            for _, x, y in moves[:self.breadth]:
                self.place(x, y, HUMAN)
                v = min(v, self.search(depth - 1, alpha, beta, AI))
                self.undo()
                beta = min(beta, v)
                if alpha >= beta:
                    break
            return v

    # ------------------------------------------------------------------ #
    # Hàm gọi từ game
    # ------------------------------------------------------------------ #
    def _apply_move(self, x, y, player):
        self.place(x, y, player)
        self.stones += 1
        self.stack.clear()

    def apply_Human_move(self, x, y):
        self._apply_move(x, y, HUMAN)

    def apply_AI_move(self, x, y):
        self._apply_move(x, y, AI)

    def best_move(self, max_depth=6, time_limit= 2.5):
        """Trả về (x, y) nước đi tốt nhất của máy, hoặc None nếu bàn đầy.
        Lưu ý: hàm này CHỈ tính nước đi, sau khi đánh phải gọi apply_AI_move(x, y)."""

        NUM_ROW = self.NUM_ROW
        NUM_COL = self.NUM_COL

        # Nước đầu: đánh giữa bàn cờ
        if self.stones == 0:
            return (NUM_COL // 2, NUM_ROW // 2)

        # time.time(): mốc hiện tại, time_limit (giây)
        # --> deadline: mốc kết thúc
        self.deadline = time.time() + time_limit

        moves = self.gen_moves(AI)
        if not moves:
            return None
        if moves[0][0] >= WIN:                        # thắng ngay
            return (moves[0][1], moves[0][2])

        # Lấy số lượng ứng viên nhất định để Minimax - cắt tỉa Alpha Beta
        root = [(x, y) for _, x, y in moves[:self.root_breadth]]
        chosen_move = root[0]                         # dự phòng: nước tốt nhất theo điểm tĩnh (tránh hết giờ vẫn chưa tìm được)
        base = len(self.stack)

        for depth in range(2, max_depth + 1, 2):      # độ sâu chẵn: kết thúc bằng lượt người để AI k bị hớ
            try:
                cur_best_move, cur_val, alpha = None, -INF, -INF
                for x, y in root:
                    self.place(x, y, AI)
                    v = self.search(depth - 1, alpha, INF, HUMAN)
                    self.undo()
                    if v > cur_val:
                        cur_val, cur_best_move = v, (x, y)
                    alpha = max(alpha, v)
            except TimeUp:
                while len(self.stack) > base:         # trả bàn cờ về nguyên trạng
                    self.undo()
                break                                 # hết giờ: dùng kết quả tầng trước
            chosen_move = cur_best_move
            root.remove(chosen_move)                  # nước tốt nhất xét đầu tiên ở tầng sau
            root.insert(0, chosen_move)
            if cur_val >= WIN:                        # đã thấy đường thắng cưỡng ép
                break
        return chosen_move