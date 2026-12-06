import os
import pygame
from pygame._sdl2.video import Window

# Làm mịn hình ảnh và chữ khi thu nhỏ cửa sổ (bỏ dòng này nếu làm game Pixel Art)
os.environ["SDL_HINT_RENDER_SCALE_QUALITY"] = "1"

pygame.init()
screen = pygame.display.set_mode((1280, 720), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("Phóng to và thu nhỏ đều giữ 16:9")

# Chặn không cho người dùng thu cửa sổ nhỏ hơn 640x360
window = Window.from_display_module()
window.minimum_size = (640, 360)

clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (0, 200, 255), (590, 310, 100, 100))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()