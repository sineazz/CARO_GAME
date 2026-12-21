import os   
import sys   
import pygame 
import audio

WIDTH, HEIGHT = 1280, 720    
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TARGET_FOLDER = os.path.join(BASE_DIR, "savegame")

# Bảng màu pastel tối giản (định dạng RGB)
BG_COLOR = (255, 194, 203)      # Màu hồng pastel nền toàn màn hình
PANEL_COLOR = (255, 246, 248)   # Màu kem hồng nhạt cho khung danh sách
BORDER_COLOR = (232, 148, 168)  # Màu hồng dâu dịu cho viền khung và nút
ITEM_SELECTED = (255, 173, 191) # Màu hồng đậm hơn đánh dấu file đang được chọn
TEXT_COLOR = (92, 54, 70)       # Màu nâu tím đậm cho chữ dễ đọc
BTN_CONTINUE = (228, 95, 128)   # Màu nền nút "Tiếp tục"
BTN_BACK = (255, 236, 241)      # Màu nền nút "Quay lại"


class FileListView: 
    def __init__(self, folder_path, rect, font):
        self.folder_path = folder_path    # Lưu đường dẫn thư mục chứa file
        self.rect = pygame.Rect(rect)     # Khung chữ nhật xác định vị trí & kích thước danh sách
        self.font = font                  # Phông chữ dùng để hiển thị tên file
        self.item_height = 50             # Chiều cao mỗi dòng file (50 pixel)
        self.scroll_offset = 0            # Vị trí cuộn dọc hiện tại (ban đầu = 0)
        self.selected_index = -1          # Vị trí file đang được chọn (-1 là chưa chọn file nào)
        self.files = self.load_files()    # Đọc danh sách file từ thư mục ngay khi khởi tạo

    def load_files(self):  # Hàm lấy danh sách tên các file trong thư mục
        # print(self.folder_path)
        if not os.path.exists(self.folder_path):  # Nếu thư mục không tồn tại
            return []                             # Trả về danh sách rỗng
        # Lọc lấy các mục là file (bỏ qua thư mục con)
        files = [f for f in os.listdir(self.folder_path) if os.path.isfile(os.path.join(self.folder_path, f))]
        # print(files)
        return sorted(files, key=str.lower)  # Sắp xếp tên file theo thứ tự A-Z (không phân biệt hoa/thường)

    def get_selected_path(self):  # Hàm lấy đường dẫn đầy đủ của file đang chọn
        if 0 <= self.selected_index < len(self.files): 
            return os.path.join(self.folder_path, self.files[self.selected_index]) 
        return None 

    def handle_event(self, event): 
        if not self.files:  # Nếu danh sách trống thì không cần xử lý gì
            return

        if event.type == pygame.MOUSEWHEEL and self.rect.collidepoint(pygame.mouse.get_pos()):
            max_scroll = max(0, len(self.files) * self.item_height - self.rect.height)  # Giới hạn cuộn tối đa
            self.scroll_offset = max(0, min(self.scroll_offset - event.y * 35, max_scroll))  # Cập nhật vị trí cuộn trong giới hạn

        # Click chuột trái bên trong khung để chọn dòng file tương ứng
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            idx = (event.pos[1] - self.rect.y + self.scroll_offset) // self.item_height  # Tính chỉ số dòng được click
            if 0 <= idx < len(self.files):  # Nếu click trúng một dòng file hợp lệ
                audio.UI_game("click")
                self.selected_index = idx   # Lưu lại chỉ số dòng đang chọn

    def draw(self, surface):  # Hàm vẽ khung danh sách và các tên file lên màn hình
        pygame.draw.rect(surface, PANEL_COLOR, self.rect, border_radius=12)  # Vẽ nền khung danh sách bo góc

        if not self.files:  # Nếu thư mục chưa có file nào
            empty = self.font.render("Chưa có chơi game lần nào.", True, TEXT_COLOR)  # Tạo chữ thông báo trống
            surface.blit(empty, empty.get_rect(center=self.rect.center))  # Vẽ thông báo căn giữa khung
            pygame.draw.rect(surface, BORDER_COLOR, self.rect, width=2, border_radius=12)  # Vẽ viền khung
            return

        surface.set_clip(self.rect)  # Giới hạn vùng vẽ gọn trong khung (cắt phần chữ tràn ra ngoài khi cuộn)
        for i, filename in enumerate(self.files):  # Duyệt qua từng file trong danh sách
            y = self.rect.y + i * self.item_height - self.scroll_offset  # Tính tọa độ Y thực tế của dòng trên màn hình
            item_rect = pygame.Rect(self.rect.x + 10, y + 4, self.rect.width - 20, self.item_height - 8)  # Khung chữ nhật của dòng

            if i == self.selected_index:  # Nếu dòng này đang được người dùng chọn
                pygame.draw.rect(surface, ITEM_SELECTED, item_rect, border_radius=8)  # Tô màu hồng đậm làm nổi bật

            text = self.font.render(filename, True, TEXT_COLOR)  # Tạo bề mặt chữ từ tên file
            # Vẽ tên file lên dòng (căn lề trái 16px và căn giữa theo chiều dọc)
            surface.blit(text, (item_rect.x + 16, item_rect.y + (item_rect.height - text.get_height()) // 2))

        surface.set_clip(None)  # Gỡ bỏ giới hạn vùng vẽ
        pygame.draw.rect(surface, BORDER_COLOR, self.rect, width=2, border_radius=12)  # Vẽ viền bao quanh khung danh sách


class GameHistory:  
    def __init__(self, folder_path=TARGET_FOLDER, width=WIDTH, height=HEIGHT):
        self.width = width    # Chiều rộng màn hình
        self.height = height  # Chiều cao màn hình
        self.title_font = pygame.font.SysFont("segoe ui, arial, tahoma", 40, bold=True)  # Phông chữ tiêu đề lớn in đậm
        self.font = pygame.font.SysFont("segoe ui, arial, tahoma", 21, bold = True)                   # Phông chữ thường cho danh sách & nút

        panel_w, panel_h = 840, 460          # Kích thước khung danh sách (rộng 840, cao 460)
        panel_x = (width - panel_w) // 2     # Tọa độ X để khung nằm chính giữa màn hình
        panel_y = 115                        # Tọa độ Y cách mép trên 115px

        # Khởi tạo thành phần danh sách file nằm bên trong GameHistory
        self.file_list = FileListView(folder_path, (panel_x, panel_y, panel_w, panel_h), self.font)

        btn_y = panel_y + panel_h + 30  # Tọa độ Y của hàng nút bấm (cách đáy khung danh sách 30px)
        self.back_btn = pygame.Rect(panel_x, btn_y, 170, 52)                      # Nút "Quay lại" căn thẳng mép trái khung
        self.continue_btn = pygame.Rect(panel_x + panel_w - 190, btn_y, 190, 52)  # Nút "Tiếp tục" căn thẳng mép phải khung

    def reload(self):  # Hàm làm mới danh sách file (gọi khi mở lại màn hình này từ Menu)
        self.file_list.files = self.file_list.load_files()  # Đọc lại danh sách file mới nhất
        self.file_list.selected_index = -1                  # Đặt lại trạng thái chưa chọn file
        self.file_list.scroll_offset = 0                    # Đưa thanh cuộn về đầu danh sách

    def handle_event(self, event): 
        self.file_list.handle_event(event)  

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  
            if self.continue_btn.collidepoint(event.pos):  
                chosen = self.file_list.get_selected_path() 
                if chosen:  
                    audio.UI_game("click")                               
                    return ("GAME", chosen)               
            elif self.back_btn.collidepoint(event.pos):  
                audio.UI_game("click")  
                return ("START", None)        

        return ("HISTORY", None)  

    def draw(self, surface): 
        surface.fill(BG_COLOR) 

        # Vẽ tiêu đề "CONTINUE" căn giữa phía trên
        title = self.title_font.render("CONTINUE", True, TEXT_COLOR)
        surface.blit(title, title.get_rect(centerx=self.width // 2, y=42))

        # Vẽ khung danh sách file save
        self.file_list.draw(surface)

        # Vẽ nút "Quay lại" (nền kem hồng + viền)
        color_back = (230, 126, 34) if self.back_btn.collidepoint(pygame.mouse.get_pos()) else (243, 156, 18)
        pygame.draw.rect(surface, color_back, self.back_btn, border_radius=8)
        pygame.draw.rect(surface, BORDER_COLOR, self.back_btn, width=2, border_radius=8)
        back_txt = self.font.render("Back", True, (255,255,255))
        surface.blit(back_txt, back_txt.get_rect(center=self.back_btn.center))

        # Vẽ nút "Tiếp tục" (nền hồng dâu + chữ trắng)
        color_continue = (39, 174, 96) if self.continue_btn.collidepoint(pygame.mouse.get_pos()) else (46, 204, 113)
        pygame.draw.rect(surface, color_continue, self.continue_btn, border_radius=8)
        cont_txt = self.font.render("Continue", True, (255, 255, 255))
        surface.blit(cont_txt, cont_txt.get_rect(center=self.continue_btn.center))


def main(): 
    pygame.init()                               
    screen = pygame.display.set_mode((WIDTH, HEIGHT))  
    clock = pygame.time.Clock()                           
    game_history = GameHistory()                        

    while True:  
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit()

            result, chosen = game_history.handle_event(event)    
            # if result == "GAME":
            #     print(chosen)

        game_history.draw(screen)  
        pygame.display.flip()     
        clock.tick(60)          


if __name__ == "__main__": 
    main()
