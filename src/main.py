import os
import json
import pygame
import random
import math
import cv2

pygame.init()

# ===== 窗口 / 棋盘 =====
BOARD_WIDTH = 400
BOARD_HEIGHT = 400
EXTRA_PANEL_W = 300
HUD_HEIGHT = 60
SCREEN_WIDTH = 700 + EXTRA_PANEL_W
SCREEN_HEIGHT = 400 + HUD_HEIGHT

GRID_SIZE = 8
TILE_SIZE = 42
MARGIN = 4

BOSS_W = 80
BOSS_H = 80
BOSS_AREA_LEFT = 430
BOSS_AREA_RIGHT = 620
BOSS_AREA_TOP = HUD_HEIGHT + 80
BOSS_AREA_BOTTOM = HUD_HEIGHT + 300

HP_BAR_W = 90
HP_BAR_H = 10

BULLET_SPEED = 7
BULLET_RADIUS = 6
TRAIL_LENGTH = 5
BULLET_DAMAGE = 3

# ===== 连击倍率 =====
COMBO_STEP = 0.5          # 每多一层下落连锁增加的倍率
COMBO_MAX_MULT = 4.0      # 倍率上限
COMBO_SHOW_TIME = 1.4     # 连击文字在结算后停留的秒数

# ===== 护甲 / 弱点 =====
WEAK_MULT = 2.0           # 弱点颜色子弹的伤害倍率
ARMOR_BAR_COLOR = (70, 150, 255)
WEAK_NAMES = ["RED", "YELLOW", "GREEN", "BLUE"]

AD_SECONDS = 14

# ===== 多语言 =====
# 顺序即右上角下拉的顺序；native 为该语言的母语名称
LANGUAGES = [
    ("zh", "中文"),
    ("en", "English"),
    ("ja", "日本語"),
    ("ko", "한국어"),
    ("es", "Español"),
]
DEFAULT_LANG = "zh"
SETTINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")

# 每种语言的字体候选（按顺序找第一个可用的）。
# 中文/日文/韩文需要对应 CJK 字体，否则会显示方块。
LANG_FONTS = {
    "zh": ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "PingFang SC", "Arial"],
    "ja": ["Yu Gothic", "Meiryo", "Microsoft YaHei", "Noto Sans CJK JP", "Arial"],
    "ko": ["Malgun Gothic", "Microsoft YaHei", "Noto Sans CJK KR", "Arial"],
    "es": ["Arial", "Microsoft YaHei", "Noto Sans"],
    "en": ["Arial", "Microsoft YaHei", "Noto Sans"],
}

I18N = {
    "zh": {
        "menu_title": "游戏菜单",
        "menu_continue": "继续游戏",
        "menu_levels": "选择关卡",
        "menu_quit": "退出游戏",
        "level_select_title": "选择关卡",
        "back": "返回",
        "score": "得分：{n}",
        "level": "第 {cur}/{total} 关",
        "items": "道具",
        "item_bomb": "炸弹",
        "item_clear": "清除",
        "item_time": "加时",
        "shuffle": "打乱 x{n}",
        "bomb_tip": "在炸弹旁消除即可引爆",
        "aim_hint": "点击格子（Esc 取消）",
        "invalid": "无效",
        "time_bonus": "+{n}秒",
        "weak": "弱点！",
        "weak_label": "弱点：{color}",
        "armor_broken": "护甲破碎",
        "combo": "连击 x{mult}",
        "time_up": "时间到",
        "watch_ad": "观看广告",
        "ad_continue": "看广告继续（保留 BOSS 血量）",
        "esc_menu": "按 Esc 返回菜单",
        "you_win": "胜利",
        "next_level": "下一关",
        "finish": "完成",
        "final_title": "全部关卡通关！",
        "final_sub": "你击败了全部 {n} 个 BOSS。",
        "final_score": "最终得分：{n}",
        "thanks": "感谢游玩！",
        "close_game": "关闭游戏",
        "ad_countdown": "广告 {n:02d}",
        "ad_skip": "广告不可跳过",
        "color_red": "红",
        "color_yellow": "黄",
        "color_green": "绿",
        "color_blue": "蓝",
    },
    "en": {
        "menu_title": "GAME MENU",
        "menu_continue": "CONTINUE",
        "menu_levels": "SELECT LEVEL",
        "menu_quit": "QUIT",
        "level_select_title": "SELECT LEVEL",
        "back": "BACK",
        "score": "Score: {n}",
        "level": "Level {cur}/{total}",
        "items": "ITEMS",
        "item_bomb": "BOMB",
        "item_clear": "CLEAR",
        "item_time": "TIME+",
        "shuffle": "Shuffle x{n}",
        "bomb_tip": "Bomb: match next to it",
        "aim_hint": "Click a tile (Esc)",
        "invalid": "INVALID",
        "time_bonus": "+{n}s",
        "weak": "WEAK!",
        "weak_label": "WEAK: {color}",
        "armor_broken": "ARMOR BROKEN",
        "combo": "COMBO x{mult}",
        "time_up": "TIME UP",
        "watch_ad": "Watch Ad",
        "ad_continue": "Watch ad to continue (keep boss HP)",
        "esc_menu": "Press ESC for menu",
        "you_win": "YOU WIN",
        "next_level": "NEXT LEVEL",
        "finish": "FINISH",
        "final_title": "ALL LEVELS CLEARED!",
        "final_sub": "All {n} bosses have been defeated.",
        "final_score": "Final Score: {n}",
        "thanks": "Thanks for playing!",
        "close_game": "CLOSE GAME",
        "ad_countdown": "Ad  {n:02d}",
        "ad_skip": "Ad cannot be skipped",
        "color_red": "RED",
        "color_yellow": "YELLOW",
        "color_green": "GREEN",
        "color_blue": "BLUE",
    },
    "ja": {
        "menu_title": "ゲームメニュー",
        "menu_continue": "続ける",
        "menu_levels": "ステージ選択",
        "menu_quit": "終了",
        "level_select_title": "ステージ選択",
        "back": "戻る",
        "score": "スコア：{n}",
        "level": "{cur}/{total} ステージ",
        "items": "アイテム",
        "item_bomb": "爆弾",
        "item_clear": "消去",
        "item_time": "時間+",
        "shuffle": "シャッフル x{n}",
        "bomb_tip": "爆弾の隣でマッチすると爆発",
        "aim_hint": "マスをクリック (Esc)",
        "invalid": "無効",
        "time_bonus": "+{n}秒",
        "weak": "弱点！",
        "weak_label": "弱点：{color}",
        "armor_broken": "装甲破壊",
        "combo": "コンボ x{mult}",
        "time_up": "時間切れ",
        "watch_ad": "広告を見る",
        "ad_continue": "広告を見て続行（BOSS の体力を維持）",
        "esc_menu": "Esc でメニューへ",
        "you_win": "勝利",
        "next_level": "次のステージ",
        "finish": "完了",
        "final_title": "全ステージクリア！",
        "final_sub": "{n} 体の BOSS を倒しました。",
        "final_score": "最終スコア：{n}",
        "thanks": "遊んでくれてありがとう！",
        "close_game": "ゲームを閉じる",
        "ad_countdown": "広告 {n:02d}",
        "ad_skip": "広告はスキップできません",
        "color_red": "赤",
        "color_yellow": "黄",
        "color_green": "緑",
        "color_blue": "青",
    },
    "ko": {
        "menu_title": "게임 메뉴",
        "menu_continue": "계속하기",
        "menu_levels": "레벨 선택",
        "menu_quit": "종료",
        "level_select_title": "레벨 선택",
        "back": "뒤로",
        "score": "점수: {n}",
        "level": "{cur}/{total} 레벨",
        "items": "아이템",
        "item_bomb": "폭탄",
        "item_clear": "제거",
        "item_time": "시간+",
        "shuffle": "섞기 x{n}",
        "bomb_tip": "폭탄 옆에서 매치하면 폭발",
        "aim_hint": "칸 클릭 (Esc)",
        "invalid": "무효",
        "time_bonus": "+{n}초",
        "weak": "약점!",
        "weak_label": "약점: {color}",
        "armor_broken": "방어구 파괴",
        "combo": "콤보 x{mult}",
        "time_up": "시간 종료",
        "watch_ad": "광고 보기",
        "ad_continue": "광고를 보고 계속 (BOSS 체력 유지)",
        "esc_menu": "Esc로 메뉴로",
        "you_win": "승리",
        "next_level": "다음 레벨",
        "finish": "완료",
        "final_title": "모든 레벨 클리어!",
        "final_sub": "BOSS {n}명을 모두 격파했습니다.",
        "final_score": "최종 점수: {n}",
        "thanks": "플레이해 주셔서 감사합니다!",
        "close_game": "게임 닫기",
        "ad_countdown": "광고 {n:02d}",
        "ad_skip": "광고를 건너뛸 수 없습니다",
        "color_red": "빨강",
        "color_yellow": "노랑",
        "color_green": "초록",
        "color_blue": "파랑",
    },
    "es": {
        "menu_title": "MENÚ DEL JUEGO",
        "menu_continue": "CONTINUAR",
        "menu_levels": "SELECCIONAR NIVEL",
        "menu_quit": "SALIR",
        "level_select_title": "SELECCIONAR NIVEL",
        "back": "VOLVER",
        "score": "Puntos: {n}",
        "level": "Nivel {cur}/{total}",
        "items": "OBJETOS",
        "item_bomb": "BOMBA",
        "item_clear": "BORRAR",
        "item_time": "TIEMPO+",
        "shuffle": "Mezclar x{n}",
        "bomb_tip": "Bomba: haz match junto a ella",
        "aim_hint": "Clic en casilla (Esc)",
        "invalid": "INVÁLIDO",
        "time_bonus": "+{n}s",
        "weak": "¡DÉBIL!",
        "weak_label": "Débil: {color}",
        "armor_broken": "ARMADURA ROTA",
        "combo": "COMBO x{mult}",
        "time_up": "TIEMPO AGOTADO",
        "watch_ad": "Ver anuncio",
        "ad_continue": "Ver anuncio para continuar (conserva la vida del BOSS)",
        "esc_menu": "Pulsa ESC para el menú",
        "you_win": "¡GANASTE!",
        "next_level": "SIGUIENTE NIVEL",
        "finish": "FINALIZAR",
        "final_title": "¡TODOS LOS NIVELES SUPERADOS!",
        "final_sub": "Has derrotado a los {n} jefes.",
        "final_score": "Puntuación final: {n}",
        "thanks": "¡Gracias por jugar!",
        "close_game": "CERRAR JUEGO",
        "ad_countdown": "Anuncio {n:02d}",
        "ad_skip": "El anuncio no se puede saltar",
        "color_red": "Rojo",
        "color_yellow": "Amarillo",
        "color_green": "Verde",
        "color_blue": "Azul",
    },
}

