import os
import pygame
import random
import math
import cv2

pygame.init()

# ===== 窗口 / 棋盘（向上加高，顶部留 HUD 区）=====
BOARD_WIDTH = 400
BOARD_HEIGHT = 400
EXTRA_PANEL_W = 300
HUD_HEIGHT = 60
SCREEN_WIDTH = 700 + EXTRA_PANEL_W
SCREEN_HEIGHT = 400 + HUD_HEIGHT

GRID_SIZE = 8
TILE_SIZE = 42
MARGIN = 4

# ===== BOSS 配置（难度下调）=====
BOSS_W = 80
BOSS_H = 80
BOSS_AREA_LEFT = 430
BOSS_AREA_RIGHT = 620
BOSS_AREA_TOP = HUD_HEIGHT + 80
BOSS_AREA_BOTTOM = HUD_HEIGHT + 300
BOSS_SPEED = 55.0          # 原 90，明显放慢

HP_BAR_W = 90
HP_BAR_H = 10
HP_MAX = 100

PHASE2_HP = 66
PHASE3_HP = 33
BLOCKER_SPAWN_INTERVAL = 6.0   # 原 4，障碍出得更慢
BLOCKER_HITS_TO_BREAK = 3

BULLET_SPEED = 7
BULLET_RADIUS = 6
TRAIL_LENGTH = 5
BULLET_DAMAGE = 3              # 原 2，命中扣 3 血

# ===== 倒计时 =====
COUNTDOWN_SECONDS = 60

# ===== 颜色 =====
COLOR_BG = (15, 15, 25)
COLOR_PANEL = (50, 50, 55)
COLOR_GRID_BG = (40, 40, 60)
COLOR_HIGHLIGHT = (255, 215, 0)
COLOR_DIVIDER = (255, 255, 255)
COLOR_BOSS = (120, 15, 15)
COLOR_BOSS_FLASH = (255, 255, 255)
COLOR_HP_BG = (40, 40, 40)
COLOR_HP_GREEN = (30, 180, 50)
COLOR_HP_YELLOW = (230, 180, 30)
COLOR_HP_RED = (200, 40, 40)
COLOR_BLOCKER = (90, 90, 100)
COLOR_BLOCKER_FLASH = (230, 230, 230)
COLOR_BTN = (80, 130, 200)
COLOR_BTN_HOVER = (110, 160, 230)
COLOR_HUD = (30, 30, 45)

BULLET_COLORS = [
    (255, 60, 60),
    (255, 220, 40),
    (70, 200, 90),
    (40, 80, 220)
]

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Match-3")

BASE_DIR = os.path.dirname(__file__)
PIC_FOLDER = os.path.join(BASE_DIR, "..", "pic")

img_list = []
for i in range(4):
    img_path = os.path.join(PIC_FOLDER, f"{i}.png")
    raw_img = pygame.image.load(img_path).convert_alpha()
    scaled_img = pygame.transform.scale(raw_img, (TILE_SIZE, TILE_SIZE))
    img_list.append(scaled_img)

boss_img = None
try:
    boss_path = os.path.join(PIC_FOLDER, "4.png")
    boss_raw = pygame.image.load(boss_path).convert_alpha()
    boss_img = pygame.transform.scale(boss_raw, (BOSS_W, BOSS_H))
except Exception as e:
    print("Boss image load failed:", e)

VIDEO_PATH = r"D:\vs code\备份for_new_python\v1\new_python\video\1.mp4"


class Bullet:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.trail = []
        self.alive = True

    def update(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > TRAIL_LENGTH:
            self.trail.pop(0)
        self.x += BULLET_SPEED
        if self.x > SCREEN_WIDTH:
            self.alive = False

    def draw(self, surf):
        count = len(self.trail)
        for i, (px, py) in enumerate(self.trail):
            alpha = int(255 * (i + 1) / count * 0.6)
            r = max(1, int(BULLET_RADIUS * (i + 1) / count))
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (r, r), r)
            surf.blit(s, (px - r, py - r))
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), BULLET_RADIUS)


