import pygame

if not pygame.mixer.get_init():
    pygame.mixer.init()

volume = 0.5

bgm_on = True

GAMEPLAY_SFX = {
    "draw": pygame.mixer.Sound("sound/draw.wav"),
    "end": pygame.mixer.Sound("sound/end_game.wav")
}

UI_SFX = {
    "click": pygame.mixer.Sound("sound/click.wav")
}

def set_volume(value):
    global volume
    volume = max(0.0, min(1.0, value))
    pygame.mixer.music.set_volume(volume)
    for sound in GAMEPLAY_SFX.values():
        sound.set_volume(volume)
    for sound in UI_SFX.values():
        sound.set_volume(volume)

def UI_game(name):
    if name in UI_SFX and volume > 0:
        UI_SFX[name].play()

def Gameplay(name):
    if name in GAMEPLAY_SFX and volume > 0:
        GAMEPLAY_SFX[name].play()

def music_bg(filepath = "sound/bg_music.wav"):
    if not pygame.mixer.get_busy():
        pygame.mixer.music.load(filepath)
        set_volume(volume)
        pygame.mixer.music.play(-1)
        if not bgm_on:
            pygame.mixer.music.pause()

def bgm_toggle():
    global bgm_on
    bgm_on = not bgm_on
    if bgm_on:
        pygame.mixer.music.unpause()
    else:
        pygame.mixer.music.pause()
    return bgm_on

set_volume(volume)