# ===== 炸弹参数 =====
BOMB_TYPE = 4          # 第五种方块：炸弹
BOMB_CHANCE = 0.10     # 新方块生成时成为炸弹的概率
MAX_BOMBS = 3          # 场上同时存在的炸弹上限
BOMB_BULLET_COLOR = (255, 140, 40)

# ===== 右侧道具栏 =====
# bomb：引爆目标格周围 3x3（可炸障碍、可连锁炸弹）
# clear：直接清除一个普通水果（不能清障碍/炸弹）
# time：立即增加倒计时
# count 为每关初始数量；可在 LEVELS 或 LEVEL_EXTRA 中用 "items": {"bomb": n, ...} 覆盖
ITEM_DEFS = [
    {"id": "bomb",  "name": "item_bomb",  "icon": "B", "color": (255, 140, 40), "desc": "Blast 3x3", "count": 2},
    {"id": "clear", "name": "item_clear", "icon": "X", "color": (110, 215, 255), "desc": "Remove 1 fruit", "count": 3},
    {"id": "time",  "name": "item_time",  "icon": "+", "color": (120, 240, 160), "desc": "+15 seconds", "count": 2},
]
TIME_ITEM_BONUS = 15
ITEM_BTN_W = 240
ITEM_BTN_H = 58
ITEM_BTN_GAP = 12
ITEM_PANEL_X = 700 + (EXTRA_PANEL_W - ITEM_BTN_W) // 2
ITEM_TITLE_Y = HUD_HEIGHT + 126
ITEM_FIRST_Y = HUD_HEIGHT + 150

# ===== 20 关难度递进 =====
LEVELS = [
    dict(hp=60,  speed=40, dash_mult=1.6, dash_cd=(6.0, 9.0), dodge_r=90,  dodge_f=60,  dash_t=0.40, block_int=8.0, time=100, shuffle=1),
    dict(hp=70,  speed=45, dash_mult=1.7, dash_cd=(5.5, 8.5), dodge_r=95,  dodge_f=70,  dash_t=0.42, block_int=8.0, time=100, shuffle=2),
    dict(hp=80,  speed=50, dash_mult=1.7, dash_cd=(5.0, 8.0), dodge_r=100, dodge_f=80,  dash_t=0.42, block_int=7.5, time=100, shuffle=3),
    dict(hp=90,  speed=55, dash_mult=1.8, dash_cd=(5.0, 7.5), dodge_r=105, dodge_f=85,  dash_t=0.44, block_int=7.5, time=100, shuffle=4),
    dict(hp=100, speed=60, dash_mult=1.8, dash_cd=(4.5, 7.0), dodge_r=110, dodge_f=90,  dash_t=0.45, block_int=7.0, time=100, shuffle=5),
    dict(hp=110, speed=65, dash_mult=1.9, dash_cd=(4.5, 6.5), dodge_r=115, dodge_f=95,  dash_t=0.45, block_int=7.0, time=100, shuffle=6),
    dict(hp=120, speed=70, dash_mult=1.9, dash_cd=(4.0, 6.0), dodge_r=120, dodge_f=100, dash_t=0.46, block_int=6.5, time=100, shuffle=7),
    dict(hp=130, speed=75, dash_mult=2.0, dash_cd=(4.0, 6.0), dodge_r=125, dodge_f=105, dash_t=0.46, block_int=6.5, time=100, shuffle=8),
    dict(hp=140, speed=80, dash_mult=2.0, dash_cd=(3.5, 5.5), dodge_r=130, dodge_f=110, dash_t=0.48, block_int=6.0, time=100, shuffle=9),
    dict(hp=150, speed=85, dash_mult=2.1, dash_cd=(3.5, 5.5), dodge_r=135, dodge_f=115, dash_t=0.48, block_int=6.0, time=100, shuffle=10),
    dict(hp=160, speed=90, dash_mult=2.1, dash_cd=(3.0, 5.0), dodge_r=140, dodge_f=120, dash_t=0.50, block_int=5.5, time=100, shuffle=10),
    dict(hp=170, speed=95, dash_mult=2.2, dash_cd=(3.0, 5.0), dodge_r=145, dodge_f=125, dash_t=0.50, block_int=5.5, time=100, shuffle=10),
    dict(hp=180, speed=100, dash_mult=2.2, dash_cd=(2.8, 4.5), dodge_r=150, dodge_f=130, dash_t=0.52, block_int=5.0, time=100, shuffle=10),
    dict(hp=190, speed=105, dash_mult=2.3, dash_cd=(2.8, 4.5), dodge_r=155, dodge_f=135, dash_t=0.52, block_int=5.0, time=100, shuffle=10),
    dict(hp=200, speed=110, dash_mult=2.3, dash_cd=(2.5, 4.0), dodge_r=160, dodge_f=140, dash_t=0.54, block_int=4.5, time=100, shuffle=10),
    dict(hp=210, speed=115, dash_mult=2.4, dash_cd=(2.5, 4.0), dodge_r=165, dodge_f=145, dash_t=0.54, block_int=4.5, time=100, shuffle=10),
    dict(hp=220, speed=120, dash_mult=2.4, dash_cd=(2.2, 3.8), dodge_r=170, dodge_f=150, dash_t=0.55, block_int=4.0, time=100, shuffle=10),
    dict(hp=230, speed=125, dash_mult=2.5, dash_cd=(2.2, 3.8), dodge_r=175, dodge_f=155, dash_t=0.55, block_int=4.0, time=100, shuffle=10),
    dict(hp=240, speed=130, dash_mult=2.5, dash_cd=(2.0, 3.5), dodge_r=180, dodge_f=160, dash_t=0.56, block_int=3.5, time=100, shuffle=10),
    dict(hp=260, speed=110, dash_mult=2.2, dash_cd=(2.5, 4.0), dodge_r=160, dodge_f=140, dash_t=0.50, block_int=4.0, time=120, shuffle=10),
]

# ===== 关卡额外机制（按 0 起的关卡索引）=====
# armor：护甲值，子弹先扣护甲、溢出才扣血（不自动恢复）
# weak：弱点颜色索引 0红/1黄/2绿/3蓝，命中该颜色子弹造成 WEAK_MULT 倍伤害
# 未列出的关卡没有护甲和弱点，保持原玩法。
LEVEL_EXTRA = {
    3:  dict(weak=0),
    4:  dict(weak=1),
    5:  dict(armor=15, weak=2),
    6:  dict(armor=20, weak=3),
    7:  dict(armor=25, weak=0),
    8:  dict(armor=30, weak=1),
    9:  dict(armor=35, weak=2),
    10: dict(armor=40, weak=3),
    11: dict(armor=45, weak=0),
    12: dict(armor=50, weak=1),
    13: dict(armor=55, weak=2),
    14: dict(armor=60, weak=3),
    15: dict(armor=65, weak=0),
    16: dict(armor=70, weak=1),
    17: dict(armor=75, weak=2),
    18: dict(armor=80, weak=3),
    19: dict(armor=100, weak=0),
}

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
COLOR_BTN_DISABLED = (70, 70, 80)
COLOR_HUD = (30, 30, 45)
COLOR_MENU_BG = (20, 20, 35)

BULLET_COLORS = [(255, 60, 60), (255, 220, 40), (70, 200, 90), (40, 80, 220)]

# ===== 彩花配色 =====
CONFETTI_COLORS = [
    (255, 90, 90), (255, 200, 60), (90, 220, 120), (80, 160, 255),
    (200, 120, 255), (255, 150, 220), (120, 240, 230), (255, 255, 255),
]

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Match-3")

BASE_DIR = os.path.dirname(__file__)
PIC_FOLDER = os.path.join(BASE_DIR, "..", "pic")

img_list = []
for i in range(4):
    img_path = os.path.join(PIC_FOLDER, f"{i}.png")
    try:
        raw_img = pygame.image.load(img_path).convert_alpha()
        img_list.append(pygame.transform.scale(raw_img, (TILE_SIZE, TILE_SIZE)))
    except Exception as e:
        print(f"fruit {i} load failed:", e)
        placeholder = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        placeholder.fill(BULLET_COLORS[i])
        img_list.append(placeholder)

# 炸弹贴图 5.png
try:
    bomb_raw = pygame.image.load(os.path.join(PIC_FOLDER, "5.png")).convert_alpha()
    bomb_img = pygame.transform.scale(bomb_raw, (TILE_SIZE, TILE_SIZE))