class Tile:
    def __init__(self, type_id, row, col):
        self.type_id = type_id
        self.row = row
        self.col = col
        self.x, self.y = self.get_pixel_pos(row, col)
        self.target_x, self.target_y = self.get_pixel_pos(row, col)
        self.to_remove = False
        self.is_blocker = False

        self.scale = 1.0
        self.alpha = 255
        self.move_duration = 0.2
        self.move_t = 1.0
        self.remove_duration = 0.18
        self.remove_t = 1.0
        self.spawn_duration = 0.22
        self.spawn_t = 1.0
        self.spawn_start_y = 0

    @staticmethod
    def get_pixel_pos(row, col):
        actual_grid_w = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        actual_grid_h = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        grid_start_x = (BOARD_WIDTH - actual_grid_w) // 2
        grid_start_y = HUD_HEIGHT + (BOARD_HEIGHT - actual_grid_h) // 2
        x = grid_start_x + col * (TILE_SIZE + MARGIN)
        y = grid_start_y + row * (TILE_SIZE + MARGIN)
        return x, y

    def start_move(self, row, col):
        self.row = row
        self.col = col
        self.target_x, self.target_y = self.get_pixel_pos(row, col)
        self.move_t = 0.0

    def start_remove(self):
        self.to_remove = True
        self.remove_t = 0.0

    def start_spawn(self):
        self.spawn_t = 0.0
        self.spawn_start_y = self.y - (TILE_SIZE + MARGIN) * 3
        self.y = self.spawn_start_y

    def update(self, dt):
        if self.move_t < 1.0:
            self.move_t += dt / self.move_duration
            if self.move_t > 1.0:
                self.move_t = 1.0
            t = self.move_t
            ease = 1 - pow(1 - t, 3)
            self.x += (self.target_x - self.x) * ease
            self.y += (self.target_y - self.y) * ease

        if self.to_remove and self.remove_t < 1.0:
            self.remove_t += dt / self.remove_duration
            if self.remove_t > 1.0:
                self.remove_t = 1.0
            self.scale = 1.0 - self.remove_t
            self.alpha = int(255 * (1 - self.remove_t))

        if self.spawn_t < 1.0:
            self.spawn_t += dt / self.spawn_duration
            if self.spawn_t > 1.0:
                self.spawn_t = 1.0
            t = self.spawn_t
            ease = 1 - pow(1 - t, 3)
            self.y = self.spawn_start_y + (self.target_y - self.spawn_start_y) * ease

    def is_animating(self):
        return self.move_t < 1.0 or (self.to_remove and self.remove_t < 1.0) or self.spawn_t < 1.0

    def draw(self, surface, selected=False):
        if self.is_blocker:
            color = COLOR_BLOCKER_FLASH if self.flash_frame > 0 else COLOR_BLOCKER
            rect = pygame.Rect(int(self.x), int(self.y), TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(surface, color, rect, border_radius=8)
            for i in range(BLOCKER_HITS_TO_BREAK):
                dot_x = int(self.x + TILE_SIZE / 2 - (BLOCKER_HITS_TO_BREAK - 1) * 6 + i * 12)
                dot_y = int(self.y + TILE_SIZE / 2)
                c = COLOR_HIGHLIGHT if i < (BLOCKER_HITS_TO_BREAK - self.hits_left) else (60, 60, 70)
                pygame.draw.circle(surface, c, (dot_x, dot_y), 4)
            if self.flash_frame > 0:
                self.flash_frame -= 1
            return

        base_img = img_list[self.type_id]
        scale_mult = self.scale
        offset_y = 0

        if selected:
            scale_mult = self.scale * 1.08
            offset_y = -4

        scaled_size = max(1, int(TILE_SIZE * scale_mult))
        scaled_img = pygame.transform.scale(base_img, (scaled_size, scaled_size))
        scaled_img.set_alpha(self.alpha)

        draw_x = int(self.x + (TILE_SIZE - scaled_size) / 2)
        draw_y = int(self.y + (TILE_SIZE - scaled_size) / 2) + offset_y

        if selected:
            border_rect = pygame.Rect(
                int(self.x + 2),
                int(self.y + 2 + offset_y),
                TILE_SIZE - 4,
                TILE_SIZE - 4
            )
            pygame.draw.rect(surface, (255, 255, 255), border_rect, 2, border_radius=10)

        surface.blit(scaled_img, (draw_x, draw_y))


class Blocker(Tile):
    def __init__(self, row, col):
        super().__init__(type_id=-1, row=row, col=col)
        self.is_blocker = True
        self.hits_left = BLOCKER_HITS_TO_BREAK
        self.flash_frame = 0

    def take_hit(self):
        self.hits_left -= 1
        self.flash_frame = 3
        if self.hits_left <= 0:
            self.start_remove()


class Boss:
    def __init__(self):
        self.w = BOSS_W
        self.h = BOSS_H
        self.x = (BOSS_AREA_LEFT + BOSS_AREA_RIGHT) / 2 - self.w / 2
        self.y = (BOSS_AREA_TOP + BOSS_AREA_BOTTOM) / 2 - self.h / 2

        self.hp_max = HP_MAX
        self.hp_target = HP_MAX
        self.hp_current = HP_MAX
        self.hp_ease_speed = 4.0
        self.flash_frame = 0
        self.blocker_timer = 0.0

        # 平滑方向，不再每帧乱抖
        self.angle = random.uniform(0, math.pi * 2)
        self.vx = math.cos(self.angle) * BOSS_SPEED
        self.vy = math.sin(self.angle) * BOSS_SPEED

        self.retarget_timer = 0.0
        self.retarget_interval = random.uniform(1.8, 3.0)

        self.dash_timer = random.uniform(4.5, 7.0)   # 冲刺冷却拉长，频率降低
        self.dash_active = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0

    def phase(self):
        if self.hp_current > PHASE2_HP:
            return 1
        if self.hp_current > PHASE3_HP:
            return 2
        return 3

    def take_damage(self, dmg):
        self.hp_target = max(0, self.hp_target - dmg)
        self.flash_frame = 3

    def _base_speed(self):
        ratio = self.hp_current / self.hp_max
        if ratio > 0.66:
            mult = 1.0
        elif ratio > 0.33:
            mult = 1.15
        else:
            mult = 1.30
        return BOSS_SPEED * mult

    def retarget(self):
        self.angle = random.uniform(0, math.pi * 2)
        self.retarget_interval = random.uniform(1.8, 3.0)
        self.retarget_timer = 0.0

    def start_dash(self, tx, ty):
        dx = tx - self.x
        dy = ty - self.y
        mag = math.hypot(dx, dy)
        if mag < 1:
            return
        dash_speed = self._base_speed() * 1.9   # 冲刺速度 2.6 -> 1.9，更温柔
        self.dash_vx = dx / mag * dash_speed
        self.dash_vy = dy / mag * dash_speed
        self.dash_active = 0.45
        self.dash_timer = random.uniform(5.0, 8.0)

    def update(self, dt, bullets):
        if self.dash_active > 0:
            self.dash_active -= dt
            self.x += self.dash_vx * dt
            self.y += self.dash_vy * dt
            self._clamp_to_area()
            return

        self.dash_timer -= dt
        if self.dash_timer <= 0:
            target = None
            best = 1e9
            for b in bullets:
                d = math.hypot(b.x - self.x, b.y - self.y)
                if d < best:
                    best = d
                    target = b
            if target is not None and best < 360:
                self.start_dash(target.x, target.y)
            else:
                rx = random.uniform(BOSS_AREA_LEFT, BOSS_AREA_RIGHT - self.w)
                ry = random.uniform(BOSS_AREA_TOP, BOSS_AREA_BOTTOM - self.h)
                self.start_dash(rx, ry)
            return

        self.retarget_timer += dt
        if self.retarget_timer >= self.retarget_interval:
            self.retarget()

        # 躲避：力度减小、距离缩短，不再激烈横跳
        dodge_x, dodge_y = 0.0, 0.0
        for b in bullets:
            dx = self.x - b.x
            dy = self.y - b.y
            d = math.hypot(dx, dy)
            if d < 110 and d > 1:
                force = (110 - d) / 110 * 90.0
                dodge_x += dx / d * force
                dodge_y += dy / d * force

        # 把躲避和转向合并成一个目标方向，做平滑插值，避免鬼畜
        target_vx = math.cos(self.angle) * self._base_speed()
        target_vy = math.sin(self.angle) * self._base_speed()
        target_vx += dodge_x
        target_vy += dodge_y

        mag = math.hypot(target_vx, target_vy)
        if mag > 0.001:
            target_vx /= mag
            target_vy /= mag
            target_vx *= self._base_speed()
            target_vy *= self._base_speed()

        # 平滑逼近目标速度（lerp），系数越小越柔
        blend = min(1.0, dt * 3.0)
        self.vx += (target_vx - self.vx) * blend
        self.vy += (target_vy - self.vy) * blend

        self.x += self.vx * dt
        self.y += self.vy * dt
        self._clamp_to_area(bounce=True)

        diff = self.hp_target - self.hp_current
        self.hp_current += diff * self.hp_ease_speed * dt

        if self.flash_frame > 0:
            self.flash_frame -= 1

    def _clamp_to_area(self, bounce=False):
        if self.x <= BOSS_AREA_LEFT:
            self.x = BOSS_AREA_LEFT
            if bounce:
                self.vx = abs(self.vx)
                self.angle = math.atan2(self.vy, self.vx)
        elif self.x + self.w >= BOSS_AREA_RIGHT:
            self.x = BOSS_AREA_RIGHT - self.w
            if bounce:
                self.vx = -abs(self.vx)
                self.angle = math.atan2(self.vy, self.vx)

        if self.y <= BOSS_AREA_TOP:
            self.y = BOSS_AREA_TOP
            if bounce:
                self.vy = abs(self.vy)
                self.angle = math.atan2(self.vy, self.vx)
        elif self.y + self.h >= BOSS_AREA_BOTTOM:
            self.y = BOSS_AREA_BOTTOM - self.h
            if bounce:
                self.vy = -abs(self.vy)
                self.angle = math.atan2(self.vy, self.vx)

    def hp_bar_color(self):
        ratio = self.hp_current / self.hp_max
        if ratio > 0.5:
            return COLOR_HP_GREEN
        if ratio > 0.25:
            return COLOR_HP_YELLOW
        return COLOR_HP_RED

    def draw(self, surf):
        hp_bar_x = self.x - (HP_BAR_W - self.w) / 2
        hp_bar_y = self.y - HP_BAR_H - 6
        pygame.draw.rect(surf, COLOR_HP_BG, (hp_bar_x, hp_bar_y, HP_BAR_W, HP_BAR_H), border_radius=4)
        fill_w = HP_BAR_W * (self.hp_current / self.hp_max)
        if fill_w > 0:
            pygame.draw.rect(surf, self.hp_bar_color(), (hp_bar_x, hp_bar_y, fill_w, HP_BAR_H), border_radius=4)

        if boss_img is not None:
            if self.flash_frame > 0:
                flash_surf = boss_img.copy()
                flash_surf.fill((255, 255, 255, 130), special_flags=pygame.BLEND_RGBA_ADD)
                surf.blit(flash_surf, (self.x, self.y))
            else:
                surf.blit(boss_img, (self.x, self.y))
        else:
            color = COLOR_BOSS_FLASH if self.flash_frame > 0 else COLOR_BOSS
            pygame.draw.rect(surf, color, (self.x, self.y, self.w, self.h), border_radius=8)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)


