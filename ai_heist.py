import pygame
import sys
import json
import os
import math
from datetime import datetime
import copy 

pygame.init()
pygame.mixer.init()

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

WIDTH, HEIGHT = 800, 600
FPS = 60
SAVE_FILE = "savegame.json"
NUM_SLOTS = 5

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Data Center Heist: Укради DDR5 у Сэма Альтмана")
clock = pygame.time.Clock()

BG_COLOR = (18, 22, 33)
WALL_COLOR = (45, 55, 75)
PLAYER_COLOR = (0, 255, 170)
RAM_COLOR = (255, 215, 0)
EXIT_LOCKED = (100, 100, 100)
EXIT_OPEN = (0, 200, 255)
ROBOT_COLOR = (255, 60, 60)
LASER_COLOR = (255, 0, 128)
SAM_COLOR = (180, 100, 255)
TEXT_COLOR = (240, 240, 240)
BTN_COLOR = (35, 45, 65)
BTN_HOVER = (0, 180, 130)
BTN_DISABLED = (25, 30, 40)

font = pygame.font.SysFont("arial", 20, bold=True)
btn_font = pygame.font.SysFont("arial", 26, bold=True)
big_font = pygame.font.SysFont("arial", 40, bold=True)


def find_file(base_name, extensions):
    direct_path = resource_path(base_name)
    if os.path.exists(direct_path):
        return direct_path
    for ext in extensions:
        full_path = resource_path(base_name + ext)
        if os.path.exists(full_path):
            return full_path
    return None


def load_sprite(name, size):
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        full_path = resource_path(f"{name}{ext}")
        if os.path.exists(full_path):
            img = pygame.image.load(full_path).convert_alpha()
            return pygame.transform.scale(img, size)
    return None

def load_raw_image(base_name):
    path = find_file(base_name, [".jpg", ".jpeg", ".png", ".webp"])
    if path:
        try:
            return pygame.image.load(path).convert()
        except pygame.error as e:
            print(f"Ошибка загрузки текстуры {path}: {e}")
    return None

def load_sound(base_name, volume=0.7):
    path = find_file(base_name, [".wav", ".ogg", ".mp3"])
    if path:
        try:
            snd = pygame.mixer.Sound(path)
            snd.set_volume(volume)
            return snd
        except pygame.error as e:
            print(f"Ошибка загрузки звука {path}: {e}")
    return None


PLAYER_IMG = load_sprite("player_model", (36, 35))
ROBOT_IMG = load_sprite("robot_model", (38, 38))
SAM_IMG = load_sprite("sam_model", (38, 48))
DDR5_IMG = load_sprite("ddr5_model", (42, 22))
DDR5_ICON = load_sprite("ddr5_model", (24, 12))
SERVER_RAW = load_raw_image("server_wall")

def load_police_sprite(name, size):
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        full_path = resource_path(f"{name}{ext}")
        if os.path.exists(full_path):
            img = pygame.image.load(full_path).convert_alpha()
            bg_color = img.get_at((0, 0))
            img.set_colorkey(bg_color)
            return pygame.transform.scale(img, size)
    
POLICE_IMG = load_police_sprite("police_car_img", (54, 30))
CITY_MAP_RAW = load_raw_image("city_background")
CITY_MAP_IMG = pygame.transform.scale(CITY_MAP_RAW, (WIDTH, HEIGHT) if CITY_MAP_RAW else None)

BLUE_BG_RAW = load_raw_image("blue_bg")
BLUE_BG_IMG = pygame.transform.scale(BLUE_BG_RAW, (WIDTH, HEIGHT)) if BLUE_BG_RAW else None

RED_BG_RAW = load_raw_image("red_bg")
RED_BG_IMG = pygame.transform.scale(RED_BG_RAW, (WIDTH, HEIGHT)) if RED_BG_RAW else None

PYTHON_LOGO_IMG = load_police_sprite("python_logo", (64, 64))

SND_MENU_START = load_sound("menu_start_sound", 0.7)
SND_DDR5_TAKE = load_sound("dd5_taking_sound", 0.8)
SND_EXIT_OPEN = load_sound("exit_unlocking_sound", 0.7)
SND_DYING = load_sound("dying_sound", 0.8)
SND_LVL_WIN = load_sound("lvl_good_ending_sound", 0.8)

BONUS_RAM_IMGS = [
    load_sprite("bonus_ddr5_1", (38, 22)),
    load_sprite("bonus_ddr5_2", (38, 22)),
    load_sprite("bonus_ddr5_3", (38, 22)),
    load_sprite("bonus_ddr5_4", (38, 22))
]

music_path = find_file("0to100mix", [".mp3", ".ogg", ".wav"])
if music_path:
    try:
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.set_volume(0.35)
        pygame.mixer.music.play(-1)
    except pygame.error as e:
        print(f"Ошибка фоновой музыки: {e}")

CAT_CLOSED_IMG = load_sprite("cat_hero_1", (36, 35))
CAT_OPEN_IMG = load_sprite("cat_hero_2", (36, 35))

class Button:
    def __init__(self, x, y, w, h, text, enabled=True):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.enabled = enabled

    def draw(self, surface, mouse_pos):
        if not self.enabled:
            color = BTN_DISABLED
            txt_color = (90, 90, 90)
        elif self.rect.collidepoint(mouse_pos):
            color = BTN_HOVER
            txt_color = (10, 15, 20)
        else:
            color = BTN_COLOR
            txt_color = TEXT_COLOR

        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, (80, 100, 130), self.rect, 2, border_radius=8)
        txt_surf = btn_font.render(self.text, True, txt_color)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def is_clicked(self, event):
        return (
            self.enabled
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )

def draw_glow(surface, rect, color, pad=16):
    glow_rect = rect.inflate(pad, pad)
    glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
    pygame.draw.ellipse(glow_surf, (*color, 45), glow_surf.get_rect())
    inner_rect = glow_surf.get_rect().inflate(-pad // 2, -pad // 2)
    pygame.draw.ellipse(glow_surf, (*color, 85), inner_rect)
    surface.blit(glow_surf, glow_rect.topleft)

class Robot:
    def __init__(self, x, y, w, h, vx, vy, min_val, max_val, axis='x', is_sam=False):
        self.rect = pygame.Rect(x, y, w, h)
        self.vx = vx
        self.vy = vy
        self.min_val = min_val
        self.max_val = max_val
        self.axis = axis
        self.is_sam = is_sam

    def update(self):
        if self.axis == 'x':
            self.rect.x += self.vx
            if self.rect.x <= self.min_val or self.rect.x >= self.max_val:
                self.vx = -self.vx
        else:
            self.rect.y += self.vy
            if self.rect.y <= self.min_val or self.rect.y >= self.max_val:
                self.vy = -self.vy

    def draw(self, surface):
        t = pygame.time.get_ticks() * 0.008 + self.rect.x * 0.05
        hover_y = math.sin(t) * (2.5 if self.is_sam else 3.5)

        glow_col = (255, 100, 100) if self.is_sam else (100, 190, 255)
        draw_glow(surface, self.rect, glow_col, pad=18)

        sprite = SAM_IMG if self.is_sam else ROBOT_IMG
        if sprite:
            if not self.is_sam:
                tilt = -4 if self.vx > 0 else (4 if self.vx < 0 else math.sin(t) * 3)
                anim_sprite = pygame.transform.rotate(sprite, tilt)
            else:
                anim_sprite = sprite

            sprite_rect = anim_sprite.get_rect(center=(self.rect.centerx, int(self.rect.centery + hover_y)))
            surface.blit(anim_sprite, sprite_rect)

        else:
            color = SAM_COLOR if self.is_sam else ROBOT_COLOR
            pygame.draw.rect(surface, color, self.rect, border_radius=6)


class Laser:
    def __init__(self, x, y, w, h, on_time, off_time):
        self.rect = pygame.Rect(x, y, w, h)
        self.on_time = on_time
        self.off_time = off_time
        self.timer = 0
        self.active = True

    def update(self):
        self.timer += 1
        if self.active and self.timer >= self.on_time:
            self.active = False
            self.timer = 0
        elif not self.active and self.timer >= self.off_time:
            self.active = True
            self.timer = 0

    def draw(self, surface):
        if self.active:
            glow_rect = self.rect.inflate(8, 8)
            glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*LASER_COLOR, 75), glow_surf.get_rect(), border_radius=4)
            surface.blit(glow_surf, glow_rect.topleft)

            pygame.draw.rect(surface, LASER_COLOR, self.rect, border_radius=2)

            if self.rect.width >= self.rect.height:
                mid_rect = self.rect.inflate(0, -3)
                core_rect = self.rect.inflate(0, -6)
            else:
                mid_rect = self.rect.inflate(-3, 0)
                core_rect = self.rect.inflate(-6, 0)

            pygame.draw.rect(surface, (255, 140, 200), mid_rect, border_radius=1)
            pygame.draw.rect(surface, (255, 255, 255), core_rect)
        else:
            pygame.draw.rect(surface, (70, 20, 45), self.rect, 1)

        if self.rect.width >= self.rect.height:
            em1 = pygame.Rect(self.rect.left - 5, self.rect.centery - 8, 10, 16)
            em2 = pygame.Rect(self.rect.right - 5, self.rect.centery - 8, 10, 16)
        else:
            em1 = pygame.Rect(self.rect.centerx - 8, self.rect.top - 5, 16, 10)
            em2 = pygame.Rect(self.rect.centerx - 8, self.rect.bottom - 5, 16, 10)

        led_color = LASER_COLOR if self.active else (90, 30, 50)
        for em in (em1, em2):
            pygame.draw.rect(surface, (35, 42, 55), em, border_radius=3)
            pygame.draw.rect(surface, (110, 130, 160), em, 2, border_radius=3)
            pygame.draw.circle(surface, led_color, em.center, 3)