except Exception as e:
    print("bomb image load failed:", e)
    bomb_img = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    pygame.draw.circle(bomb_img, (40, 40, 40), (TILE_SIZE // 2, TILE_SIZE // 2), TILE_SIZE // 2 - 2)
    pygame.draw.circle(bomb_img, BOMB_BULLET_COLOR, (TILE_SIZE // 2, TILE_SIZE // 3), 5)

boss_img = None
try:
    boss_raw = pygame.image.load(os.path.join(PIC_FOLDER, "4.png")).convert_alpha()
    boss_img = pygame.transform.scale(boss_raw, (BOSS_W, BOSS_H))
except Exception as e:
    print("Boss image load failed:", e)

VIDEO_PATH = r"D:\vs code\备份for_new_python\v1\new_python\video\1_720p.mp4"


def render_gradient_text(text, font, top_color, bottom_color):
    """把文字渲染成上浅下深的渐变色（保留透明通道）。"""
    base = font.render(text, True, (255, 255, 255))
    w, h = base.get_size()
    if w <= 0 or h <= 0:
        return base
    grad = pygame.Surface((w, h))
    for y in range(h):
        t = y / max(1, h - 1)
        c = (int(top_color[0] + (bottom_color[0] - top_color[0]) * t),
             int(top_color[1] + (bottom_color[1] - top_color[1]) * t),
             int(top_color[2] + (bottom_color[2] - top_color[2]) * t))
        pygame.draw.line(grad, c, (0, y), (w, y))
    out = base.copy()
    out.blit(grad, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return out


class Bullet:
    def __init__(self, x, y, color, damage=BULLET_DAMAGE):
        self.x = x
        self.y = y
        self.color = color
        self.damage = damage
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


class Confetti:
    """彩花粒子：只向下飘落（vy 恒为正），横向仅做小幅摆动。"""

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.w = random.randint(6, 12)
        self.h = random.randint(9, 17)
        self.color = random.choice(CONFETTI_COLORS)
        self.vy = random.uniform(70.0, 190.0)          # 始终 > 0 → 只往下飘
        self.vx = random.uniform(-22.0, 22.0)
        self.sway_phase = random.uniform(0.0, math.pi * 2)
        self.sway_amp = random.uniform(8.0, 34.0)
        self.sway_speed = random.uniform(1.2, 2.8)
        self.angle = random.uniform(0.0, 360.0)
        self.spin = random.uniform(-220.0, 220.0)
        self.base = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        self.base.fill(self.color)
        pygame.draw.line(self.base, (255, 255, 255, 90), (1, 1), (self.w - 2, 1), 1)

    def update(self, dt):
        self.sway_phase += self.sway_speed * dt
        self.x += (self.vx + math.sin(self.sway_phase) * self.sway_amp) * dt
        self.y += self.vy * dt
        self.angle += self.spin * dt
        # 落到底部后回到顶部，形成持续的往下飘落
        if self.y > SCREEN_HEIGHT + 30:
            self.y = random.uniform(-220.0, -20.0)
            self.x = random.uniform(-20.0, SCREEN_WIDTH + 20.0)
        # 横向出界则从另一侧回来
        if self.x < -50:
            self.x = SCREEN_WIDTH + 40
        elif self.x > SCREEN_WIDTH + 50:
            self.x = -40

    def draw(self, surf):
        img = pygame.transform.rotate(self.base, self.angle)
        surf.blit(img, img.get_rect(center=(int(self.x), int(self.y))))


BLOCKER_HITS_TO_BREAK = 3


class Tile:
    def __init__(self, type_id, row, col):
        self.type_id = type_id
        self.is_bomb = (type_id == BOMB_TYPE)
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
        self.flash_frame = 0

    @staticmethod
    def get_pixel_pos(row, col):
        aw = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        ah = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        gx = (BOARD_WIDTH - aw) // 2
        gy = HUD_HEIGHT + (BOARD_HEIGHT - ah) // 2
        return gx + col * (TILE_SIZE + MARGIN), gy + row * (TILE_SIZE + MARGIN)

    def start_move(self, row, col):
        self.row, self.col = row, col
        self.target_x, self.target_y = self.get_pixel_pos(row, col)
        self.move_t = 0.0

    def start_remove(self):
        if self.to_remove:
            return
        self.to_remove = True
        self.remove_t = 0.0

    def start_spawn(self):
        self.spawn_t = 0.0
        self.spawn_start_y = self.y - (TILE_SIZE + MARGIN) * 3
        self.y = self.spawn_start_y

    def update(self, dt):
        if self.move_t < 1.0:
            self.move_t += dt / self.move_duration
            self.move_t = min(1.0, self.move_t)
            ease = 1 - pow(1 - self.move_t, 3)
            self.x += (self.target_x - self.x) * ease
            self.y += (self.target_y - self.y) * ease
        if self.to_remove and self.remove_t < 1.0:
            self.remove_t = min(1.0, self.remove_t + dt / self.remove_duration)
            self.scale = 1.0 - self.remove_t
            self.alpha = int(255 * (1 - self.remove_t))
        if self.spawn_t < 1.0:
            self.spawn_t = min(1.0, self.spawn_t + dt / self.spawn_duration)
            ease = 1 - pow(1 - self.spawn_t, 3)
            self.y = self.spawn_start_y + (self.target_y - self.spawn_start_y) * ease

    def is_animating(self):
        return self.move_t < 1.0 or (self.to_remove and self.remove_t < 1.0) or self.spawn_t < 1.0

    def draw(self, surface, selected=False):
        if self.is_blocker:
            color = COLOR_BLOCKER_FLASH if self.flash_frame > 0 else COLOR_BLOCKER
            pygame.draw.rect(surface, color, (int(self.x), int(self.y), TILE_SIZE, TILE_SIZE), border_radius=8)
            for i in range(BLOCKER_HITS_TO_BREAK):
                dx = int(self.x + TILE_SIZE / 2 - (BLOCKER_HITS_TO_BREAK - 1) * 6 + i * 12)
                c = COLOR_HIGHLIGHT if i < (BLOCKER_HITS_TO_BREAK - self.hits_left) else (60, 60, 70)
                pygame.draw.circle(surface, c, (dx, int(self.y + TILE_SIZE / 2)), 4)
            if self.flash_frame > 0:
                self.flash_frame -= 1
            return

        base_img = bomb_img if self.is_bomb else img_list[self.type_id]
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
        if self.is_bomb:
            pygame.draw.rect(surface, BOMB_BULLET_COLOR,
                             (int(self.x), int(self.y), TILE_SIZE, TILE_SIZE), 2, border_radius=8)
        if selected:
            pygame.draw.rect(surface, (255, 255, 255),
                             (int(self.x + 2), int(self.y + 2 + offset_y), TILE_SIZE - 4, TILE_SIZE - 4),
                             2, border_radius=10)
        surface.blit(scaled_img, (draw_x, draw_y))


class Blocker(Tile):
    def __init__(self, row, col):
        super().__init__(-1, row, col)
        self.is_blocker = True
        self.is_bomb = False
        self.hits_left = BLOCKER_HITS_TO_BREAK
        self.flash_frame = 0

    def take_hit(self):
        self.hits_left -= 1
        self.flash_frame = 3
        if self.hits_left <= 0:
            self.start_remove()


class Boss:
    def __init__(self, cfg):
        self.w = BOSS_W
        self.h = BOSS_H
        self.cfg = cfg
        self.x = (BOSS_AREA_LEFT + BOSS_AREA_RIGHT) / 2 - self.w / 2
        self.y = (BOSS_AREA_TOP + BOSS_AREA_BOTTOM) / 2 - self.h / 2
        self.hp_max = cfg["hp"]
        self.hp_target = cfg["hp"]
        self.hp_current = cfg["hp"]
        self.hp_ease_speed = 4.0
        self.flash_frame = 0
        self.blocker_timer = 0.0
        self.angle = random.uniform(0, math.pi * 2)
        self.vx = math.cos(self.angle) * cfg["speed"]
        self.vy = math.sin(self.angle) * cfg["speed"]
        self.retarget_timer = 0.0
        self.retarget_interval = random.uniform(1.8, 3.0)
        cd_min, cd_max = cfg["dash_cd"]
        self.dash_timer = random.uniform(cd_min, cd_max)
        self.dash_active = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0

        # 护甲：子弹先扣护甲，打空后才扣血（不自动恢复）
        self.armor_max = float(cfg.get("armor", 0))
        self.armor_current = self.armor_max
        # 弱点颜色索引（0~3），命中该颜色子弹造成 WEAK_MULT 倍伤害
        self.weak_color = cfg.get("weak", None)
        self.weak_flash = 0

    def take_damage(self, dmg, color=None):
        """结算一次命中。返回 weak/armor/hp/armor_broken 供飘字与特效使用。"""
        weak_hit = False
        if self.weak_color is not None and color == BULLET_COLORS[self.weak_color]:
            dmg *= WEAK_MULT
            weak_hit = True
            self.weak_flash = 6

        armor_absorbed = 0.0
        armor_broken = False
        if self.armor_current > 0:
            armor_absorbed = min(self.armor_current, dmg)
            self.armor_current -= armor_absorbed
            dmg -= armor_absorbed
            if self.armor_current <= 0.0001:
                self.armor_current = 0.0
                armor_broken = True

        hp_damage = 0.0
        if dmg > 0:
            hp_damage = dmg
            self.hp_target = max(0, self.hp_target - dmg)

        self.flash_frame = 3
        return {
            "weak": weak_hit,
            "armor": armor_absorbed,
            "hp": hp_damage,
            "armor_broken": armor_broken,
        }

    def _base_speed(self):
        ratio = self.hp_current / self.hp_max
        mult = 1.0 if ratio > 0.66 else (1.10 if ratio > 0.33 else 1.20)
        return self.cfg["speed"] * mult

    def retarget(self):
        self.angle = random.uniform(0, math.pi * 2)
        self.retarget_interval = random.uniform(1.8, 3.0)
        self.retarget_timer = 0.0

    def start_dash(self, tx, ty):
        dx, dy = tx - self.x, ty - self.y
        mag = math.hypot(dx, dy)
        if mag < 1:
            return
        dash_speed = self._base_speed() * self.cfg["dash_mult"]
        self.dash_vx = dx / mag * dash_speed
        self.dash_vy = dy / mag * dash_speed
        self.dash_active = self.cfg["dash_t"]
        cd_min, cd_max = self.cfg["dash_cd"]
        self.dash_timer = random.uniform(cd_min, cd_max)

    def update(self, dt, bullets):
        if self.weak_flash > 0:
            self.weak_flash -= 1
        if self.dash_active > 0:
            self.dash_active -= dt
            self.x += self.dash_vx * dt
            self.y += self.dash_vy * dt
            self._clamp_to_area()
            if self.flash_frame > 0:
                self.flash_frame -= 1
            return
        self.dash_timer -= dt
        if self.dash_timer <= 0:
            target, best = None, 1e9
            for b in bullets:
                d = math.hypot(b.x - self.x, b.y - self.y)
                if d < best:
                    best, target = d, b
            if target is not None and best < 360:
                self.start_dash(target.x, target.y)
            else:
                self.start_dash(random.uniform(BOSS_AREA_LEFT, BOSS_AREA_RIGHT - self.w),
                                random.uniform(BOSS_AREA_TOP, BOSS_AREA_BOTTOM - self.h))
            return
        self.retarget_timer += dt
        if self.retarget_timer >= self.retarget_interval:
            self.retarget()
        dodge_x = dodge_y = 0.0
        for b in bullets:
            dx, dy = self.x - b.x, self.y - b.y
            d = math.hypot(dx, dy)
            if d < self.cfg["dodge_r"] and d > 1:
                force = (self.cfg["dodge_r"] - d) / self.cfg["dodge_r"] * self.cfg["dodge_f"]
                dodge_x += dx / d * force
                dodge_y += dy / d * force
        tvx = math.cos(self.angle) * self._base_speed() + dodge_x
        tvy = math.sin(self.angle) * self._base_speed() + dodge_y
        mag = math.hypot(tvx, tvy)
        if mag > 0.001:
            tvx = tvx / mag * self._base_speed()
            tvy = tvy / mag * self._base_speed()
        blend = min(1.0, dt * 3.0)
        self.vx += (tvx - self.vx) * blend
        self.vy += (tvy - self.vy) * blend
        self.x += self.vx * dt
        self.y += self.vy * dt
        self._clamp_to_area(bounce=True)
        self.hp_current += (self.hp_target - self.hp_current) * self.hp_ease_speed * dt
        if self.flash_frame > 0:
            self.flash_frame -= 1

    def _clamp_to_area(self, bounce=False):
        if self.x <= BOSS_AREA_LEFT:
            self.x = BOSS_AREA_LEFT
            if bounce:
                self.vx = abs(self.vx); self.angle = math.atan2(self.vy, self.vx)
        elif self.x + self.w >= BOSS_AREA_RIGHT:
            self.x = BOSS_AREA_RIGHT - self.w
            if bounce:
                self.vx = -abs(self.vx); self.angle = math.atan2(self.vy, self.vx)
        if self.y <= BOSS_AREA_TOP:
            self.y = BOSS_AREA_TOP
            if bounce:
                self.vy = abs(self.vy); self.angle = math.atan2(self.vy, self.vx)
        elif self.y + self.h >= BOSS_AREA_BOTTOM:
            self.y = BOSS_AREA_BOTTOM - self.h
            if bounce:
                self.vy = -abs(self.vy); self.angle = math.atan2(self.vy, self.vx)

    def hp_bar_color(self):
        r = self.hp_current / self.hp_max
        return COLOR_HP_GREEN if r > 0.5 else (COLOR_HP_YELLOW if r > 0.25 else COLOR_HP_RED)

    def draw(self, surf):
        bx = self.x - (HP_BAR_W - self.w) / 2
        by = self.y - HP_BAR_H - 6
        pygame.draw.rect(surf, COLOR_HP_BG, (bx, by, HP_BAR_W, HP_BAR_H), border_radius=4)
        fw = HP_BAR_W * (self.hp_current / self.hp_max)
        if fw > 0:
            pygame.draw.rect(surf, self.hp_bar_color(), (bx, by, fw, HP_BAR_H), border_radius=4)

        # 护甲条（血条下方）
        if self.armor_max > 0:
            ay = by + HP_BAR_H + 3
            pygame.draw.rect(surf, COLOR_HP_BG, (bx, ay, HP_BAR_W, 5), border_radius=3)
            aw = HP_BAR_W * (self.armor_current / self.armor_max)
            if aw > 0:
                pygame.draw.rect(surf, ARMOR_BAR_COLOR, (bx, ay, aw, 5), border_radius=3)

        # 弱点颜色标记（血条右侧，呼吸缩放）
        if self.weak_color is not None:
            pulse = 1.0 + 0.15 * math.sin(pygame.time.get_ticks() / 200.0)
            cx = bx + HP_BAR_W + 10
            cy = by + HP_BAR_H / 2
            r = int(6 * pulse)
            pygame.draw.circle(surf, (255, 255, 255), (cx, cy), r + 2)
            pygame.draw.circle(surf, BULLET_COLORS[self.weak_color], (cx, cy), r)

        if boss_img is not None:
            if self.flash_frame > 0:
                fs = boss_img.copy()
                fs.fill((255, 255, 255, 130), special_flags=pygame.BLEND_RGBA_ADD)
                surf.blit(fs, (self.x, self.y))
            else:
                surf.blit(boss_img, (self.x, self.y))
        else:
            pygame.draw.rect(surf, COLOR_BOSS_FLASH if self.flash_frame > 0 else COLOR_BOSS,
                             (self.x, self.y, self.w, self.h), border_radius=8)

        # 弱点命中时叠加弱点色闪光
        if self.weak_flash > 0 and self.weak_color is not None:
            alpha = int(110 * self.weak_flash / 6)
            glow = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
            glow.fill((*BULLET_COLORS[self.weak_color], alpha))
            surf.blit(glow, (self.x, self.y))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)


class Match3Game:
    def __init__(self):
        self.screen = screen
        self.clock = pygame.time.Clock()

        # ===== 多语言 =====
        self.lang = self.load_lang()
        self.lang_open = False
        self.lang_hover = None
        self.lang_btn_rect = pygame.Rect(SCREEN_WIDTH - 118, 12, 108, 34)
        self.lang_drop_rects = []
        self.build_fonts()

        self.unlocked = [True] + [False] * (len(LEVELS) - 1)
        self.current_level = 0
        self.grid = [[None] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.selected = None
        self.score = 0
        self.state = "IDLE"
        self.swap_pair = None
        self.boss = None
        self.bullets = []
        self.effects = []
        self.time_left = 0
        self.time_accum = 0.0
        self.game_over = False
        self.win = False

        self.shuffle_total = 1
        self.shuffle_left = 1

        self.btn_size = 60
        self.btn_rect = pygame.Rect(700 + 30, HUD_HEIGHT + 30, self.btn_size, self.btn_size)
        self.btn_hover = False
        self.revive_btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT - 130, 220, 56)
        self.revive_hover = False

        # ===== 右侧道具栏 =====
        self.items = {}
        self.item_mode = None        # None / "bomb" / "clear"（瞄准模式）
        self.item_hover = None
        self.mouse_pos = (0, 0)
        self.item_rects = []
        for i, d in enumerate(ITEM_DEFS):
            self.item_rects.append(pygame.Rect(
                ITEM_PANEL_X, ITEM_FIRST_Y + i * (ITEM_BTN_H + ITEM_BTN_GAP),
                ITEM_BTN_W, ITEM_BTN_H))

        self.win_overlay_y = -SCREEN_HEIGHT
        self.win_overlay_speed = 1400
        self.win_overlay_finished = False
        self.win_text_alpha = 0
        self.win_btn_alpha = 0
        self.next_btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 130, SCREEN_HEIGHT // 2 + 90, 260, 64)
        self.next_btn_hover = False

        # ===== 最终通关界面（第 20 关之后） =====
        self.all_cleared = False
        self.final_overlay_y = -SCREEN_HEIGHT
        self.final_overlay_speed = 1400          # 与 next level 遮罩同速
        self.final_overlay_finished = False
        self.final_text_alpha = 0
        self.final_btn_alpha = 0
        self.final_time = 0.0
        self.close_btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 130, 336, 260, 58)
        self.close_btn_hover = False
        self.confetti = []
        self.final_bg = self._build_final_bg()

        self.menu_state = "PLAY"
        self.menu_hover = None
        self.menu_buttons = []
        self.level_rects = []
        self.back_rect = pygame.Rect(0, 0, 240, 50)
        self.start_level(0)

    def _build_final_bg(self):
        """深蓝 → 紫的竖向渐变幕布。"""
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            t = y / max(1, SCREEN_HEIGHT - 1)
            c = (int(8 + 26 * t), int(8 + 14 * t), int(26 + 46 * t))
            pygame.draw.line(surf, c, (0, y), (SCREEN_WIDTH, y))
        return surf

    # ===== 新方块类型生成（含炸弹概率控制） =====
    def count_board_bombs(self):
        n = 0
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                t = self.grid[r][c]
                if t is not None and t.is_bomb and not t.to_remove:
                    n += 1
        return n

    def random_tile_type(self):
        if self.count_board_bombs() < MAX_BOMBS and random.random() < BOMB_CHANCE:
            return BOMB_TYPE
        return random.randint(0, 3)

    # ===== 多语言 =====
    def load_lang(self):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            code = data.get("lang", DEFAULT_LANG)
            if code in dict(LANGUAGES):
                return code
        except Exception:
            pass
        return DEFAULT_LANG

    def save_lang(self):
        try:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump({"lang": self.lang}, f, ensure_ascii=False)
        except Exception:
            pass

    def build_fonts(self):
        names = ",".join(LANG_FONTS.get(self.lang, LANG_FONTS["en"]))
        self.font_small = pygame.font.SysFont(names, 20, bold=True)
        self.font_tiny = pygame.font.SysFont(names, 14, bold=True)
        self.font_big = pygame.font.SysFont(names, 48, bold=True)
        self.font_mid = pygame.font.SysFont(names, 26, bold=True)
        self.font_huge = pygame.font.SysFont(names, 58, bold=True)
        self.font_lang = pygame.font.SysFont(names, 16, bold=True)

    def t(self, key, **kw):
        table = I18N.get(self.lang, I18N[DEFAULT_LANG])
        s = table.get(key, I18N[DEFAULT_LANG].get(key, key))
        if kw:
            try:
                s = s.format(**kw)
            except Exception:
                pass
        return s

    def color_name(self, ci):
        return self.t("color_red", ) if ci == 0 else self.t(
            "color_yellow") if ci == 1 else self.t(
            "color_green") if ci == 2 else self.t("color_blue")

    def set_lang(self, code):
        if code not in dict(LANGUAGES):
            return
        self.lang = code
        self.lang_open = False
        self.build_fonts()
        self.save_lang()

    def _lang_drop_rects(self):
        rects = []
        x, y, w = self.lang_btn_rect.x, self.lang_btn_rect.bottom + 4, self.lang_btn_rect.width
        for i, (code, native) in enumerate(LANGUAGES):
            rects.append(pygame.Rect(x, y + i * 34, w, 32))
        return rects

    def handle_language_click(self, pos):
        """处理右上角语言选择器；命中则返回 True（事件已消费）。"""
        if self.lang_open:
            for i, rect in enumerate(self._lang_drop_rects()):
                if rect.collidepoint(pos):
                    self.set_lang(LANGUAGES[i][0])
                    return True
            if self.lang_btn_rect.collidepoint(pos):
                self.lang_open = False
                return True
            self.lang_open = False
            return True
        if self.lang_btn_rect.collidepoint(pos):
            self.lang_open = True
            return True
        return False

    def draw_language(self):
        r = self.lang_btn_rect
        hover = r.collidepoint(pygame.mouse.get_pos())
        bg = (60, 66, 82) if hover else (44, 49, 64)
        pygame.draw.rect(self.screen, bg, r, border_radius=8)
        pygame.draw.rect(self.screen, (110, 120, 150), r, 1, border_radius=8)
        native = dict(LANGUAGES).get(self.lang, self.lang)
        txt = self.font_lang.render(native, True, (235, 238, 248))
        self.screen.blit(txt, (r.x + 10, r.y + (r.height - txt.get_height()) // 2))
        # 下拉箭头
        ax = r.right - 16
        ay = r.centery
        if self.lang_open:
            pygame.draw.polygon(self.screen, (220, 225, 240),
                                [(ax - 5, ay + 3), (ax + 5, ay + 3), (ax, ay - 4)])
        else:
            pygame.draw.polygon(self.screen, (220, 225, 240),
                                [(ax - 5, ay - 3), (ax + 5, ay - 3), (ax, ay + 4)])
        if self.lang_open:
            rects = self._lang_drop_rects()
            for i, (code, name) in enumerate(LANGUAGES):
                rr = rects[i]
                hov = rr.collidepoint(pygame.mouse.get_pos())
                base = (58, 64, 82) if hov else (40, 45, 60)
                if code == self.lang:
                    base = (74, 92, 130)
                pygame.draw.rect(self.screen, base, rr, border_radius=6)
                pygame.draw.rect(self.screen, (110, 120, 150), rr, 1, border_radius=6)
                tt = self.font_lang.render(name, True, (240, 243, 252))
                self.screen.blit(tt, (rr.x + 10, rr.y + (rr.height - tt.get_height()) // 2))
                if code == self.lang:
                    pygame.draw.circle(self.screen, (120, 220, 150),
                                       (rr.right - 14, rr.centery), 4)

    def start_level(self, idx):
        self.current_level = idx
        cfg = dict(LEVELS[idx])
        cfg.update(LEVEL_EXTRA.get(idx, {}))
        self.grid = [[None] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.selected = None
        self.score = 0
        self.state = "IDLE"
        self.swap_pair = None
        self.boss = Boss(cfg)
        self.bullets = []
        self.effects = []
        self.floaters = []
        self.combo = 0
        self.combo_show = 0.0
        self.combo_peak = 0.0
        self.time_left = cfg["time"]
        self.time_accum = 0.0
        self.game_over = False
        self.win = False

        self.shuffle_total = cfg["shuffle"]
        self.shuffle_left = cfg["shuffle"]

        # 道具：默认数量，可用本关 items 配置覆盖
        self.item_mode = None
        self.item_hover = None
        self.items = {}
        item_overrides = cfg.get("items", {})
        for d in ITEM_DEFS:
            self.items[d["id"]] = int(item_overrides.get(d["id"], d["count"]))

        self.win_overlay_y = -SCREEN_HEIGHT
        self.win_overlay_finished = False
        self.win_text_alpha = 0
        self.win_btn_alpha = 0

        # 重置最终通关界面状态
        self.all_cleared = False
        self.final_overlay_y = -SCREEN_HEIGHT
        self.final_overlay_finished = False
        self.final_text_alpha = 0
        self.final_btn_alpha = 0
        self.final_time = 0.0
        self.confetti = []

        self.init_grid()

    def revive_after_ad(self):
        cfg = LEVELS[self.current_level]
        keep_hp = self.boss.hp_target
        self.boss.hp_target = keep_hp
        self.boss.hp_current = keep_hp
        self.time_left = cfg["time"]
        self.time_accum = 0.0
        self.game_over = False
        self.win = False
        self.selected = None
        self.bullets = []
        self.effects = []
        self.floaters = []
        self.combo = 0
        self.combo_show = 0.0
        self.combo_peak = 0.0
        self.state = "IDLE"
        self.swap_pair = None
        self.item_mode = None
        self.shuffle_board()

    def init_grid(self):
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                while True:
                    tid = self.random_tile_type()
                    self.grid[row][col] = Tile(tid, row, col)
                    if tid == BOMB_TYPE or not self.would_create_match(row, col, tid):
                        break

    def shuffle_board(self):
        positions = []
        types = []
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                t = self.grid[r][c]
                if t is not None and not t.is_blocker and not t.is_bomb and not t.to_remove:
                    positions.append((r, c))
                    types.append(t.type_id)
        for _ in range(20):
            random.shuffle(types)
            ok = True
            for (r, c), tid in zip(positions, types):
                if self._would_create_after_shuffle(r, c, tid):
                    ok = False
                    break
            if ok:
                break
        for (r, c), tid in zip(positions, types):
            t = self.grid[r][c]
            t.type_id = tid
            t.is_bomb = False
            t.spawn_t = 0.0
            t.spawn_start_y = t.y - (TILE_SIZE + MARGIN) * 3
            t.y = t.spawn_start_y
        self.state = "FALL_ANIM"

    def _would_create_after_shuffle(self, row, col, tid):
        if col >= 2:
            l1 = self.grid[row][col - 1]
            l2 = self.grid[row][col - 2]
            if l1 and l2 and not l1.is_blocker and not l2.is_blocker and l1.type_id == tid and l2.type_id == tid:
                return True
        if row >= 2:
            u1 = self.grid[row - 1][col]
            u2 = self.grid[row - 2][col]
            if u1 and u2 and not u1.is_blocker and not u2.is_blocker and u1.type_id == tid and u2.type_id == tid:
                return True
        return False

    def would_create_match(self, row, col, tid):
        if col >= 2:
            l1, l2 = self.grid[row][col - 1], self.grid[row][col - 2]
            if l1 and l2 and not l1.is_blocker and not l2.is_blocker and l1.type_id == tid and l2.type_id == tid:
                return True
        if row >= 2:
            u1, u2 = self.grid[row - 1][col], self.grid[row - 2][col]
            if u1 and u2 and not u1.is_blocker and not u2.is_blocker and u1.type_id == tid and u2.type_id == tid:
                return True
        return False

    def get_tile_at(self, x, y):
        if x >= BOARD_WIDTH:
            return None
        aw = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        ah = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        gx = (BOARD_WIDTH - aw) // 2
        gy = HUD_HEIGHT + (BOARD_HEIGHT - ah) // 2
        col = (x - gx) // (TILE_SIZE + MARGIN)
        row = (y - gy) // (TILE_SIZE + MARGIN)
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            return self.grid[row][col]
        return None

    def matchable(self, t):
        return t is not None and not t.is_blocker and not t.is_bomb and not t.to_remove

    def find_matches(self):
        matches = set()
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE - 2):
                a, b, c = self.grid[row][col], self.grid[row][col + 1], self.grid[row][col + 2]
                if self.matchable(a) and self.matchable(b) and self.matchable(c) and a.type_id == b.type_id == c.type_id:
                    matches.update([(row, col), (row, col + 1), (row, col + 2)])
        for col in range(GRID_SIZE):
            for row in range(GRID_SIZE - 2):
                a, b, c = self.grid[row][col], self.grid[row + 1][col], self.grid[row + 2][col]
                if self.matchable(a) and self.matchable(b) and self.matchable(c) and a.type_id == b.type_id == c.type_id:
                    matches.update([(row, col), (row + 1, col), (row + 2, col)])
        return matches

    def damage_adjacent_blockers(self, matches):
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        damaged = set()
        for r, c in matches:
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                    t = self.grid[nr][nc]
                    if t is not None and t.is_blocker and not t.to_remove and (nr, nc) not in damaged:
                        t.take_hit()
                        damaged.add((nr, nc))

    def spawn_blocker_random(self):
        empty = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE)
                 if self.grid[r][c] is None or self.grid[r][c].to_remove]
        if not empty:
            return
        r, c = random.choice(empty)
        self.grid[r][c] = Blocker(r, c)

    def bullet_start_x(self):
        aw = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
        gx = (BOARD_WIDTH - aw) // 2
        return gx + aw + 5

    def spawn_bullets_for_matches(self, matches, mult=1.0):
        sx = self.bullet_start_x()
        for r, c in matches:
            t = self.grid[r][c]
            if t is None or t.is_blocker or t.is_bomb:
                continue
            self.bullets.append(Bullet(sx, t.y + TILE_SIZE / 2, BULLET_COLORS[t.type_id],
                                       damage=BULLET_DAMAGE * mult))

    # ===== 炸弹逻辑 =====
    def trigger_adjacent_bombs(self, matched_cells, mult=1.0):
        visited = set()
        bombs = []
        for (r, c) in matched_cells:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                        t = self.grid[nr][nc]
                        if t is not None and t.is_bomb and not t.to_remove:
                            bombs.append((nr, nc))
        for (r, c) in bombs:
            if (r, c) in visited:
                continue
            t = self.grid[r][c]
            if t is None or not t.is_bomb:
                continue
            visited.add((r, c))
            self.explode_bomb(r, c, visited, mult)

    def explode_bomb(self, r, c, visited, mult=1.0):
        bomb = self.grid[r][c]
        if bomb is None:
            return
        self.effects.append({"x": bomb.x + TILE_SIZE / 2, "y": bomb.y + TILE_SIZE / 2, "t": 0.0})
        self.score += int(30 * mult)
        # 爆炸中心自身也要清除（原匹配流程里通常已标记，这里幂等兜底；
        # 道具引爆和连锁炸弹递归时尤其需要）
        if not bomb.to_remove:
            if bomb.is_blocker:
                bomb.hits_left = 0
                bomb.flash_frame = 3
                self.score += int(10 * mult)
            bomb.start_remove()
        sx = self.bullet_start_x()
        chain = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if not (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE):
                    continue
                t = self.grid[nr][nc]
                if t is None or t.to_remove:
                    continue
                if t.is_blocker:
                    t.hits_left = 0
                    t.flash_frame = 3
                    t.start_remove()
                    self.score += int(10 * mult)
                    continue
                if t.is_bomb and (nr, nc) != (r, c):
                    chain.append((nr, nc))
                    continue
                t.start_remove()
                self.bullets.append(Bullet(sx, t.y + TILE_SIZE / 2, BOMB_BULLET_COLOR,
                                           damage=BULLET_DAMAGE * mult))
                self.score += int(10 * mult)
        for (nr, nc) in chain:
            if (nr, nc) in visited:
                continue
            visited.add((nr, nc))
            self.explode_bomb(nr, nc, visited, mult)

    def play_video_fullscreen(self):
        if not os.path.exists(VIDEO_PATH):
            print("Video not found:", VIDEO_PATH)
            self._ad_wait_no_video()
            return
        cap = cv2.VideoCapture(VIDEO_PATH)
        if not cap.isOpened():
            print("Cannot open video")
            self._ad_wait_no_video()
            return

        fps = cap.get(cv2.CAP_PROP_FPS)
        fps = fps if fps and fps > 1 else 30.0
        vclock = pygame.time.Clock()

        remaining = AD_SECONDS
        last_tick = pygame.time.get_ticks()
        finished = False

        while not finished:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit

            ok, frame = cap.read()
            if ok:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                if frame.shape[1] != SCREEN_WIDTH or frame.shape[0] != SCREEN_HEIGHT:
                    frame = cv2.resize(frame, (SCREEN_WIDTH, SCREEN_HEIGHT))
                surf = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
                self.screen.blit(surf, (0, 0))
            else:
                self.screen.fill((0, 0, 0))

            now = pygame.time.get_ticks()
            elapsed = (now - last_tick) / 1000.0
            if elapsed >= 1.0:
                last_tick = now
                remaining -= 1
                if remaining <= 0:
                    remaining = 0
                    finished = True

            ctext = self.font_big.render(self.t("ad_countdown", n=remaining), True, (255, 255, 255))
            bg = pygame.Surface((ctext.get_width() + 30, ctext.get_height() + 16), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 160))
            self.screen.blit(bg, (20, 20))
            self.screen.blit(ctext, (35, 28))

            tip = self.font_small.render(self.t("ad_skip"), True, (220, 220, 220))
            self.screen.blit(tip, tip.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30)))

            pygame.display.flip()
            vclock.tick_busy_loop(max(1, int(fps)))

        cap.release()

    def _ad_wait_no_video(self):
        remaining = AD_SECONDS
        last_tick = pygame.time.get_ticks()
        while remaining > 0:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
            self.screen.fill((0, 0, 0))
            now = pygame.time.get_ticks()
            if (now - last_tick) / 1000.0 >= 1.0:
                last_tick = now
                remaining -= 1
            ctext = self.font_big.render(self.t("ad_countdown", n=remaining), True, (255, 255, 255))
            self.screen.blit(ctext, ctext.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
            pygame.display.flip()
            self.clock.tick(30)

    # ===== 右侧道具 =====
    def select_item(self, item_id):
        if self.game_over or self.win or self.all_cleared:
            return
        if self.items.get(item_id, 0) <= 0:
            return
        if item_id == "time":
            self.use_time_item()
            return
        # 选格类道具只在棋盘静止时进入瞄准
        if self.state != "IDLE":
            return
        self.selected = None
        self.item_mode = None if self.item_mode == item_id else item_id

    def use_time_item(self):
        self.items["time"] -= 1
        self.time_left += TIME_ITEM_BONUS
        self.add_floater(self.t("time_bonus", n=TIME_ITEM_BONUS),
                         (SCREEN_WIDTH // 2, HUD_HEIGHT + 34),
                         (120, 240, 160), big=True)

    def use_item_on_tile(self, tile):
        """瞄准模式下点击棋盘格；返回是否成功消耗道具。"""
        item_id = self.item_mode
        if item_id is None or tile is None or tile.to_remove:
            return False

        if item_id == "bomb":
            self.items["bomb"] -= 1
            self.item_mode = None
            self.explode_bomb(tile.row, tile.col, set(), 1.0)
            self.state = "REMOVE_ANIM"
            return True

        if item_id == "clear":
            if tile.is_blocker or tile.is_bomb:
                self.add_floater(self.t("invalid"),
                                 (tile.x + TILE_SIZE / 2, tile.y - 10),
                                 (255, 120, 120))
                return False
            self.items["clear"] -= 1
            self.item_mode = None
            tile.start_remove()
            self.state = "REMOVE_ANIM"
            return True

        return False

    def handle_r_press(self):
        if self.game_over:
            self.play_video_fullscreen()
            self.revive_after_ad()
        elif self.win:
            return
        else:
            if self.shuffle_left <= 0:
                return
            self.shuffle_left -= 1
            self.shuffle_board()

    def handle_click(self, x, y):
        # 右上角语言选择器优先（任何界面都可切换）
        if self.handle_language_click((x, y)):
            return
        if self.menu_state == "MENU":
            for rect, action in self.menu_buttons:
                if rect.collidepoint(x, y):
                    if action == "continue":
                        self.menu_state = "PLAY"
                    elif action == "levels":
                        self.menu_state = "LEVEL_SELECT"
                    elif action == "quit":
                        pygame.event.post(pygame.event.Event(pygame.QUIT))
                    return
            return
        if self.menu_state == "LEVEL_SELECT":
            if self.back_rect.collidepoint(x, y):
                self.menu_state = "MENU"
                return
            for i, rect in enumerate(self.level_rects):
                if rect.collidepoint(x, y) and self.unlocked[i]:
                    self.start_level(i)
                    self.menu_state = "PLAY"
                    return
            return

        # ===== 最终通关界面：只响应关闭按钮 =====
        if self.all_cleared:
            if self.final_overlay_finished and self.close_btn_rect.collidepoint(x, y):
                pygame.event.post(pygame.event.Event(pygame.QUIT))
            return

        if self.win and self.win_overlay_finished:
            if self.next_btn_rect.collidepoint(x, y):
                nxt = self.current_level + 1
                if nxt < len(LEVELS):
                    self.unlocked[nxt] = True
                    self.start_level(nxt)
                else:
                    self.start_final_screen()
            return

        if self.game_over:
            if self.revive_btn_rect.collidepoint(x, y):
                self.handle_r_press()
            return
        if self.win or self.state != "IDLE":
            return
        for i, d in enumerate(ITEM_DEFS):
            if self.item_rects[i].collidepoint(x, y):
                self.select_item(d["id"])
                return
        if self.btn_rect.collidepoint(x, y):
            self.handle_r_press()
            return
        tile = self.get_tile_at(x, y)

        # 道具瞄准模式优先：炸弹可点炸弹/障碍，清除由内部判断合法性
        if self.item_mode is not None:
            if tile is not None:
                self.use_item_on_tile(tile)
            else:
                self.item_mode = None
            return

        if tile is None or tile.is_blocker or tile.is_bomb:
            self.selected = None
            return
        if self.selected is None:
            self.selected = tile
        elif self.selected == tile:
            self.selected = None
        else:
            if abs(self.selected.row - tile.row) + abs(self.selected.col - tile.col) == 1:
                self.start_swap(self.selected, tile)
                self.selected = None
            else:
                self.selected = tile

    def start_swap(self, t1, t2):
        self.combo = 0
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

    def combo_multiplier(self):
        """当前连击对应的伤害/得分倍率：第 1 层 x1，每多一层 +0.5，封顶。"""
        return min(COMBO_MAX_MULT, 1.0 + COMBO_STEP * max(0, self.combo - 1))

    def add_floater(self, text, pos, color, big=False):
        """在 BOSS 附近生成一条上浮提示；相同文字短时间内去重，避免刷屏。"""
        for f in self.floaters:
            if f["text"] == text and f["t"] < 0.3:
                return
        self.floaters.append({
            "text": text, "x": pos[0], "y": pos[1], "color": color,
            "t": 0.0, "life": 0.9, "big": big,
        })

    def resolve_matches(self, matches):
        self.combo += 1
        mult = self.combo_multiplier()
        self.combo_show = COMBO_SHOW_TIME
        self.combo_peak = max(self.combo_peak, mult)
        self.spawn_bullets_for_matches(matches, mult)
        self.damage_adjacent_blockers(matches)
        self.score += int(len(matches) * 10 * mult)
        for r, c in matches:
            self.grid[r][c].start_remove()
        self.trigger_adjacent_bombs(matches, mult)
        self.state = "REMOVE_ANIM"

    def check_matches(self):
        matches = self.find_matches()
        if not matches:
            t1, t2 = self.swap_pair
            self.swap_back(t1, t2)
            return
        self.resolve_matches(matches)

    def remove_finish(self):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                t = self.grid[r][c]
                if t and t.to_remove and t.remove_t >= 1.0:
                    self.grid[r][c] = None
        self.apply_gravity()

    def apply_gravity(self):
        self.state = "FALL_ANIM"
        for col in range(GRID_SIZE):
            tiles = [self.grid[r][col] for r in range(GRID_SIZE) if self.grid[r][col] is not None]
            for r in range(GRID_SIZE):
                self.grid[r][col] = None
            new_r = GRID_SIZE - 1
            for t in reversed(tiles):
                self.grid[new_r][col] = t
                t.start_move(new_r, col)
                new_r -= 1
            while new_r >= 0:
                nt = Tile(self.random_tile_type(), new_r, col)
                nt.start_spawn()
                self.grid[new_r][col] = nt
                new_r -= 1

    # ===== 最终通关界面：初始化 =====
    def start_final_screen(self):
        self.all_cleared = True
        self.win = False
        self.game_over = False
        self.selected = None
        self.bullets = []
        self.effects = []
        self.state = "IDLE"
        self.swap_pair = None

        self.final_overlay_y = -SCREEN_HEIGHT
        self.final_overlay_finished = False
        self.final_text_alpha = 0
        self.final_btn_alpha = 0
        self.final_time = 0.0
        self.close_btn_hover = False

        # 彩花从屏幕上方起始，之后自然往下飘落
        self.confetti = []
        for _ in range(150):
            cx = random.uniform(-20.0, SCREEN_WIDTH + 20.0)
            cy = random.uniform(-SCREEN_HEIGHT, -10.0)
            self.confetti.append(Confetti(cx, cy))

    def update_state(self, dt):
        if self.menu_state != "PLAY":
            return

        # ===== 最终通关界面更新 =====
        if self.all_cleared:
            self.final_time += dt
            if not self.final_overlay_finished:
                self.final_overlay_y += self.final_overlay_speed * dt
                if self.final_overlay_y >= 0:
                    self.final_overlay_y = 0
                    self.final_overlay_finished = True
            else:
                if self.final_text_alpha < 255:
                    self.final_text_alpha = min(255, self.final_text_alpha + dt * 400)
                if self.final_btn_alpha < 255:
                    self.final_btn_alpha = min(255, self.final_btn_alpha + dt * 300)
            for p in self.confetti:
                p.update(dt)
            return

        if self.win:
            if not self.win_overlay_finished:
                self.win_overlay_y += self.win_overlay_speed * dt
                if self.win_overlay_y >= 0:
                    self.win_overlay_y = 0
                    self.win_overlay_finished = True
            else:
                if self.win_text_alpha < 255:
                    self.win_text_alpha = min(255, self.win_text_alpha + dt * 400)
                if self.win_btn_alpha < 255:
                    self.win_btn_alpha = min(255, self.win_btn_alpha + dt * 300)
            return

        if not self.game_over:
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

        for e in self.effects:
            e["t"] += dt
        self.effects = [e for e in self.effects if e["t"] < 0.4]

        for f in self.floaters:
            f["t"] += dt
            f["y"] -= 34 * dt
        self.floaters = [f for f in self.floaters if f["t"] < f["life"]]

        if self.combo_show > 0:
            self.combo_show -= dt

        if not self.game_over:
            self.boss.update(dt, self.bullets)
            self.boss.blocker_timer += dt
            if self.boss.blocker_timer >= self.boss.cfg["block_int"]:
                self.boss.blocker_timer = 0.0
                self.spawn_blocker_random()

        if self.boss.hp_target <= 0:
            self.win = True
            self.bullets = []
            return

        boss_rect = self.boss.get_rect()
        for b in self.bullets:
            b.update()
            br = pygame.Rect(b.x - BULLET_RADIUS, b.y - BULLET_RADIUS, BULLET_RADIUS * 2, BULLET_RADIUS * 2)
            if br.colliderect(boss_rect):
                b.alive = False
                result = self.boss.take_damage(b.damage, b.color)
                cx = self.boss.x + self.boss.w / 2
                if result["weak"]:
                    self.add_floater(
                        self.t("weak"), (cx, self.boss.y - 16),
                        BULLET_COLORS[self.boss.weak_color], big=True)
                if result["armor_broken"]:
                    self.add_floater(
                        self.t("armor_broken"), (cx, self.boss.y + self.boss.h + 16),
                        ARMOR_BAR_COLOR, big=False)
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
            if not any(t.to_remove and t.remove_t < 1.0 for t in all_tiles):
                self.remove_finish()
        elif self.state == "FALL_ANIM":
            if not any(t.is_animating() for t in all_tiles):
                m = self.find_matches()
                if m:
                    self.resolve_matches(m)
                else:
                    self.state = "IDLE"

    def draw_effects(self):
        for e in self.effects:
            p = e["t"] / 0.4
            r = int(20 + 60 * p)
            alpha = int(200 * (1 - p))
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 140, 40, alpha), (r, r), r, 4)
            self.screen.blit(s, (e["x"] - r, e["y"] - r))

    def draw_floaters(self):
        for f in self.floaters:
            p = f["t"] / f["life"]
            alpha = int(255 * (1 - p))
            font = self.font_mid if f["big"] else self.font_small
            txt = font.render(f["text"], True, f["color"])
            txt.set_alpha(alpha)
            self.screen.blit(txt, txt.get_rect(center=(f["x"], f["y"])))

    def draw_boss_status(self):
        cx = (BOSS_AREA_LEFT + BOSS_AREA_RIGHT) / 2
        # 弱点颜色提示
        if self.boss.weak_color is not None:
            txt = self.font_tiny.render(
                self.t("weak_label", color=self.color_name(self.boss.weak_color)), True,
                BULLET_COLORS[self.boss.weak_color])
            self.screen.blit(txt, txt.get_rect(center=(cx, BOSS_AREA_BOTTOM + 14)))
        # 连击倍率（combo>=2 才显示，带脉冲与淡出）
        if self.combo >= 2 and self.combo_show > 0:
            mult = self.combo_multiplier()
            alpha = int(255 * min(1.0, self.combo_show / 0.4))
            scale = 1.0 + 0.12 * math.sin(pygame.time.get_ticks() / 90.0)
            txt = self.font_mid.render(self.t("combo", mult=f"{mult:g}"), True, (255, 220, 90))
            txt.set_alpha(alpha)
            w = max(1, int(txt.get_width() * scale))
            h = max(1, int(txt.get_height() * scale))
            txt = pygame.transform.smoothscale(txt, (w, h))
            self.screen.blit(txt, txt.get_rect(center=(cx, BOSS_AREA_BOTTOM + 40)))

    def draw_hud(self):
        pygame.draw.rect(self.screen, COLOR_HUD, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
        pygame.draw.line(self.screen, COLOR_DIVIDER, (0, HUD_HEIGHT), (SCREEN_WIDTH, HUD_HEIGHT), 3)
        tc = (255, 80, 80) if self.time_left <= 10 else (255, 255, 255)
        ts = self.font_big.render(f"{self.time_left}", True, tc)
        self.screen.blit(ts, ts.get_rect(center=(SCREEN_WIDTH // 2, HUD_HEIGHT // 2)))
        self.screen.blit(self.font_small.render(self.t("score", n=self.score), True, (255, 255, 255)),
                         (20, HUD_HEIGHT // 2 - 10))
        lv = self.font_small.render(
            self.t("level", cur=self.current_level + 1, total=len(LEVELS)), True, (255, 220, 120))
        self.screen.blit(lv, lv.get_rect(right=SCREEN_WIDTH - 132,
                                         centery=HUD_HEIGHT // 2 - 10))

    def draw_items(self):
        title = self.font_small.render(self.t("items"), True, (225, 225, 235))
        self.screen.blit(title, (ITEM_PANEL_X, ITEM_FIRST_Y - 28))

        if not hasattr(self, "_bomb_icon"):
            self._bomb_icon = None
            if bomb_img is not None:
                try:
                    self._bomb_icon = pygame.transform.smoothscale(bomb_img, (34, 34))
                except Exception:
                    self._bomb_icon = None

        for i, d in enumerate(ITEM_DEFS):
            rect = self.item_rects[i]
            count = self.items.get(d["id"], 0)
            enabled = count > 0 and self.state == "IDLE" and not self.game_over and not self.win
            selected = self.item_mode == d["id"]
            hover = self.item_hover == i and enabled

            if selected:
                bg = (255, 186, 74)
            elif hover:
                bg = COLOR_BTN_HOVER
            elif enabled:
                bg = COLOR_BTN
            else:
                bg = COLOR_BTN_DISABLED
            pygame.draw.rect(self.screen, bg, rect, border_radius=10)
            border = (255, 255, 255) if selected else (96, 96, 118)
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=10)

            cx, cy = rect.x + 28, rect.centery
            if d["id"] == "bomb":
                if self._bomb_icon is not None:
                    self.screen.blit(self._bomb_icon,
                                     self._bomb_icon.get_rect(center=(cx, cy)))
                else:
                    pygame.draw.circle(self.screen, (55, 55, 68), (cx, cy), 15)
                    pygame.draw.circle(self.screen, (255, 180, 80), (cx + 6, cy - 8), 4)
            elif d["id"] == "clear":
                pygame.draw.circle(self.screen, (120, 205, 130), (cx, cy), 15)
                pygame.draw.line(self.screen, (255, 255, 255),
                                 (cx - 7, cy - 7), (cx + 7, cy + 7), 3)
                pygame.draw.line(self.screen, (255, 255, 255),
                                 (cx + 7, cy - 7), (cx - 7, cy + 7), 3)
            else:
                pygame.draw.circle(self.screen, (120, 170, 235), (cx, cy), 15, 3)
                pygame.draw.line(self.screen, (255, 255, 255),
                                 (cx, cy), (cx, cy - 8), 2)
                pygame.draw.line(self.screen, (255, 255, 255),
                                 (cx, cy), (cx + 7, cy + 3), 2)

            name_col = (255, 255, 255) if enabled else (150, 150, 162)
            name = self.font_tiny.render(self.t(d["name"]), True, name_col)
            self.screen.blit(name, (rect.x + 54, rect.y + 9))
            cnt_col = (255, 226, 150) if count > 0 else (140, 140, 152)
            cnt = self.font_small.render(f"x{count}", True, cnt_col)
            self.screen.blit(cnt, (rect.x + 54, rect.y + 32))
            key = self.font_tiny.render(str(i + 1), True, (190, 190, 205))
            self.screen.blit(key, (rect.right - 18, rect.y + 7))

        # 瞄准提示 + 悬停范围
        if self.item_mode is not None:
            msg = self.t("aim_hint")
            s = self.font_tiny.render(msg, True, (255, 220, 150))
            self.screen.blit(s, (ITEM_PANEL_X,
                                 ITEM_FIRST_Y + 3 * (ITEM_BTN_H + ITEM_BTN_GAP) + 8))
            tile = self.get_tile_at(self.mouse_pos[0], self.mouse_pos[1])
            if tile is not None:
                if self.item_mode == "bomb":
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            rr, cc = tile.row + dr, tile.col + dc
                            if 0 <= rr < GRID_SIZE and 0 <= cc < GRID_SIZE:
                                t = self.grid[rr][cc]
                                if t is not None:
                                    pygame.draw.rect(
                                        self.screen, (255, 96, 96),
                                        pygame.Rect(t.x, t.y, TILE_SIZE, TILE_SIZE),
                                        3, border_radius=8)
                else:
                    pygame.draw.rect(
                        self.screen, (255, 255, 255),
                        pygame.Rect(tile.x, tile.y, TILE_SIZE, TILE_SIZE),
                        3, border_radius=8)

    def draw(self):
        self.screen.fill(COLOR_BG)
        if self.menu_state == "PLAY":
            self.draw_hud()
            pygame.draw.rect(self.screen, COLOR_PANEL,
                             (BOARD_WIDTH, HUD_HEIGHT, SCREEN_WIDTH - BOARD_WIDTH, SCREEN_HEIGHT - HUD_HEIGHT))
            pygame.draw.line(self.screen, COLOR_DIVIDER, (BOARD_WIDTH, HUD_HEIGHT), (BOARD_WIDTH, SCREEN_HEIGHT), 3)
            pygame.draw.line(self.screen, COLOR_DIVIDER, (700, HUD_HEIGHT), (700, SCREEN_HEIGHT), 3)
            aw = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
            ah = GRID_SIZE * TILE_SIZE + (GRID_SIZE - 1) * MARGIN
            gx = (BOARD_WIDTH - aw) // 2 - 10
            gy = HUD_HEIGHT + (BOARD_HEIGHT - ah) // 2 - 10
            pygame.draw.rect(self.screen, COLOR_GRID_BG, (gx, gy, aw + 20, ah + 20), border_radius=15)
            pygame.draw.rect(self.screen, (60, 60, 80), (gx, gy, aw + 20, ah + 20), 2, border_radius=15)
            for r in range(GRID_SIZE):
                for c in range(GRID_SIZE):
                    t = self.grid[r][c]
                    if t:
                        t.draw(self.screen, selected=(t is self.selected and self.state == "IDLE"
                                                        and not self.game_over and not self.win))
            self.boss.draw(self.screen)
            for b in self.bullets:
                b.draw(self.screen)
            self.draw_effects()
            self.draw_floaters()
            self.draw_boss_status()

            r_color = COLOR_BTN_DISABLED if self.shuffle_left <= 0 else (COLOR_BTN_HOVER if self.btn_hover else COLOR_BTN)
            pygame.draw.rect(self.screen, r_color, self.btn_rect, border_radius=10)
            pygame.draw.rect(self.screen, (255, 255, 255), self.btn_rect, 2, border_radius=10)
            bt = self.font_small.render("R", True, (255, 255, 255))
            self.screen.blit(bt, bt.get_rect(center=self.btn_rect.center))
            hint = self.font_small.render(self.t("shuffle", n=self.shuffle_left), True, (200, 200, 200))
            self.screen.blit(hint, hint.get_rect(center=(self.btn_rect.centerx, self.btn_rect.bottom + 18)))

            self.draw_items()

            if self.item_mode is None:
                tip = self.font_tiny.render(self.t("bomb_tip"), True, (170, 170, 180))
                self.screen.blit(tip, tip.get_rect(center=(850, SCREEN_HEIGHT - 25)))

            if self.game_over:
                ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                ov.fill((0, 0, 0, 170))
                self.screen.blit(ov, (0, 0))
                m = self.font_big.render(self.t("time_up"), True, (255, 100, 100))
                self.screen.blit(m, m.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60)))
                pygame.draw.rect(self.screen,
                                 COLOR_BTN_HOVER if self.revive_hover else COLOR_BTN,
                                 self.revive_btn_rect, border_radius=12)
                pygame.draw.rect(self.screen, (255, 255, 255), self.revive_btn_rect, 2, border_radius=12)
                rb = self.font_mid.render(f"R  {self.t('watch_ad')}", True, (255, 255, 255))
                self.screen.blit(rb, rb.get_rect(center=self.revive_btn_rect.center))
                s = self.font_small.render(self.t("ad_continue"), True, (200, 200, 200))
                self.screen.blit(s, s.get_rect(center=(SCREEN_WIDTH // 2, self.revive_btn_rect.bottom + 24)))
                s2 = self.font_small.render(self.t("esc_menu"), True, (200, 200, 200))
                self.screen.blit(s2, s2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)))

            if self.win:
                black_sheet = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                black_sheet.fill((0, 0, 0, 255))
                self.screen.blit(black_sheet, (0, self.win_overlay_y))

                if self.win_overlay_finished:
                    title = self.font_big.render(self.t("you_win"), True, (255, 215, 0))
                    title.set_alpha(self.win_text_alpha)
                    self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40)))

                    btn_color = (110, 160, 230) if self.next_btn_hover else (80, 130, 200)
                    btn_surface = pygame.Surface((self.next_btn_rect.w, self.next_btn_rect.h), pygame.SRCALPHA)
                    pygame.draw.rect(btn_surface, (*btn_color, self.win_btn_alpha), btn_surface.get_rect(), border_radius=14)
                    pygame.draw.rect(btn_surface, (255, 255, 255, self.win_btn_alpha), btn_surface.get_rect(), 3, border_radius=14)
                    # 最后一关的按钮改成 FINISH，提示这是终点
                    is_last = (self.current_level == len(LEVELS) - 1)
                    label = self.t("finish") if is_last else self.t("next_level")
                    nb = self.font_mid.render(label, True, (255, 255, 255))
                    nb.set_alpha(self.win_btn_alpha)
                    btn_surface.blit(nb, nb.get_rect(center=(self.next_btn_rect.w // 2, self.next_btn_rect.h // 2)))
                    self.screen.blit(btn_surface, self.next_btn_rect)

            # ===== 最终通关界面绘制（覆盖在最上层） =====
            if self.all_cleared:
                self.draw_final_screen()

        elif self.menu_state == "MENU":
            self._draw_main_menu()
        else:
            self._draw_level_select()
        self.draw_language()
        pygame.display.flip()

    def draw_final_screen(self):
        # 渐变幕布从上方落下（与 next level 遮罩同一套动画）
        self.screen.blit(self.final_bg, (0, self.final_overlay_y))
        if not self.final_overlay_finished:
            return

        # 彩花：在幕布之上、文字之下
        for p in self.confetti:
            p.draw(self.screen)

        # 半透明面板，保证文字可读
        panel = pygame.Surface((720, 340), pygame.SRCALPHA)
        pygame.draw.rect(panel, (0, 0, 0, 130), panel.get_rect(), border_radius=22)
        pygame.draw.rect(panel, (255, 215, 0, 80), panel.get_rect(), 2, border_radius=22)
        self.screen.blit(panel, (SCREEN_WIDTH // 2 - 360, 80))

        # 渐变标题 + 轻微脉动
        pulse = 1.0 + 0.03 * math.sin(self.final_time * 2.2)
        title = render_gradient_text(self.t("final_title"), self.font_huge, (255, 248, 190), (255, 165, 30))
        tw = max(1, int(title.get_width() * pulse))
        th = max(1, int(title.get_height() * pulse))
        title = pygame.transform.smoothscale(title, (tw, th))
        title.set_alpha(self.final_text_alpha)
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 150)))

        sub = self.font_mid.render(self.t("final_sub", n=len(LEVELS)), True, (225, 225, 235))
        sub.set_alpha(self.final_text_alpha)
        self.screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 210)))

        pygame.draw.line(self.screen, (120, 120, 150),
                         (SCREEN_WIDTH // 2 - 200, 240), (SCREEN_WIDTH // 2 + 200, 240), 2)

        sc = self.font_small.render(self.t("final_score", n=self.score), True, (255, 230, 140))
        sc.set_alpha(self.final_text_alpha)
        self.screen.blit(sc, sc.get_rect(center=(SCREEN_WIDTH // 2, 268)))

        thanks = self.font_small.render(self.t("thanks"), True, (190, 190, 205))
        thanks.set_alpha(self.final_text_alpha)
        self.screen.blit(thanks, thanks.get_rect(center=(SCREEN_WIDTH // 2, 300)))

        # 关闭按钮
        btn_color = (110, 160, 230) if self.close_btn_hover else (80, 130, 200)
        bs = pygame.Surface((self.close_btn_rect.w, self.close_btn_rect.h), pygame.SRCALPHA)
        pygame.draw.rect(bs, (*btn_color, self.final_btn_alpha), bs.get_rect(), border_radius=14)
        pygame.draw.rect(bs, (255, 255, 255, self.final_btn_alpha), bs.get_rect(), 3, border_radius=14)
        cb = self.font_mid.render(self.t("close_game"), True, (255, 255, 255))
        cb.set_alpha(self.final_btn_alpha)
        bs.blit(cb, cb.get_rect(center=(self.close_btn_rect.w // 2, self.close_btn_rect.h // 2)))
        self.screen.blit(bs, self.close_btn_rect)

    def _draw_main_menu(self):
        self.screen.fill(COLOR_MENU_BG)
        title = self.font_big.render(self.t("menu_title"), True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 120)))
        self.menu_buttons = []
        y = 220
        for action, key in [("continue", "menu_continue"), ("levels", "menu_levels"), ("quit", "menu_quit")]:
            rect = pygame.Rect(SCREEN_WIDTH // 2 - 160, y, 320, 60)
            pygame.draw.rect(self.screen, COLOR_BTN_HOVER if self.menu_hover == action else COLOR_BTN, rect, border_radius=12)
            pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=12)
            t = self.font_mid.render(self.t(key), True, (255, 255, 255))
            self.screen.blit(t, t.get_rect(center=rect.center))
            self.menu_buttons.append((rect, action))
            y += 90

    def _draw_level_select(self):
        self.screen.fill(COLOR_MENU_BG)
        title = self.font_big.render(self.t("level_select_title"), True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 60)))
        cols = 5
        cw, ch, gx, gy = 120, 80, 30, 25
        total = cols * cw + (cols - 1) * gx
        sx = (SCREEN_WIDTH - total) // 2
        sy = 140
        self.level_rects = []
        for i in range(len(LEVELS)):
            r, c = i // cols, i % cols
            rect = pygame.Rect(sx + c * (cw + gx), sy + r * (ch + gy), cw, ch)
            self.level_rects.append(rect)
            unlocked = self.unlocked[i]
            hover = unlocked and self.menu_hover == f"lv{i}"
            color = COLOR_BTN_DISABLED if not unlocked else (COLOR_BTN_HOVER if hover else COLOR_BTN)
            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=10)
            t = self.font_mid.render(f"{i + 1}", True, (120, 120, 130) if not unlocked else (255, 255, 255))
            self.screen.blit(t, t.get_rect(center=rect.center))
        self.back_rect = pygame.Rect(SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT - 90, 240, 50)
        pygame.draw.rect(self.screen, COLOR_BTN_HOVER if self.menu_hover == "back" else COLOR_BTN, self.back_rect, border_radius=10)
        pygame.draw.rect(self.screen, (255, 255, 255), self.back_rect, 2, border_radius=10)
        t = self.font_small.render(self.t("back"), True, (255, 255, 255))
        self.screen.blit(t, t.get_rect(center=self.back_rect.center))

    def _menu_hit_test(self, mx, my):
        self.menu_hover = None
        if self.menu_state == "MENU":
            for rect, action in self.menu_buttons:
                if rect.collidepoint(mx, my):
                    self.menu_hover = action
                    return
        elif self.menu_state == "LEVEL_SELECT":
            if self.back_rect.collidepoint(mx, my):
                self.menu_hover = "back"
                return
            for i, rect in enumerate(self.level_rects):
                if rect.collidepoint(mx, my) and self.unlocked[i]:
                    self.menu_hover = f"lv{i}"
                    return

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            mx, my = pygame.mouse.get_pos()
            self.mouse_pos = (mx, my)
            if self.menu_state == "PLAY":
                self.btn_hover = self.btn_rect.collidepoint(mx, my)
                self.revive_hover = self.revive_btn_rect.collidepoint(mx, my)
                self.next_btn_hover = self.next_btn_rect.collidepoint(mx, my) if (self.win and self.win_overlay_finished) else False
                self.close_btn_hover = self.close_btn_rect.collidepoint(mx, my) if self.all_cleared else False
                self.item_hover = None
                for i, r in enumerate(self.item_rects):
                    if r.collidepoint(mx, my):
                        self.item_hover = i
                        break
            else:
                self._menu_hit_test(mx, my)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # 道具瞄准中：Esc 先取消瞄准，不退出
                        if self.menu_state == "PLAY" and self.item_mode is not None:
                            self.item_mode = None
                        elif self.menu_state == "PLAY":
                            self.menu_state = "MENU"
                        elif self.menu_state == "MENU":
                            self.menu_state = "PLAY"
                        else:
                            self.menu_state = "MENU"
                    elif event.key == pygame.K_r:
                        if self.menu_state == "PLAY" and not self.win and not self.all_cleared:
                            self.handle_r_press()
                    elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        if self.menu_state == "PLAY" and self.state == "IDLE":
                            idx = event.key - pygame.K_1
                            if 0 <= idx < len(ITEM_DEFS):
                                self.select_item(ITEM_DEFS[idx]["id"])
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos[0], event.pos[1])
            self.update_state(dt)
            self.draw()
        pygame.quit()


if __name__ == "__main__":
    game = Match3Game()
    game.run()