class Match3Game:
    def __init__(self):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font_small = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_big = pygame.font.SysFont("Arial", 36, bold=True)

        self.grid = [[None] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.selected = None
        self.score = 0
        self.state = "IDLE"
        self.swap_pair = None
        self.init_grid()
        self.boss = Boss()
        self.bullets = []

        # 倒计时
        self.time_left = COUNTDOWN_SECONDS
        self.time_accum = 0.0
        self.game_over = False
        self.win = False

        self.btn_size = 60
        self.btn_rect = pygame.Rect(700 + 30, HUD_HEIGHT + 30, self.btn_size, self.btn_size)
        self.btn_hover = False

        # 视频
        self.cap = None
        self.video_playing = False
        self.video_fps = 30.0
        self.video_frame_delay = 0.0
        self.last_video_surf = None

    def init_grid(self):
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                while True:
                    type_id = random.randint(0, 3)
                    tile = Tile(type_id, row, col)
                    self.grid[row][col] = tile
                    if not self.would_create_match(row, col, type_id):
                        break

    def would_create_match(self, row, col, type_id):
        if col >= 2:
            left1 = self.grid[row][col - 1]
            left2 = self.grid[row][col - 2]
            if left1 and left2 and not left1.is_blocker and not left2.is_blocker \
                    and left1.type_id == type_id and left2.type_id == type_id:
                return True
        if row >= 2:
            up1 = self.grid[row - 1][col]
            up2 = self.grid[row - 2][col]
            if up1 and up2 and not up1.is_blocker and not up2.is_blocker \
                    and up1.type_id == type_id and up2.type_id == type_id:
                return True
        return False

    def get_tile_at(self, x, y):
        if x >= BOARD_WIDTH:
            return None
        actual_grid_w = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        actual_grid_h = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        grid_start_x = (BOARD_WIDTH - actual_grid_w) // 2
        grid_start_y = HUD_HEIGHT + (BOARD_HEIGHT - actual_grid_h) // 2
        col = (x - grid_start_x) // (TILE_SIZE + MARGIN)
        row = (y - grid_start_y) // (TILE_SIZE + MARGIN)
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            return self.grid[row][col]
        return None

    def find_matches(self):
        matches = set()

        def fruit(t):
            return t is not None and not t.is_blocker and not t.to_remove

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE - 2):
                t1 = self.grid[row][col]
                t2 = self.grid[row][col + 1]
                t3 = self.grid[row][col + 2]
                if fruit(t1) and fruit(t2) and fruit(t3):
                    if t1.type_id == t2.type_id == t3.type_id:
                        matches.add((row, col))
                        matches.add((row, col + 1))
                        matches.add((row, col + 2))
        for col in range(GRID_SIZE):
            for row in range(GRID_SIZE - 2):
                t1 = self.grid[row][col]
                t2 = self.grid[row + 1][col]
                t3 = self.grid[row + 2][col]
                if fruit(t1) and fruit(t2) and fruit(t3):
                    if t1.type_id == t2.type_id == t3.type_id:
                        matches.add((row, col))
                        matches.add((row + 1, col))
                        matches.add((row + 2, col))
        return matches

    def damage_adjacent_blockers(self, matches):
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        damaged = set()
        for (r, c) in matches:
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                    t = self.grid[nr][nc]
                    if t is not None and t.is_blocker and not t.to_remove:
                        if (nr, nc) not in damaged:
                            t.take_hit()
                            damaged.add((nr, nc))

    def spawn_blocker_random(self):
        empty = []
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                t = self.grid[row][col]
                if t is None or t.to_remove:
                    empty.append((row, col))
        if not empty:
            return
        row, col = random.choice(empty)
        self.grid[row][col] = Blocker(row, col)

    def spawn_bullets_for_matches(self, matches):
        actual_grid_w = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        grid_start_x = (BOARD_WIDTH - actual_grid_w) // 2
        bullet_spawn_x = grid_start_x + actual_grid_w + 5
        for (r, c) in matches:
            tile = self.grid[r][c]
            if tile is None or tile.is_blocker:
                continue
            spawn_y = tile.y + TILE_SIZE / 2
            self.bullets.append(Bullet(bullet_spawn_x, spawn_y, BULLET_COLORS[tile.type_id]))

    # ===== OpenCV 全屏视频（修复闪烁）=====
    def start_video(self):
        if not os.path.exists(VIDEO_PATH):
            print("Video not found:", VIDEO_PATH)
            self.do_reset()
            return
        try:
            if self.cap is not None:
                self.cap.release()
            self.cap = cv2.VideoCapture(VIDEO_PATH)
            if not self.cap.isOpened():
                print("Cannot open video:", VIDEO_PATH)
                self.cap = None
                self.do_reset()
                return
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.video_fps = fps if fps and fps > 1 else 30.0
            self.video_frame_delay = 1.0 / self.video_fps
            self.video_playing = True
            self.last_video_surf = None
        except Exception as e:
            print("Video start failed:", repr(e))
            self.do_reset()

    def update_video(self, dt):
        if not self.video_playing or self.cap is None:
            return
        # 用累积时间控制抽帧，到点才读一帧，避免一帧多读造成闪烁
        self.video_frame_delay -= dt
        if self.video_frame_delay > 0:
            # 还没到下一帧，沿用最后一帧，不重画空白
            if self.last_video_surf is not None:
                self.screen.blit(self.last_video_surf, (0, 0))
                pygame.display.flip()
            return

        ok, frame = self.cap.read()
        if not ok:
            self.cap.release()
            self.cap = None
            self.video_playing = False
            self.last_video_surf = None
            self.do_reset()
            return

        # 读一帧就补回帧间隔，慢帧时最多补 0.5 秒防止堆积
        self.video_frame_delay = min(0.5, 1.0 / self.video_fps)

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = cv2.resize(frame, (SCREEN_WIDTH, SCREEN_HEIGHT))
        surf = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        self.last_video_surf = surf
        self.screen.blit(surf, (0, 0))
        pygame.display.flip()

    def do_reset(self):
        self.grid = [[None] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.selected = None
        self.score = 0
        self.state = "IDLE"
        self.swap_pair = None
        self.boss = Boss()
        self.bullets = []
        self.time_left = COUNTDOWN_SECONDS
        self.time_accum = 0.0
        self.game_over = False
        self.win = False
        self.init_grid()

    def handle_click(self, x, y):
        if self.video_playing:
            return
        if self.btn_rect.collidepoint(x, y):
            self.start_video()
            return
        if self.game_over or self.win:
            return
        if self.state != "IDLE":
            return
        tile = self.get_tile_at(x, y)
        if tile is None or tile.is_blocker:
            self.selected = None
            return
        if self.selected is None:
            self.selected = tile
        elif self.selected == tile:
            self.selected = None
        else:
            dr = abs(self.selected.row - tile.row)
            dc = abs(self.selected.col - tile.col)
            if dr + dc == 1:
                self.start_swap(self.selected, tile)
                self.selected = None
            else:
                self.selected = tile

    def start_swap(self, t1, t2):
        self.state = "SWAP_ANIM"
        self.swap_pair = (t1, t2)
        r1, c1 = t1.row, t1.col
        r2, c2 = t2.row, t2.col
        self.grid[r1][c1] = t2
        self.grid[r2][c2] = t1
        t1.start_move(r2, c2)
        t2.start_move(r1, c1)

    def swap_back(self, t1, t2):
        self.state = "SWAP_BACK"
        r1, c1 = t2.row, t2.col
        r2, c2 = t1.row, t1.col
        self.grid[r1][c1] = t1
        self.grid[r2][c2] = t2
        t1.start_move(r1, c1)
        t2.start_move(r2, c2)

    def check_matches(self):
        matches = self.find_matches()
        if not matches:
            t1, t2 = self.swap_pair
            self.swap_back(t1, t2)
            return

        self.spawn_bullets_for_matches(matches)
        self.damage_adjacent_blockers(matches)

        self.score += len(matches) * 10
        for (r, c) in matches:
            self.grid[r][c].start_remove()
        self.state = "REMOVE_ANIM"

    def remove_finish(self):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                tile = self.grid[r][c]
                if tile and tile.to_remove and tile.remove_t >= 1.0:
                    self.grid[r][c] = None
        self.apply_gravity()

    def apply_gravity(self):
        self.state = "FALL_ANIM"
        for col in range(GRID_SIZE):
            tiles = []
            for row in range(GRID_SIZE):
                t = self.grid[row][col]
                if t is not None:
                    tiles.append(t)
            for r in range(GRID_SIZE):
                self.grid[r][col] = None
            new_r = GRID_SIZE - 1
            for t in reversed(tiles):
                self.grid[new_r][col] = t
                t.start_move(new_r, col)
                new_r -= 1
            while new_r >= 0:
                tid = random.randint(0, 3)
                new_tile = Tile(tid, new_r, col)
                new_tile.start_spawn()
                self.grid[new_r][col] = new_tile
                new_r -= 1

    def update_state(self, dt):
        if self.video_playing:
            self.update_video(dt)
            return

        if not self.game_over and not self.win:
            self.time_accum += dt
            if self.time_accum >= 1.0:
                self.time_accum -= 1.0
                self.time_left -= 1
                if self.time_left <= 0:
                    self.time_left = 0
                    self.game_over = True

        all_tiles = []
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                t = self.grid[r][c]
                if t:
                    t.update(dt)
                    all_tiles.append(t)

        if not self.game_over and not self.win:
            self.boss.update(dt, self.bullets)

        if self.boss.phase() == 3 and not self.game_over and not self.win:
            self.boss.blocker_timer += dt
            if self.boss.blocker_timer >= BLOCKER_SPAWN_INTERVAL:
                self.boss.blocker_timer = 0.0
                self.spawn_blocker_random()

        if self.boss.hp_current <= 0:
            self.win = True

        boss_rect = self.boss.get_rect()
        for b in self.bullets:
            b.update()
            bullet_rect = pygame.Rect(b.x - BULLET_RADIUS, b.y - BULLET_RADIUS,
                                      BULLET_RADIUS * 2, BULLET_RADIUS * 2)
            if bullet_rect.colliderect(boss_rect):
                b.alive = False
                self.boss.take_damage(BULLET_DAMAGE)
        self.bullets = [b for b in self.bullets if b.alive]

        if self.state == "SWAP_ANIM":
            t1, t2 = self.swap_pair
            if not t1.is_animating() and not t2.is_animating():
                self.check_matches()
        elif self.state == "SWAP_BACK":
            t1, t2 = self.swap_pair
            if not t1.is_animating() and not t2.is_animating():
                self.state = "IDLE"
                self.swap_pair = None
        elif self.state == "REMOVE_ANIM":
            removing = [t for t in all_tiles if t.to_remove and t.remove_t < 1.0]
            if len(removing) == 0:
                self.remove_finish()
        elif self.state == "FALL_ANIM":
            animating = any(t.is_animating() for t in all_tiles)
            if not animating:
                matches = self.find_matches()
                if matches:
                    self.spawn_bullets_for_matches(matches)
                    self.damage_adjacent_blockers(matches)
                    self.score += len(matches) * 10
                    for (r, c) in matches:
                        self.grid[r][c].start_remove()
                    self.state = "REMOVE_ANIM"
                else:
                    self.state = "IDLE"

    def draw_hud(self):
        pygame.draw.rect(self.screen, COLOR_HUD, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
        pygame.draw.line(self.screen, COLOR_DIVIDER, (0, HUD_HEIGHT), (SCREEN_WIDTH, HUD_HEIGHT), 3)

        time_color = (255, 80, 80) if self.time_left <= 10 else (255, 255, 255)
        time_text = self.font_big.render(f"{self.time_left}", True, time_color)
        self.screen.blit(time_text, time_text.get_rect(center=(SCREEN_WIDTH // 2, HUD_HEIGHT // 2)))

        score_text = self.font_small.render(f"Score: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (20, HUD_HEIGHT // 2 - 10))

    def draw(self):
        self.screen.fill(COLOR_BG)
        self.draw_hud()

        pygame.draw.rect(self.screen, COLOR_PANEL,
                         (BOARD_WIDTH, HUD_HEIGHT, SCREEN_WIDTH - BOARD_WIDTH, SCREEN_HEIGHT - HUD_HEIGHT))
        pygame.draw.line(self.screen, COLOR_DIVIDER,
                         (BOARD_WIDTH, HUD_HEIGHT), (BOARD_WIDTH, SCREEN_HEIGHT), 3)
        pygame.draw.line(self.screen, COLOR_DIVIDER,
                         (700, HUD_HEIGHT), (700, SCREEN_HEIGHT), 3)

        actual_grid_w = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        actual_grid_h = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        grid_x = (BOARD_WIDTH - actual_grid_w) // 2 - 10
        grid_y = HUD_HEIGHT + (BOARD_HEIGHT - actual_grid_h) // 2 - 10
        pygame.draw.rect(self.screen, COLOR_GRID_BG,
                         (grid_x, grid_y, actual_grid_w + 20, actual_grid_h + 20), border_radius=15)
        pygame.draw.rect(self.screen, (60, 60, 80),
                         (grid_x, grid_y, actual_grid_w + 20, actual_grid_h + 20), 2, border_radius=15)

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                tile = self.grid[r][c]
                if tile:
                    tile.draw(self.screen,
                              selected=(tile is self.selected
                                        and self.state == "IDLE"
                                        and not self.video_playing
                                        and not self.game_over
                                        and not self.win))

        self.boss.draw(self.screen)
        for bullet in self.bullets:
            bullet.draw(self.screen)

        btn_color = COLOR_BTN_HOVER if self.btn_hover else COLOR_BTN
        pygame.draw.rect(self.screen, btn_color, self.btn_rect, border_radius=10)
        pygame.draw.rect(self.screen, (255, 255, 255), self.btn_rect, 2, border_radius=10)
        btn_text = self.font_small.render("R", True, (255, 255, 255))
        self.screen.blit(btn_text, btn_text.get_rect(center=self.btn_rect.center))

        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            self.screen.blit(overlay, (0, 0))
            msg = self.font_big.render("TIME UP", True, (255, 100, 100))
            self.screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
        elif self.win:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            self.screen.blit(overlay, (0, 0))
            msg = self.font_big.render("WIN!", True, (120, 255, 120))
            self.screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            mx, my = pygame.mouse.get_pos()
            self.btn_hover = self.btn_rect.collidepoint(mx, my)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if self.video_playing:
                        continue
                    self.handle_click(event.pos[0], event.pos[1])
            self.update_state(dt)
            self.draw()

        if self.cap is not None:
            self.cap.release()
        pygame.quit()


if __name__ == "__main__":
    game = Match3Game()
    game.run()