class PoliceCar:
    def __init__(self, x, y, w, h, vx, vy, min_val, max_val, axis='x'):
        self.rect = pygame.Rect(x, y, w, h)
        self.vx = vx
        self.vy = vy
        self.min_val = min_val
        self.max_val = max_val
        self.axis = axis

    def update(self):
        if self.axis == 'x':
            self.rect.x += self.vx
            if self.rect.x <= self.min_val or self.rect.x >= self.max_val:
                self.vx = -self.vx
        else:
            self.rect.y += self.vy
            if self.rect.y <= self.min_val or self.rect.y >= self.max_val:
                self.vy = -self.vy

    def draw(self, surface):
        blink = (pygame.time.get_ticks() // 150) % 2 == 0
        red_alpha = 95 if blink else 45
        blue_alpha = 45 if blink else 95

        glow_w, glow_h = self.rect.width + 26, self.rect.height + 26
        glow_surf = pygame.Surface((glow_w, glow_h), pygame.SRCALPHA)

        if self.axis == 'x':
            left_rect = pygame.Rect(0, 0, glow_w // 2 + 6, glow_h)
            right_rect = pygame.Rect(glow_w // 2 - 6, 0, glow_w // 2 + 6, glow_h)
            pygame.draw.ellipse(glow_surf, (255, 45, 70, red_alpha), left_rect)
            pygame.draw.ellipse(glow_surf, (45, 145, 255, blue_alpha), right_rect)
        else:
            top_rect = pygame.Rect(0, 0, glow_w, glow_h // 2 + 6)
            bot_rect = pygame.Rect(0, glow_h // 2 - 6, glow_w, glow_h // 2 + 6)
            pygame.draw.ellipse(glow_surf, (255, 45, 70, red_alpha), top_rect)
            pygame.draw.ellipse(glow_surf, (45, 145, 255, blue_alpha), bot_rect)

        glow_rect = glow_surf.get_rect(center=self.rect.center)
        surface.blit(glow_surf, glow_rect.topleft)

        rumble_y = (pygame.time.get_ticks() // 60) % 2 if self.axis == 'x' else 0
        rumble_x = (pygame.time.get_ticks() // 60) % 2 if self.axis == 'y' else 0

        if POLICE_IMG:
            if self.axis == 'x':
                sprite = pygame.transform.flip(POLICE_IMG, True, False) if self.vx < 0 else POLICE_IMG
            else:
                angle = 90 if self.vy < 0 else -90
                sprite = pygame.transform.rotate(POLICE_IMG, angle)

            sprite_rect = sprite.get_rect(center=(self.rect.centerx + rumble_x, self.rect.centery + rumble_y))
            surface.blit(sprite, sprite_rect)

            siren_col = (255, 50, 80) if blink else (50, 150, 255)
            pygame.draw.circle(surface, siren_col, sprite_rect.center, 4)
        else:
            pygame.draw.rect(surface, (25, 35, 60), self.rect, border_radius=6)

LEVELS = [
    {
        "title": "Уровень 1: Серверный зал А",
        "player_start": (50, 50),
        "ram_pos": (700, 500),
        "bonus_ram": {"rect": pygame.Rect(730, 45, 36, 20), "img_idx": 0},
        "exit_rect": pygame.Rect(40, 500, 50, 50),
        "walls": [
            pygame.Rect(0, 0, 800, 20), pygame.Rect(0, 580, 800, 20),
            pygame.Rect(0, 0, 20, 600), pygame.Rect(780, 0, 20, 600),
            pygame.Rect(150, 20, 40, 380),
            pygame.Rect(350, 200, 40, 380),
            pygame.Rect(550, 20, 40, 380),
        ],
        "robots": [
            Robot(220, 100, 32, 32, 0, 3, 50, 520, 'y'),
            Robot(430, 500, 32, 32, 0, -4, 50, 520, 'y'),
        ],
        "lasers": [
            Laser(190, 450, 160, 8, 90, 90),
            Laser(590, 450, 190, 8, 110, 70),
        ]
    },
    {
        "title": "Уровень 2: Охлаждающий контур",
        "player_start": (400, 530),
        "ram_pos": (400, 50),
        "exit_rect": pygame.Rect(710, 510, 50, 50),
        "walls": [
            pygame.Rect(0, 0, 800, 20), pygame.Rect(0, 580, 800, 20),
            pygame.Rect(0, 0, 20, 600), pygame.Rect(780, 0, 20, 600),
            pygame.Rect(20, 440, 50, 30), pygame.Rect(130, 440, 210, 30),
            pygame.Rect(460, 440, 320, 30),
            pygame.Rect(150, 280, 500, 30),
            pygame.Rect(20, 130, 320, 30), pygame.Rect(460, 130, 320, 30),
        ],
        "fake_walls": [
            pygame.Rect(70, 440, 60, 30),
        ],
        "bonus_ram": {"rect": pygame.Rect(65, 515, 36, 20), "img_idx": 1},
        "robots": [
            Robot(100, 350, 32, 32, 5, 0, 40, 720, 'x'),
            Robot(650, 200, 32, 32, -6, 0, 40, 720, 'x'),
        ],
        "lasers": [
            Laser(340, 450, 120, 8, 70, 70),
            Laser(340, 140, 120, 8, 60, 80),
            Laser(80, 160, 8, 120, 80, 80),
            Laser(710, 160, 8, 120, 80, 80),
        ]
    },
    {
        "title": "Уровень 3: Хранилище Сэма Альтмана",
        "player_start": (50, 300),
        "ram_pos": (710, 290),
        "bonus_ram": {"rect": pygame.Rect(720, 520, 36, 20), "img_idx": 2},
        "exit_rect": pygame.Rect(40, 40, 50, 50),
        "walls": [
            pygame.Rect(0, 0, 800, 20), pygame.Rect(0, 580, 800, 20),
            pygame.Rect(0, 0, 20, 600), pygame.Rect(780, 0, 20, 600),
            pygame.Rect(150, 120, 30, 140), pygame.Rect(150, 340, 30, 140),
            pygame.Rect(350, 20, 30, 200), pygame.Rect(350, 380, 30, 200),
            pygame.Rect(550, 140, 30, 320),
        ],
        "robots": [
            Robot(230, 60, 32, 32, 0, 5, 40, 520, 'y'),
            Robot(440, 500, 32, 32, 0, -5, 40, 520, 'y'),
            Robot(630, 80, 38, 38, 0, 6, 40, 510, 'y', is_sam=True),
        ],
        "lasers": [
            Laser(180, 295, 170, 8, 65, 65),
            Laser(380, 295, 170, 8, 65, 65),
            Laser(580, 140, 200, 8, 50, 70),
            Laser(580, 452, 200, 8, 50, 70),
        ]
    },
    {
        "title": "Уровень 4: Ночной побег",
        "is_city": True,
        "start_with_ram": True,
        "player_start": (168, 495),
        "ram_pos": (-100, -100),
        "bonus_ram": {"rect": pygame.Rect(135, 275, 36, 20), "img_idx": 3},
        "exit_rect": pygame.Rect(352, 55, 58, 45),
        "walls": [
            pygame.Rect(0, 0, 800, 12), pygame.Rect(0, 588, 800, 12),
            pygame.Rect(0, 0, 12, 600), pygame.Rect(788, 0, 12, 600),

            pygame.Rect(12, 12, 325, 222),

            pygame.Rect(425, 12, 363, 185),
            pygame.Rect(465, 197, 323, 22),
            pygame.Rect(510, 219, 278, 18),

            pygame.Rect(12, 305, 115, 283),
            pygame.Rect(127, 305, 18, 175),

            pygame.Rect(212, 318, 175, 165),

            pygame.Rect(418, 295, 152, 188),

            pygame.Rect(212, 515, 358, 73),

            pygame.Rect(652, 305, 136, 283),
        ],
        "robots": [
            PoliceCar(125, 260, 48, 26, 5, 0, 115, 345, 'x'),
            PoliceCar(415, 260, 48, 26, 5, 0, 405, 575, 'x'),
            PoliceCar(604, 490, 26, 48, 0, -6, 250, 520, 'y'),
        ],
        "lasers": []
    }
]

def get_slot_filename(slot_idx):
    return f"savegame_{slot_idx + 1}.json"

def save_progress(slot_idx, level_index, bonuses_set=None):
    if bonuses_set is None:
        bonuses_set = set()
    data = {
        "unlocked_level": level_index,
        "bonuses": list(bonuses_set),
        "timestamp": datetime.now().strftime("%d.%m %H:%M")
    }
    with open(get_slot_filename(slot_idx), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def load_progress(slot_idx):
    fname = get_slot_filename(slot_idx)
    if os.path.exists(fname):
        try:
            with open(fname, "r", encoding="utf-8") as f:
                data = json.load(f)
                lvl = data.get("unlocked_level", 0)
                bonuses = set(data.get("bonuses", []))
                ts = data.get("timestamp", "")
                if 0 <= lvl < len(LEVELS):
                    return {"level": lvl, "bonuses": bonuses, "timestamp": ts}
        except (json.JSONDecodeError, IOError):
            pass
    return None

def delete_progress(slot_idx):
    fname = get_slot_filename(slot_idx)
    if os.path.exists(fname):
        os.remove(fname)

def load_level(index):
    data = copy.deepcopy(LEVELS[index])
    player = pygame.Rect(data["player_start"][0], data["player_start"][1], 30, 30)
    ram = pygame.Rect(data["ram_pos"][0], data["ram_pos"][1], 36, 18)
    robots = []
    for r in data["robots"]:
        if isinstance(r, PoliceCar):
            robots.append(PoliceCar(r.rect.x, r.rect.y, r.rect.w, r.rect.h, r.vx, r.vy, r.min_val, r.max_val, r.axis))
        else:
            robots.append(Robot(r.rect.x, r.rect.y, r.rect.w, r.rect.h, r.vx, r.vy, r.min_val, r.max_val, r.axis, r.is_sam))
    lasers = [Laser(l.rect.x, l.rect.y, l.rect.w, l.rect.h, l.on_time, l.off_time) for l in data["lasers"]]
    return player, ram, data["exit_rect"], data["walls"], robots, lasers, data["title"]


def draw_centered_text(text, font_obj, color, y_offset=0):
    surf = font_obj.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
    screen.blit(surf, rect)


def draw_grid():
    screen.fill(BG_COLOR)
    for x in range(0, WIDTH, 40):
        pygame.draw.line(screen, (25, 30, 45), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, 40):
        pygame.draw.line(screen, (25, 30, 45), (0, y), (WIDTH, y))

def play_sfx(sound):
    if sound:
        sound.play()

def draw_alert_grid(alert_alpha):
    if BLUE_BG_IMG and RED_BG_IMG:
        screen.blit(BLUE_BG_IMG, (0, 0))
        if alert_alpha > 0:
            RED_BG_IMG.set_alpha(int(alert_alpha))
            screen.blit(RED_BG_IMG, (0, 0))
    else:
        t = alert_alpha / 255.0
        bg = (
            int(BG_COLOR[0] + (42 - BG_COLOR[0]) * t),
            int(BG_COLOR[1] + (12 - BG_COLOR[1]) * t),
            int(BG_COLOR[2] + (18 - BG_COLOR[2]) * t),
        )
        screen.fill(bg)

def draw_wall_with_servers(surface, wall, is_alert=False):
    border_col = (220, 50, 70) if is_alert else (60, 130, 160)
    wall_fill = (65, 25, 35) if is_alert else WALL_COLOR

    if wall.width >= 750 or wall.height >= 550:
        pygame.draw.rect(surface, wall_fill, wall)
        pygame.draw.rect(surface, border_col, wall, 2)
        return

    if SERVER_RAW:
        if wall.height >= wall.width:
            tile_w = wall.width
            tile_h = max(40, int(tile_w * 1.4))
            tile = pygame.transform.smoothscale(SERVER_RAW, (tile_w, tile_h))
            for y in range(wall.top, wall.bottom, tile_h):
                clip_h = min(tile_h, wall.bottom - y)
                surface.blit(tile, (wall.left, y), (0, 0, tile_w, clip_h))
        else:
            rotated = pygame.transform.rotate(SERVER_RAW, 90)
            tile_h = wall.height
            tile_w = max(40, int(tile_h * 1.4))
            tile = pygame.transform.smoothscale(rotated, (tile_w, tile_h))
            for x in range(wall.left, wall.right, tile_w):
                clip_w = min(tile_w, wall.right - x)
                surface.blit(tile, (x, wall.top), (0, 0, clip_w, tile_h))
        pygame.draw.rect(surface, border_col, wall, 2)
    else:
        pygame.draw.rect(surface, wall_fill, wall)
        pygame.draw.rect(surface, border_col, wall, 2)

class ChasingSam:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 34, 34)
        self.speed = 2.6
        self.pos_x = float(x)
        self.pos_y = float(y)

    def update(self, target_rect, walls):
        dx = target_rect.centerx - self.rect.centerx
        dy = target_rect.centery - self.rect.centery
        dist = (dx ** 2 + dy ** 2) ** 0.5
        if dist > 0:
            vx = (dx / dist) * self.speed
            vy = (dy / dist) * self.speed

            self.pos_x += vx
            self.rect.x = int(self.pos_x)
            for wall in walls:
                if self.rect.colliderect(wall):
                    if vx > 0:
                        self.rect.right = wall.left
                    elif vx < 0:
                        self.rect.left = wall.right
                    self.pos_x = float(self.rect.x)

            self.pos_y += vy
            self.rect.y = int(self.pos_y)
            for wall in walls:
                if self.rect.colliderect(wall):
                    if vy > 0:
                        self.rect.bottom = wall.top
                    elif vy < 0:
                        self.rect.top = wall.bottom
                    self.pos_y = float(self.rect.y)

    def draw(self, surface):
        if SAM_IMG:
            sprite_rect = SAM_IMG.get_rect(center=self.rect.center)
            surface.blit(SAM_IMG, sprite_rect)
        else:
            pygame.draw.rect(surface, SAM_COLOR, self.rect, border_radius=6)
        draw_glow(surface, self.rect, (255, 100, 100), pad=20)
        if SAM_IMG:
            sprite_rect = SAM_IMG.get_rect(center=self.rect.center)
            surface.blit(SAM_IMG, sprite_rect)
        else:
            pygame.draw.rect(surface, SAM_COLOR, self.rect, border_radius=6)

def draw_pulsing_exit(surface, exit_rect, has_ram):
    if has_ram:
        pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2

        expand = int(6 + pulse * 12)
        glow_rect = exit_rect.inflate(expand, expand)
        glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
        alpha = int(50 + pulse * 90)
        pygame.draw.rect(glow_surf, (*EXIT_OPEN, alpha), glow_surf.get_rect(), border_radius=10)
        surface.blit(glow_surf, glow_rect.topleft)

        r = int(0 + pulse * 100)
        g = int(190 + pulse * 65)
        b = 255
        pygame.draw.rect(surface, (r, g, b), exit_rect, border_radius=5)
        pygame.draw.rect(surface, (220, 250, 255), exit_rect, 2, border_radius=5)
    else:
        pygame.draw.rect(surface, EXIT_LOCKED, exit_rect, border_radius=4)
        pygame.draw.rect(surface, (140, 140, 140), exit_rect, 1, border_radius=4)

    exit_label = font.render("EXIT", True, (10, 15, 20) if has_ram else (40, 40, 40))
    label_rect = exit_label.get_rect(center=exit_rect.center)
    surface.blit(exit_label, label_rect)

class MenuClawd:
    def __init__(self, x, y, vx, scale=1.0):
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.phase = x * 0.1  
        if PLAYER_IMG:
            w = int(PLAYER_IMG.get_width() * scale)
            h = int(PLAYER_IMG.get_height() * scale)
            self.sprite = pygame.transform.smoothscale(PLAYER_IMG, (w, h))
        else:
            self.sprite = None

    def update(self):
        self.x += self.vx
        if self.x < 40:
            self.x = 40
            self.vx = abs(self.vx)
        elif self.x > WIDTH - 90:
            self.x = WIDTH - 90
            self.vx = -abs(self.vx)
    
    def draw(self, surface):
        t = pygame.time.get_ticks() * 0.015 + self.phase
        bob_y = abs(math.sin(t)) * 5
        wobble_angle = math.sin(t) * 7 
        draw_y = int(self.y - bob_y)

        if self.sprite:
            img = pygame.transform.flip(self.sprite, True, False) if self.vx < 0 else self.sprite
            anim_img = pygame.transform.rotate(img, wobble_angle)
            sprite_rect = anim_img.get_rect(center=(int(self.x + self.sprite.get_width() // 2), draw_y + self.sprite.get_height() // 2))
            draw_glow(surface, sprite_rect, (255, 175, 90), pad=18)
            surface.blit(anim_img, sprite_rect.topleft)
        else:
            fallback_rect = pygame.Rect(int(self.x), draw_y, 36, 30)
            draw_glow(surface, fallback_rect, (255, 175, 90), pad=18)
            pygame.draw.rect(surface, PLAYER_COLOR, fallback_rect, border_radius=5)

def draw_city_road(surface):
    if CITY_MAP_IMG:
        surface.blit(CITY_MAP_IMG, (0, 0))
    else:
        surface.fill((28, 30, 36))

def draw_city_building(surface, wall):
    if CITY_MAP_IMG:
        return
    if wall.width >= 750 or wall.height >= 550:
        pygame.draw.rect(surface, (45, 48, 55), wall)
        return
    pygame.draw.rect(surface, (50, 55, 68), wall, border_radius=6)

def start_level_state(lvl_idx):
    player, ram, exit_rect, walls, robots, lasers, title = load_level(lvl_idx)
    lvl_data = LEVELS[lvl_idx]
    is_city = lvl_data.get("is_city", False)
    has_ram = lvl_data.get("start_with_ram", False)
    chasing_sam = None
    return player, ram, exit_rect, walls, robots, lasers, title, is_city, has_ram, chasing_sam

def draw_secret_chip(surface, rect):
    pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2
    draw_glow(surface, rect, (200, 100, 255), pad=int(14 + pulse * 14))
    cx, cy = rect.center
    r = 10 + int(pulse * 2)
    points = [(cx, cy - r), (cx + r, cy),(cx, cy + r), (cx - r, cy)]
    pygame.draw.polygon(surface, (220, 130, 255), points)
    pygame.draw.polygon(surface, (255, 255, 255), points, 2)

def trigger_game_over(current_state):
    if current_state == 'PLAYING':
        play_sfx(SND_DYING)
    return "GAME_OVER", 0

def main():
    game_state = "MENU"
    current_slot = 0
    current_level = 0
    player, ram, exit_rect, walls, robots, lasers, title, is_city, has_ram, chasing_sam = start_level_state(0)
    player_speed = 4
    save_notification_timer = 0
    alert_alpha = 0
    city_alpha = 0
    player_facing_left = False
    jump_start_time = 0
    collected_bonuses = set()
    powerup_start_time = 0
    cat_skin_unlocked = False
    secret_skin_timer = 0
    python_logo_rect = pygame.Rect(WIDTH - 84, 20, 64, 64)

    btn_play = Button(WIDTH // 2 - 140, 250, 280, 55, "НОВАЯ ИГРА")
    btn_continue = Button(WIDTH // 2 - 140, 325, 280, 55, "ЗАГРУЗИТЬ")
    btn_exit = Button(WIDTH // 2 - 140, 400, 280, 55, "ВЫХОД")

    slot_buttons = [Button(WIDTH // 2 - 260, 165 + i * 65, 460, 52, f"Слот {i + 1}") for i in range(NUM_SLOTS)]
    del_buttons = [Button(WIDTH // 2 + 210, 165 + i * 65, 50, 52, "X") for i in range(NUM_SLOTS)]
    btn_back = Button(WIDTH // 2 - 110, 505, 220, 48, "НАЗАД")

    menu_clawds = [
        MenuClawd(100, 485, 1.8, scale=1.1),
        MenuClawd(620, 490, -2.2, scale=0.95),
        MenuClawd(320, 505, 1.4, scale=0.85),
        MenuClawd(500, 180, -1.5, scale=0.9),
    ]

    while True:
        clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()

        all_slots = [load_progress(i) for i in range(NUM_SLOTS)]
        btn_continue.enabled = any(s is not None for s in all_slots)

        for i in range(NUM_SLOTS):
            s_data = all_slots[i]
            if s_data:
                lvl_num = s_data["level"] + 1
                b_cnt = len(s_data["bonuses"])
                ts = s_data["timestamp"]
                slot_buttons[i].text = f"Слот {i + 1}: Ур.{lvl_num} | ОЗУ:{b_cnt}/4 ({ts})"
                del_buttons[i].enabled = True
            else:
                slot_buttons[i].text = f"Слот {i + 1}: [ ПУСТО ]"
                del_buttons[i].enabled = False

            if game_state == "SLOTS_LOAD":
                slot_buttons[i].enabled = s_data is not None
            else:
                slot_buttons[i].enabled = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if game_state == "MENU":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if python_logo_rect.collidepoint(event.pos):
                        cat_skin_unlocked = not cat_skin_unlocked
                        secret_skin_timer = 180
                        play_sfx(SND_DDR5_TAKE)

                if btn_play.is_clicked(event):
                    game_state = "SLOTS_NEW"
                elif btn_continue.is_clicked(event):
                    game_state = "SLOTS_LOAD"
                elif btn_exit.is_clicked(event):
                    pygame.quit()
                    sys.exit()

            elif game_state in ("SLOTS_NEW", "SLOTS_LOAD"):
                if btn_back.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    game_state = "MENU"

                for i in range(NUM_SLOTS):
                    if del_buttons[i].is_clicked(event):
                        delete_progress(i)
                    elif slot_buttons[i].is_clicked(event):
                        play_sfx(SND_MENU_START)
                        current_slot = i
                        if game_state == "SLOTS_NEW":
                            current_level = 0
                            collected_bonuses.clear()
                            save_progress(current_slot, current_level, collected_bonuses)
                        else:
                            s_data = all_slots[i]
                            current_level = s_data["level"]
                            collected_bonuses = set(s_data["bonuses"])

                        player, ram, exit_rect, walls, robots, lasers, title, is_city, has_ram, chasing_sam = start_level_state(current_level)
                        jump_start_time = 0
                        game_state = "PLAYING"

            elif game_state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        game_state = "MENU"
                    elif event.key == pygame.K_F5:
                        save_progress(current_slot, current_level, collected_bonuses)
                        save_notification_timer = 120
                    elif event.key == pygame.K_SPACE and jump_start_time == 0:
                        jump_start_time = pygame.time.get_ticks()

            elif game_state in ("GAME_OVER", "VICTORY"):
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        play_sfx(SND_MENU_START)
                        if game_state == "VICTORY":
                            current_level = 0
                            collected_bonuses.clear()
                            save_progress(current_slot, 0, collected_bonuses)
                        player, ram, exit_rect, walls, robots, lasers, title, is_city, has_ram, chasing_sam = start_level_state(current_level)
                        jump_start_time = 0
                        game_state = "PLAYING"
                    elif event.key == pygame.K_ESCAPE:
                        game_state = "MENU"

        if game_state in ("MENU", "SLOTS_NEW", "SLOTS_LOAD"):
            alert_alpha = 0
            city_alpha = 0
            draw_alert_grid(0)

            for clawd in menu_clawds:
                clawd.update()
                clawd.draw(screen)

            if PYTHON_LOGO_IMG:
                screen.blit(PYTHON_LOGO_IMG, (WIDTH - 84, 20))
            if secret_skin_timer > 0:
                secret_skin_timer -= 1
                if cat_skin_unlocked:
                    skin_msg = "УСТАНОВЛЕН СЕКРЕТНЫЙ СКИН"
                    skin_col = (120, 255, 210)
                else:
                    skin_msg = "УСТАНОВЛЕН БАЗОВЫЙ СКИН"
                    skin_col = PLAYER_COLOR
                draw_centered_text(skin_msg, font, skin_col, -70)

            if game_state == "MENU":
                draw_centered_text("AI DATA CENTER HEIST", big_font, PLAYER_COLOR, -160)
                draw_centered_text("Укради DDR5 у Сэма Альтмана", font, RAM_COLOR, -110)

                btn_play.draw(screen, mouse_pos)
                btn_continue.draw(screen, mouse_pos)
                btn_exit.draw(screen, mouse_pos)

                draw_centered_text("Управление: Стрелки / WASD | Прыжок: SPACE | Сохранение: F5", font, (130, 145, 170), 210)
            else:
                header = "ВЫБЕРИТЕ СЛОТ ДЛЯ НОВОЙ ИГРЫ" if game_state == "SLOTS_NEW" else "ВЫБЕРИТЕ СОХРАНЕНИЕ ДЛЯ ЗАГРУЗКИ"
                draw_centered_text(header, font, RAM_COLOR, -185)
                for i in range(NUM_SLOTS):
                    slot_buttons[i].draw(screen, mouse_pos)
                    del_buttons[i].draw(screen, mouse_pos)
                btn_back.draw(screen, mouse_pos)

        elif game_state in ("PLAYING", "GAME_OVER", "VICTORY"):
            dx, dy = 0, 0
            if game_state == "PLAYING":
                inner_walls = walls[:4]
                over_inner_wall = any(player.colliderect(w) for w in inner_walls)
                is_jumping = (jump_start_time > 0) or over_inner_wall
                
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                    dx = -player_speed
                    player_facing_left = True
                if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                    dx = player_speed
                    player_facing_left = False
                if keys[pygame.K_UP] or keys[pygame.K_w]:
                    dy = -player_speed
                if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                    dy = player_speed

                active_walls = walls[:4] if is_jumping else walls

                player.x += dx
                for wall in active_walls:
                    if player.colliderect(wall):
                        if dx > 0:
                            player.right = wall.left
                        elif dx < 0:
                            player.left = wall.right

                player.y += dy
                for wall in active_walls:
                    if player.colliderect(wall):
                        if dy > 0:
                            player.bottom = wall.top
                        elif dy < 0:
                            player.top = wall.bottom

                if not has_ram or is_city:
                    for robot in robots:
                        robot.update()
                        if not is_jumping and player.colliderect(robot.rect):
                            game_state, jump_start_time = trigger_game_over(game_state)

                if has_ram and chasing_sam:
                    chasing_sam.update(player, walls)
                    if not is_jumping and player.colliderect(chasing_sam.rect):
                        game_state, jump_start_time = trigger_game_over(game_state)

                for laser in lasers:
                    laser.update()
                    if not is_jumping and laser.active and player.colliderect(laser.rect):
                        game_state, jump_start_time = trigger_game_over(game_state)

                bonus_data = LEVELS[current_level].get("bonus_ram")
                if bonus_data and current_level not in collected_bonuses:
                    if player.colliderect(bonus_data["rect"]):
                        collected_bonuses.add(current_level)
                        powerup_start_time = pygame.time.get_ticks()
                        play_sfx(SND_DDR5_TAKE)

                if not has_ram and player.colliderect(ram):
                    has_ram = True
                    powerup_start_time = pygame.time.get_ticks()
                    play_sfx(SND_DDR5_TAKE)
                    play_sfx(SND_EXIT_OPEN)

                    sam_spawn = LEVELS[current_level]["player_start"]
                    for r in robots:
                        if getattr(r, "is_sam", False):
                            sam_spawn = (r.rect.x, r.rect.y)
                            break
                    robots.clear()
                    chasing_sam = ChasingSam(sam_spawn[0], sam_spawn[1])

                if has_ram and player.colliderect(exit_rect):
                    play_sfx(SND_LVL_WIN)
                    current_level += 1
                    if current_level >= len(LEVELS):
                        save_progress(current_slot, 0, set())
                        game_state = "VICTORY"
                    else:
                        save_progress(current_slot, current_level, collected_bonuses)
                        save_notification_timer = 120
                        player, ram, exit_rect, walls, robots, lasers, title, is_city, has_ram, chasing_sam = start_level_state(current_level)

            if is_city:
                draw_alert_grid(255)
                if CITY_MAP_IMG:
                    if city_alpha < 255:
                        city_alpha = min(255, city_alpha + 10)
                    CITY_MAP_IMG.set_alpha(int(city_alpha))
                    screen.blit(CITY_MAP_IMG, (0, 0))
            else:
                city_alpha = 0
                target_alpha = 255 if has_ram else 0
                if alert_alpha < target_alpha:
                    alert_alpha = min(255, alert_alpha + 12)
                elif alert_alpha > target_alpha:
                    alert_alpha = max(0, alert_alpha - 12)
                draw_alert_grid(alert_alpha)

            draw_pulsing_exit(screen, exit_rect, has_ram)

            for wall in walls:
                if is_city:
                    draw_city_building(screen, wall)
                else:
                    draw_wall_with_servers(screen, wall, has_ram)

            if current_level < len(LEVELS):    
                for f_wall in LEVELS[current_level].get("fake_walls", []):
                    draw_wall_with_servers(screen, f_wall, has_ram)
                    
                bonus_data = LEVELS[current_level].get("bonus_ram")
                if bonus_data and current_level not in collected_bonuses:
                    b_rect = bonus_data["rect"]
                    pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2
                    draw_glow(screen, b_rect, (100, 255, 210), pad=int(14 + pulse * 12))
                    b_img = BONUS_RAM_IMGS[bonus_data["img_idx"]]
                    if b_img:
                        screen.blit(b_img, b_img.get_rect(center=b_rect.center))
                    else:
                        pygame.draw.rect(screen, (100, 255, 210), b_rect, border_radius=3)

            if not has_ram:
                pulse = (math.sin(pygame.time.get_ticks() * 0.007) + 1) / 2
                pad_size = int(14 + pulse * 16)
                bob_y = math.sin(pygame.time.get_ticks() * 0.005) * 3
                draw_glow(screen, ram, (255, 235, 100), pad=pad_size)
                if DDR5_IMG:
                    ram_rect = DDR5_IMG.get_rect(center=(ram.centerx, int(ram.centery + bob_y)))
                    screen.blit(DDR5_IMG, ram_rect)
                else:
                    pygame.draw.rect(screen, RAM_COLOR, ram, border_radius=3)

            for laser in lasers:
                laser.draw(screen)

            if not has_ram or is_city:
                for robot in robots:
                    robot.draw(screen)
            if has_ram and chasing_sam:
                chasing_sam.draw(screen)
            
            jump_y = 0.0
            jump_progress = 0.0
            jump_height_factor = 0.0
            if jump_start_time > 0:
                elapsed = pygame.time.get_ticks() - jump_start_time
                jump_duration = 3000
                if elapsed < jump_duration:
                    jump_progress = elapsed / jump_duration
                    jump_height_factor = math.sin(jump_progress * math.pi) ** 2
                    jump_y = -jump_height_factor * 100
                else:
                    if any(player.colliderect(w) for w in walls[4:]):
                        jump_progress = 0.85
                        jump_height_factor = 0.25
                        jump_y = -25.0
                    else:
                        jump_start_time = 0

            powerup_scale = 1.0
            if powerup_start_time > 0:
                p_elapsed = pygame.time.get_ticks() - powerup_start_time
                p_duration = 2200
                if p_elapsed < p_duration:
                    p_prog = p_elapsed / p_duration
                    damping = 1.0 - p_prog
                    powerup_scale = 1.0 + abs(math.sin(p_prog * math.pi * 3)) * 0.35 * damping
                else:
                    powerup_start_time = 0

            glow_pad = int((18 +  (powerup_scale - 1.0) * 28) - jump_height_factor * 14)
            draw_glow(screen, player, (255, 175, 90), pad=glow_pad)

            if PLAYER_IMG or CAT_CLOSED_IMG:
                step_bob = 0
                is_moving = (game_state == "PLAYING" and (dx != 0 or dy != 0))
                is_in_air = (jump_start_time > 0)

                if cat_skin_unlocked and CAT_CLOSED_IMG:
                    if is_in_air:
                        mouth_open = ((pygame.time.get_ticks() // 110) % 2 == 0)
                        base_sprite = CAT_OPEN_IMG if (mouth_open and CAT_OPEN_IMG) else CAT_CLOSED_IMG
                    elif is_moving:
                        mouth_open = ((pygame.time.get_ticks() // 130) % 2 == 0)
                        base_sprite = CAT_OPEN_IMG if (mouth_open and CAT_OPEN_IMG) else CAT_CLOSED_IMG
                    else:
                        base_sprite = CAT_CLOSED_IMG
                else:
                    base_sprite = PLAYER_IMG

                p_sprite = pygame.transform.flip(base_sprite, True, False) if player_facing_left else base_sprite

                total_scale = (1.0 + jump_height_factor * 0.35) * powerup_scale
                if total_scale != 1.0:
                    new_w = int(p_sprite.get_width() * total_scale)
                    new_h = int(p_sprite.get_height() * total_scale)
                    p_sprite = pygame.transform.scale(p_sprite, (new_w, new_h))

                if is_in_air:
                    tilt = math.sin(jump_progress * math.pi) * (-15 if not player_facing_left else 15)
                    p_sprite = pygame.transform.rotate(p_sprite, tilt)
                    step_bob = jump_y
                elif is_moving:
                    step_t = pygame.time.get_ticks() * 0.022
                    step_angle = math.sin(step_t) * 8
                    step_bob = -abs(math.sin(step_t)) * 3
                    p_sprite = pygame.transform.rotate(p_sprite, step_angle)

                p_rect = p_sprite.get_rect(center=(player.centerx, int(player.centery + step_bob)))
                screen.blit(p_sprite, p_rect)
            else:
                pygame.draw.rect(screen, PLAYER_COLOR, player, border_radius=5)

        if has_ram:
            scale = 1.0 + jump_height_factor * 0.35
            ram_offset_y = int(jump_y - jump_height_factor * 6)
            if DDR5_ICON:
                rw = int(DDR5_ICON.get_width() * scale)
                rh = int(DDR5_ICON.get_height() * scale)
                scaled_ram = pygame.transform.scale(DDR5_ICON, (rw, rh))
                ram_pos = scaled_ram.get_rect(center=(player.centerx, player.top - 6 + ram_offset_y))
                screen.blit(scaled_ram, ram_pos)
            else:
                pygame.draw.rect(screen, RAM_COLOR, (player.x + 6, player.y - 8 + ram_offset_y, 16, 8))

            if is_city:
                status_text = "УХОДИ ОТ ПОЛИЦИИ К УБЕЖИЩУ!"
                status_color = (120, 200, 255)
            elif has_ram:
                status_text = "ТРЕВОГА! СЭМ АЛЬТМАН!"
                status_color = (255, 90, 90)
            else:
                status_text = "ЗАБЕРИ ПЛАШКУ DDR5"
                status_color = TEXT_COLOR

            hud = font.render(f"{title}  |  {status_text}", True, status_color)
            hud_bg = pygame.Surface((hud.get_width() + 20, hud.get_height() + 10), pygame.SRCALPHA)
            hud_bg.fill((15, 18, 25, 190))
            screen.blit(hud_bg, (15, 20))
            screen.blit(hud, (25, 25))

            hint = font.render(f"[F5] Сохранить (Слот {current_slot + 1})   [ESC] Меню", True, (180, 140, 150) if has_ram else (140, 155, 180))
            screen.blit(hint, (25, 552))

            bonus_hud = font.render(f"БОНУС DDR5: {len(collected_bonuses)}/4", True, (120, 255, 210))
            screen.blit(bonus_hud, (WIDTH - 210, 552))

            if save_notification_timer > 0:
                save_notification_timer -= 1
                save_msg = font.render(f"Слот {current_slot + 1} сохранён!", True, PLAYER_COLOR)
                screen.blit(save_msg, (WIDTH - 410, 552))

        if game_state == "GAME_OVER":
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 185))
            screen.blit(overlay, (0, 0))
            if is_city:
                fail_msg = "ВАС ЗАДЕРЖАЛА ПОЛИЦИЯ ГОРОДА!"
            elif has_ram:
                fail_msg = "ВАС ПОЙМАЛ СЭМ АЛЬТМАН!"
            else:
                fail_msg = "ВАС ПОЙМАЛА ОХРАНА OPEN AI!"
            draw_centered_text(fail_msg, big_font, ROBOT_COLOR, -40)
            draw_centered_text("[R] Попробовать снова   |   [ESC] В главное меню", font, TEXT_COLOR, 25)

        elif game_state == "VICTORY":
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 185))
            screen.blit(overlay, (0, 0))
            draw_centered_text("ПОБЕГ УДАЛСЯ!", big_font, PLAYER_COLOR, -45)
            draw_centered_text(f"Собрано бонусных модулей DDR5: {len(collected_bonuses)} из 4", font, (120, 255, 210), 5)
            draw_centered_text("[R] Начать заново   |   [ESC] В главное меню", font, TEXT_COLOR, 45)

        pygame.display.flip()

if __name__ == "__main__":
    main()