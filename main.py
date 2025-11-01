#!/usr/bin/env python3
"""
Tower Defense Game - Python/Pygame Version
Converted from JavaScript original
"""

import pygame
import sys
import math
import random
from typing import List, Dict, Set, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
CANVAS_WIDTH = 900
CANVAS_HEIGHT = 600
SIDEBAR_WIDTH = 220
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (30, 31, 38)
DARKER_GRAY = (43, 45, 55)
LIGHT_GRAY = (238, 238, 238)
PATH_DARK = (79, 61, 26)
PATH_LIGHT = (107, 85, 40)

# Rarity colors
RARITY_COLORS = {
    'common': (176, 176, 176),
    'uncommon': (95, 216, 95),
    'rare': (79, 160, 255),
    'epic': (255, 71, 71),
    'godly': (255, 121, 198),
    'legendary': (255, 215, 0),
    'mythical': (255, 20, 147),
    'crystal': (255, 255, 200),
    'astral': (150, 255, 255),
    'exclusive': (180, 120, 255),
    'op': (255, 0, 0)  # Bright red for OP tier
}

class GameState(Enum):
    MENU = "menu"
    CRATE_BASIC = "crate_basic"
    CRATE_ADVANCED = "crate_advanced"
    CRATE_ELITE = "crate_elite"
    CRATE_HALLOWEEN = "crate_halloween"
    CRATE_CRYSTAL = "crate_crystal"
    CRATE_ASTRAL = "crate_astral"
    CRATE_ADMIN = "crate_admin"
    INVENTORY = "inventory"
    PLAYING = "playing"
    GAME_OVER = "game_over"

@dataclass
class Difficulty:
    lives: int
    money: int
    enemy_hp_base: int
    enemy_speed: int
    spawn_interval: int
    waves: int
    path: List[Tuple[int, int]]

# Difficulty configurations
DIFFICULTIES = {
    'easy': Difficulty(
        lives=30, money=150, enemy_hp_base=50, enemy_speed=55,
        spawn_interval=1400, waves=20,
        path=[(0, 100), (120, 100), (120, 560), (280, 560), (280, 60),
              (480, 60), (480, 560), (650, 560), (650, 100), (820, 100),
              (820, 450), (900, 450)]
    ),
    'medium': Difficulty(
        lives=25, money=130, enemy_hp_base=100, enemy_speed=65,
        spawn_interval=1100, waves=30,
        path=[(0, 200), (150, 200), (150, 520), (350, 520), (350, 80),
              (620, 80), (620, 420), (760, 420), (760, 250), (900, 250)]
    ),
    'hard': Difficulty(
        lives=20, money=120, enemy_hp_base=150, enemy_speed=75,
        spawn_interval=900, waves=40,
        path=[(0, 300), (180, 300), (180, 120), (400, 120), (400, 480),
              (700, 480), (700, 250), (900, 250)]
    ),
    'insane': Difficulty(
        lives=15, money=100, enemy_hp_base=250, enemy_speed=85,
        spawn_interval=700, waves=50,
        path=[(0, 150), (200, 150), (200, 450), (500, 450), (500, 100),
              (750, 100), (750, 350), (900, 350)]
    ),
    'impossible': Difficulty(
        lives=10, money=80, enemy_hp_base=400, enemy_speed=95,
        spawn_interval=500, waves=60,
        path=[(0, 250), (300, 250), (300, 400), (600, 400), (600, 150), (900, 150)]
    )
}

@dataclass
class EnemyType:
    hp_mult: float
    speed_mult: float
    color: Tuple[int, int, int]
    radius: int
    boss: bool = False

ENEMY_TYPES = {
    'cockroach': EnemyType(1.0, 1.6, (198, 140, 83), 10),
    'grasshopper': EnemyType(1.6, 1.0, (100, 194, 88), 14),
    'ladybug': EnemyType(3.5, 0.6, (217, 65, 65), 16),
    'rat': EnemyType(18.0, 0.9, (136, 136, 136), 24, True)
}

@dataclass
class CrateEntry:
    name: str
    chance: float
    rarity: str

# Basic crate probability table
BASIC_CRATE_TABLE = [
    CrateEntry('tomato', 30, 'common'),
    CrateEntry('cactus', 25, 'common'),
    CrateEntry('bamboo', 19.9, 'uncommon'),
    CrateEntry('money tree', 10, 'uncommon'),
    CrateEntry('carrot', 10, 'uncommon'),
    CrateEntry('blueberry', 5, 'rare'),
    CrateEntry('watermelon', 1, 'epic'),
    CrateEntry('sunflower', 1, 'epic'),
    CrateEntry('lazer plant', 1, 'epic'),
    CrateEntry('Bloodvine', 0.1, 'godly')
]

# Advanced crate probability table
ADVANCED_CRATE_TABLE = [
    CrateEntry('pomegranate', 30, 'common'),
    CrateEntry('rose trap', 20, 'uncommon'),
    CrateEntry('pumpkin', 20, 'uncommon'),
    CrateEntry('venus fly trap', 13, 'uncommon'),
    CrateEntry('durian', 10, 'uncommon'),
    CrateEntry('daisy', 5, 'rare'),
    CrateEntry('potshade', 1.5, 'epic'),
    CrateEntry('garden mirror', 0.3, 'godly'),
    CrateEntry('lucky clover', 0.15, 'godly'),
    CrateEntry('beehive', 0.04, 'legendary'),
    CrateEntry('ancient willow', 0.01, 'mythical')
]

# Elite crate probability table - High-tier plants with variety of rarities
ELITE_CRATE_TABLE = [
    CrateEntry('dragon fruit', 24, 'rare'),
    CrateEntry('phoenix palm', 21, 'rare'),
    CrateEntry('thunder bloom', 17, 'epic'),
    CrateEntry('ice crystal', 14, 'epic'),
    CrateEntry('fire lotus', 11, 'epic'),
    CrateEntry('storm sage', 4.5, 'godly'),
    CrateEntry('titan root', 2.4, 'godly'),
    CrateEntry('world tree', 0.35, 'legendary'),
    CrateEntry('void seed', 0.09, 'legendary'),
    CrateEntry('eternal bloom', 0.006, 'mythical')
]

# Halloween crate probability table - Themed plants with standard rarities
HALLOWEEN_CRATE_TABLE = [
    CrateEntry('ghost pepper', 25, 'common'),
    CrateEntry('witch hazel', 20, 'uncommon'),
    CrateEntry('vampire vine', 18, 'uncommon'),
    CrateEntry('skeleton flower', 15, 'rare'),
    CrateEntry('zombie moss', 12, 'rare'),
    CrateEntry('pumpkin king', 5, 'epic'),
    CrateEntry('haunted oak', 3, 'epic'),
    CrateEntry('spirit bloom', 1.5, 'godly'),
    CrateEntry('dark willow', 0.4, 'legendary'),
    CrateEntry('nightmare rose', 0.1, 'mythical')
]

# Crystal crate probability table - OP plants like astral tier
CRYSTAL_CRATE_TABLE = [
    CrateEntry('crystal guardian', 20, 'legendary'),
    CrateEntry('diamond rose', 18, 'legendary'),
    CrateEntry('sapphire vine', 15, 'legendary'),
    CrateEntry('emerald oak', 12, 'mythical'),
    CrateEntry('ruby cannon', 10, 'mythical'),
    CrateEntry('amethyst storm', 8, 'mythical'),
    CrateEntry('crystal nexus', 6, 'crystal'),
    CrateEntry('prism tower', 4, 'crystal'),
    CrateEntry('crystal overlord', 2, 'crystal'),
    CrateEntry('crystal god', 0.5, 'op')  # Ultra-rare OP tier
]

# Astral crate probability table - Almost as good as admin (OP level)
ASTRAL_CRATE_TABLE = [
    CrateEntry('nebula destroyer', 15, 'astral'),
    CrateEntry('starlight cannon', 14, 'astral'),
    CrateEntry('galaxy obliterator', 13, 'astral'),
    CrateEntry('meteor storm', 12, 'astral'),
    CrateEntry('constellation lord', 11, 'astral'),
    CrateEntry('solar devastator', 10, 'astral'),
    CrateEntry('lunar emperor', 8, 'astral'),
    CrateEntry('cosmic overlord', 6, 'astral'),
    CrateEntry('dimension ruler', 4, 'astral'),
    CrateEntry('universe god', 2, 'astral'),
    CrateEntry('astral supreme', 0.5, 'op')  # Ultra-rare OP tier
]

# Admin crate probability table - Exclusive high-tier plants
ADMIN_CRATE_TABLE = [
    CrateEntry('divine oak', 24, 'exclusive'),
    CrateEntry('quantum moss', 19, 'exclusive'),
    CrateEntry('crystal lotus', 14, 'exclusive'),
    CrateEntry('shadow thorn', 11, 'exclusive'),
    CrateEntry('plasma lily', 9, 'exclusive'),
    CrateEntry('void mushroom', 7, 'exclusive'),
    CrateEntry('stellar vine', 4.5, 'exclusive'),
    CrateEntry('cosmic rose', 2.8, 'exclusive'),
    CrateEntry('infinity tree', 1.4, 'exclusive'),
    CrateEntry('reality bender', 0.45, 'exclusive'),
    # Ultra-rare OP units
    CrateEntry('god plant', 0.05, 'op'),
    CrateEntry('universe tree', 0.02, 'op'),
    CrateEntry('omni destroyer', 0.008, 'op'),
    CrateEntry('admin override', 0.002, 'op'),
    CrateEntry('blossom barrage', 0.001, 'op'),
    CrateEntry('money god', 0.0001, 'op'),  # Ultra-rare overpowered money generator
    CrateEntry('rainbow tomato', 0.01, 'op')  # Admin auto-claim buffed tomato
]

# Crate costs in seeds
CRATE_COSTS = {
    GameState.CRATE_BASIC: 100,
    GameState.CRATE_ADVANCED: 200,
    GameState.CRATE_ELITE: 300,
    GameState.CRATE_HALLOWEEN: 500,
    GameState.CRATE_CRYSTAL: 10000,
    GameState.CRATE_ASTRAL: 12500,
    GameState.CRATE_ADMIN: 30000
}

# Difficulty seed rewards
DIFFICULTY_REWARDS = {
    'easy': 500,
    'medium': 1000,
    'hard': 2000,
    'insane': 4000,
    'impossible': 8000
}

@dataclass
class UnitStats:
    price: int
    damage: int = 0
    rate: float = 0
    range: int = 0
    income: int = 0
    aoe: bool = False
    trap: Optional[str] = None
    path_place: bool = False
    damage_amp: int = 0
    slow: int = 0
    mimic: bool = False
    luck: bool = False
    summon: Optional[str] = None

UNIT_STATS = {
    # Basic crate units - buffed weak ones
    'tomato': UnitStats(price=100, damage=35, rate=1.2, range=18),  # Buffed damage and rate
    'cactus': UnitStats(price=125, damage=12, rate=4, range=20),  # Buffed damage and range
    'bamboo': UnitStats(price=175, damage=18, rate=1.2, range=28, aoe=True),  # Buffed damage and rate
    'money tree': UnitStats(price=400, income=35),  # Buffed income significantly
    'carrot': UnitStats(price=250, damage=6, rate=25, range=12),  # Buffed damage and rate
    'blueberry': UnitStats(price=400, damage=80, rate=1.2, range=18),  # Buffed damage and range
    'watermelon': UnitStats(price=2000, damage=8, rate=60, range=22),  # Buffed damage and rate
    'sunflower': UnitStats(price=2500, damage=350, rate=1.2, range=35),  # Buffed damage and range
    'lazer plant': UnitStats(price=3000, damage=10, rate=120, range=28),  # Buffed damage significantly
    'Bloodvine': UnitStats(price=10000, damage=75, rate=60, range=30),  # Buffed all stats
    # Advanced crate units - buffed weak ones
    'pomegranate': UnitStats(price=200, damage=65, rate=1.2, range=18),  # Buffed damage and rate
    'rose trap': UnitStats(price=500, damage=3500, rate=0, range=0, trap='single', path_place=True),  # Buffed damage
    'pumpkin': UnitStats(price=500, damage=200, rate=1.2, range=18),  # Buffed damage
    'venus fly trap': UnitStats(price=1000, damage=750, rate=0.4, range=4, trap='multi', path_place=True),  # Buffed damage and rate
    'durian': UnitStats(price=500, damage=8, rate=12, range=18, aoe=True),  # Buffed damage and rate
    'daisy': UnitStats(price=500, damage=15, rate=1.2, range=18, damage_amp=8),  # Buffed damage and amp
    'potshade': UnitStats(price=2000, damage=200, rate=1.2, range=18, slow=20),  # Buffed damage and slow
    'garden mirror': UnitStats(price=2500, damage=0, rate=1, range=35, mimic=True),  # Buffed range
    'lucky clover': UnitStats(price=5000, damage=0, rate=0, range=40, luck=True),  # Buffed range
    'beehive': UnitStats(price=12500, damage=600, rate=5, range=999, summon='bee'),  # Buffed damage and rate
    'ancient willow': UnitStats(price=20000, damage=1000, rate=3, range=60, aoe=True),  # Mythical AOE tree
    # Elite crate units - High-tier plants bridging advanced and admin
    'dragon fruit': UnitStats(price=4000, damage=300, rate=1.5, range=25, aoe=True),  # Strong AOE tower
    'phoenix palm': UnitStats(price=3500, damage=400, rate=1, range=30),  # High damage single target
    'thunder bloom': UnitStats(price=5000, damage=150, rate=8, range=35),  # Fast electric tower
    'ice crystal': UnitStats(price=4500, damage=250, rate=2, range=25, slow=30),  # Slowing tower
    'fire lotus': UnitStats(price=6000, damage=500, rate=0.8, range=40, aoe=True),  # Heavy AOE damage
    'storm sage': UnitStats(price=8000, damage=100, rate=15, range=50),  # Long range rapid fire
    'titan root': UnitStats(price=7500, income=100),  # High income generator
    'world tree': UnitStats(price=12000, damage=800, rate=2, range=35, aoe=True),  # Legendary AOE
    'void seed': UnitStats(price=15000, damage=1500, rate=0.5, range=45),  # Legendary single target
    'eternal bloom': UnitStats(price=25000, damage=2000, rate=1, range=50, aoe=True),  # Mythical ultimate tower
    # Admin crate exclusive units - slightly buffed weaker ones
    'divine oak': UnitStats(price=15000, damage=1200, rate=1.2, range=45, aoe=True),  # Buffed damage and rate
    'quantum moss': UnitStats(price=20000, damage=120, rate=25, range=38),  # Buffed damage and rate
    'crystal lotus': UnitStats(price=25000, income=250),  # Buffed income
    'shadow thorn': UnitStats(price=18000, damage=2500, rate=0.6, range=50),  # Buffed damage and rate
    'plasma lily': UnitStats(price=30000, damage=60, rate=120, range=55, aoe=True),  # Buffed damage and rate
    'void mushroom': UnitStats(price=35000, damage=6000, rate=0.15, range=30),  # Buffed damage and rate
    'stellar vine': UnitStats(price=40000, damage=600, rate=12, range=999),  # Buffed damage and rate
    'cosmic rose': UnitStats(price=50000, damage=12000, rate=0.25, range=65, aoe=True),  # Buffed damage and rate
    'infinity tree': UnitStats(price=75000, income=1200),  # Buffed income
    'reality bender': UnitStats(price=100000, damage=60000, rate=0.08, range=999, aoe=True),  # Buffed damage and rate
    'money god': UnitStats(price=500000, income=50000),  # OVERPOWERED money generator - 50k per second!
    'rainbow tomato': UnitStats(price=100, damage=525, rate=1.5, range=35)  # 15x DPS (35*15=525), buffed range, admin auto-claim
}

PLACEMENT_LIMITS = {
    'tomato': 10, 'cactus': 7, 'bamboo': 10, 'money tree': 6, 'carrot': 8,
    'blueberry': 6, 'watermelon': 8, 'sunflower': 5, 'lazer plant': 3, 'Bloodvine': 5,
    'pomegranate': 10, 'rose trap': 999, 'pumpkin': 10, 'venus fly trap': 5,
    'durian': 10, 'daisy': 5, 'potshade': 5, 'garden mirror': 3, 'lucky clover': 15, 'beehive': 3
}

class TowerDefenseGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Tower Defense")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        self.large_font = pygame.font.Font(None, 32)
        
        # Game state
        self.state = GameState.MENU
        self.difficulty = None
        self.lives = 0
        self.money = 0
        self.wave = 0
        self.units = 0
        self.seeds = 1000  # Starting seeds currency
        self.running = True
        
        # Game objects
        self.enemies = []
        self.towers = []
        self.projectiles = []
        self.bees = []
        
        # Collections
        self.inventory = set()
        self.selected_units = set()
        self.placed_counts = {}
        self.rewarded_waves = set()
        
        # Game mechanics
        self.placing_tower_type = None
        self.wave_in_progress = False
        self.spawns_complete = False
        self.spawn_timer = 0
        self.wave_elapsed = 0
        self.wave_time_limit = 30
        self.speed_factor = 1
        self.next_enemy_id = 1
        self.next_bee_id = 1
        self.current_wave_size = 0
        self.boss_spawned_this_wave = False
        self.enemies_spawned = 0
        
        # UI
        self.last_unit = None
        self.unit_log = []
        self.notifications = []  # For godly plant notifications
        self.inventory_scroll = 0  # For scrollable inventory
        
        # Admin system
        self.admin_mode = False
        self.admin_input = ""
        self.admin_password = "504240048"
        self.input_active = False
        self.admin_command = ""
        
        # Constants
        self.PATH_WIDTH = 56
        self.RANGE_SCALE = 8
        self.PROJECTILE_SPEED = 1400
        self.MAX_SELECTION = 5

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.placing_tower_type = None
                    else:
                        self.state = GameState.MENU
                elif event.key == pygame.K_RETURN:
                    if not self.admin_mode and self.admin_input == self.admin_password:
                        self.admin_mode = True
                        self.add_notification("ADMIN MODE ACTIVATED!", (255, 255, 0))
                        self.admin_input = ""
                    elif self.admin_mode and self.admin_command:
                        self.process_admin_command()
                        self.admin_command = ""
                elif event.key == pygame.K_BACKSPACE:
                    if not self.admin_mode:
                        self.admin_input = self.admin_input[:-1]
                    else:
                        self.admin_command = self.admin_command[:-1]
                else:
                    if not self.admin_mode and len(self.admin_input) < 20:
                        self.admin_input += event.unicode
                    elif self.admin_mode and len(self.admin_command) < 50:
                        self.admin_command += event.unicode
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 4:  # Mouse wheel up
                    if self.state == GameState.INVENTORY:
                        self.inventory_scroll = max(0, self.inventory_scroll - 1)
                elif event.button == 5:  # Mouse wheel down
                    if self.state == GameState.INVENTORY:
                        max_scroll = max(0, len(self.inventory) - 15)  # Show 15 items at once
                        self.inventory_scroll = min(max_scroll, self.inventory_scroll + 1)
                else:
                    self.handle_click(event.pos, event.button)

    def handle_click(self, pos, button):
        if self.state == GameState.MENU:
            self.handle_menu_click(pos)
        elif self.state == GameState.PLAYING:
            self.handle_game_click(pos, button)
        elif self.state in [GameState.CRATE_BASIC, GameState.CRATE_ADVANCED, GameState.CRATE_ELITE, GameState.CRATE_HALLOWEEN, GameState.CRATE_CRYSTAL, GameState.CRATE_ASTRAL, GameState.CRATE_ADMIN]:
            self.handle_crate_click(pos)
        elif self.state == GameState.INVENTORY:
            self.handle_inventory_click(pos)
        elif self.state == GameState.GAME_OVER:
            self.handle_game_over_click(pos)

    def handle_menu_click(self, pos):
        # Difficulty buttons
        for i, diff_name in enumerate(['easy', 'medium', 'hard', 'insane', 'impossible']):
            button_rect = pygame.Rect(400 + i * 80, 200, 70, 40)
            if button_rect.collidepoint(pos):
                if len(self.selected_units) == self.MAX_SELECTION:
                    self.start_game(diff_name)
                else:
                    # Show message about selecting units
                    pass

        # Crate buttons - All 7 crate types (centered to match display)
        start_x = (WINDOW_WIDTH - 550) // 2
        crate_buttons = [
            (pygame.Rect(start_x + 0 * 80, 300, 70, 40), GameState.CRATE_BASIC),
            (pygame.Rect(start_x + 1 * 80, 300, 70, 40), GameState.CRATE_ADVANCED),
            (pygame.Rect(start_x + 2 * 80, 300, 70, 40), GameState.CRATE_ELITE),
            (pygame.Rect(start_x + 3 * 80, 300, 70, 40), GameState.CRATE_HALLOWEEN),
            (pygame.Rect(start_x + 4 * 80, 300, 70, 40), GameState.CRATE_CRYSTAL),
            (pygame.Rect(start_x + 5 * 80, 300, 70, 40), GameState.CRATE_ASTRAL),
            (pygame.Rect(start_x + 6 * 80, 300, 70, 40), GameState.CRATE_ADMIN)
        ]
        
        for rect, new_state in crate_buttons:
            if rect.collidepoint(pos):
                # Check if admin crate requires admin mode
                if new_state == GameState.CRATE_ADMIN and not self.admin_mode:
                    self.add_notification("Admin access required for Admin Crates!", (255, 100, 100))
                    return
                self.state = new_state

        # Inventory button
        inventory_rect = pygame.Rect(400, 360, 340, 40)
        if inventory_rect.collidepoint(pos):
            self.state = GameState.INVENTORY

    def handle_game_click(self, pos, button):
        canvas_rect = pygame.Rect(SIDEBAR_WIDTH + 20, 50, CANVAS_WIDTH, CANVAS_HEIGHT)
        
        # Check sidebar tower buttons
        if button == 1:
            y_offset = 50
            for unit in self.selected_units:
                button_rect = pygame.Rect(20, y_offset, SIDEBAR_WIDTH - 20, 30)
                if button_rect.collidepoint(pos):
                    if self.placing_tower_type == unit:
                        self.placing_tower_type = None
                    else:
                        self.placing_tower_type = unit
                    return
                y_offset += 35
        
        # Check wave start button
        if button == 1 and self.difficulty:
            max_waves = DIFFICULTIES[self.difficulty].waves
            if self.wave < max_waves and not self.wave_in_progress:
                wave_button_rect = pygame.Rect(SIDEBAR_WIDTH + 30, 30, 120, 30)
                if wave_button_rect.collidepoint(pos):
                    self.start_next_wave()
                    return
        
        if button == 1 and canvas_rect.collidepoint(pos):  # Left click on canvas
            if self.placing_tower_type:
                canvas_x = pos[0] - canvas_rect.x
                canvas_y = pos[1] - canvas_rect.y
                self.try_place_tower(canvas_x, canvas_y)
        elif button == 3 and canvas_rect.collidepoint(pos):  # Right click to sell
            canvas_x = pos[0] - canvas_rect.x
            canvas_y = pos[1] - canvas_rect.y
            self.try_sell_tower(canvas_x, canvas_y)

    def handle_crate_click(self, pos):
        # Back button
        back_rect = pygame.Rect(50, 600, 80, 40)
        if back_rect.collidepoint(pos):
            self.state = GameState.MENU
            return

        # Crate opening buttons
        if self.state == GameState.CRATE_BASIC:
            buttons = [
                (pygame.Rect(400, 200, 100, 40), 1),
                (pygame.Rect(520, 200, 100, 40), 10),
                (pygame.Rect(640, 200, 100, 40), 100)
            ]
            for rect, count in buttons:
                if rect.collidepoint(pos):
                    self.open_basic_crates(count)
        elif self.state == GameState.CRATE_ADVANCED:
            buttons = [
                (pygame.Rect(400, 200, 100, 40), 1),
                (pygame.Rect(520, 200, 100, 40), 10),
                (pygame.Rect(640, 200, 100, 40), 100)
            ]
            for rect, count in buttons:
                if rect.collidepoint(pos):
                    self.open_advanced_crates(count)
        elif self.state == GameState.CRATE_ELITE:
            buttons = [
                (pygame.Rect(400, 200, 100, 40), 1),
                (pygame.Rect(520, 200, 100, 40), 10),
                (pygame.Rect(640, 200, 100, 40), 100)
            ]
            for rect, count in buttons:
                if rect.collidepoint(pos):
                    self.open_elite_crates(count)
        elif self.state == GameState.CRATE_HALLOWEEN:
            buttons = [
                (pygame.Rect(400, 200, 100, 40), 1),
                (pygame.Rect(520, 200, 100, 40), 10),
                (pygame.Rect(640, 200, 100, 40), 100)
            ]
            for rect, count in buttons:
                if rect.collidepoint(pos):
                    self.open_halloween_crates(count)
        elif self.state == GameState.CRATE_CRYSTAL:
            buttons = [
                (pygame.Rect(400, 200, 100, 40), 1),
                (pygame.Rect(520, 200, 100, 40), 10),
                (pygame.Rect(640, 200, 100, 40), 100)
            ]
            for rect, count in buttons:
                if rect.collidepoint(pos):
                    self.open_crystal_crates(count)
        elif self.state == GameState.CRATE_ASTRAL:
            buttons = [
                (pygame.Rect(400, 200, 100, 40), 1),
                (pygame.Rect(520, 200, 100, 40), 10),
                (pygame.Rect(640, 200, 100, 40), 100)
            ]
            for rect, count in buttons:
                if rect.collidepoint(pos):
                    self.open_astral_crates(count)
        elif self.state == GameState.CRATE_ADMIN:
            buttons = [
                (pygame.Rect(400, 200, 100, 40), 1),
                (pygame.Rect(520, 200, 100, 40), 10),
                (pygame.Rect(640, 200, 100, 40), 100)
            ]
            for rect, count in buttons:
                if rect.collidepoint(pos):
                    self.open_admin_crates(count)

    def handle_inventory_click(self, pos):
        # Back button
        back_rect = pygame.Rect(50, 600, 80, 40)
        if back_rect.collidepoint(pos):
            self.state = GameState.MENU
            return
        
        # Check inventory item clicks with scrolling - USE SAME SORTING AS DISPLAY
        y_offset = 150
        sorted_inventory = sorted(self.inventory, key=lambda x: (
            {'op': 0, 'exclusive': 1, 'astral': 2, 'crystal': 3, 'mythical': 4, 'legendary': 5, 'godly': 6, 'epic': 7, 'rare': 8, 'uncommon': 9, 'common': 10}.get(
                self.get_plant_rarity(x), 'common'),
            x
        ))
        
        # Skip items based on scroll position
        visible_items = sorted_inventory[self.inventory_scroll:]
        
        for item in visible_items:
            if y_offset > WINDOW_HEIGHT - 100:
                break
            
            checkbox_rect = pygame.Rect(400, y_offset, 20, 20)
            item_rect = pygame.Rect(400, y_offset, 500, 30)
            
            if item_rect.collidepoint(pos):
                if item in self.selected_units:
                    self.selected_units.remove(item)
                elif len(self.selected_units) < self.MAX_SELECTION:
                    self.selected_units.add(item)
                return
            
            y_offset += 30

    def handle_game_over_click(self, pos):
        # Menu button click
        button_rect = pygame.Rect(WINDOW_WIDTH // 2 - 60, WINDOW_HEIGHT // 2, 120, 40)
        if button_rect.collidepoint(pos):
            self.state = GameState.MENU

    def start_game(self, difficulty_name):
        if len(self.selected_units) != self.MAX_SELECTION:
            return
            
        self.difficulty = difficulty_name
        config = DIFFICULTIES[difficulty_name]
        self.lives = config.lives
        self.money = config.money
        self.wave = 0
        self.enemies.clear()
        self.towers.clear()
        self.projectiles.clear()
        self.bees.clear()
        self.placing_tower_type = None
        self.wave_in_progress = False
        self.rewarded_waves.clear()
        self.placed_counts = {unit: 0 for unit in self.selected_units}
        self.state = GameState.PLAYING

    def update(self):
        if self.state == GameState.PLAYING:
            dt = self.clock.get_time() / 1000.0 * self.speed_factor
            self.update_game(dt)
        
        # Update notifications in all states
        self.update_notifications()

    def update_game(self, dt):
        if self.wave_in_progress:
            self.update_spawning(dt)
            self.wave_elapsed += dt
            
        self.update_enemies(dt)
        self.update_towers(dt)
        self.update_projectiles(dt)
        self.update_bees(dt)
        self.apply_income(dt)

    def update_spawning(self, dt):
        if not self.wave_in_progress:
            return
            
        if self.wave_elapsed >= self.wave_time_limit:
            self.spawns_complete = True
            self.finalize_if_ready()
            return

        config = DIFFICULTIES[self.difficulty]
        self.spawn_timer += dt
        
        interval = (config.spawn_interval * max(0.25, 1 - self.wave * 0.02) * 
                   (0.6 if self.current_wave_size > 40 else 1)) / 1000.0

        if not self.spawns_complete and self.spawn_timer >= interval:
            self.spawn_timer = 0
            
            # Check if we should spawn boss first on boss waves
            if self.wave % 10 == 0 and not self.boss_spawned_this_wave:
                self.spawn_enemy('rat')
                self.boss_spawned_this_wave = True
            else:
                self.spawn_enemy()
            
            self.enemies_spawned += 1
            
            # Check if we've spawned all enemies for this wave
            if self.enemies_spawned >= self.current_wave_size:
                self.spawns_complete = True
                self.finalize_if_ready()

    def spawn_enemy(self, force_type=None):
        config = DIFFICULTIES[self.difficulty]
        difficulty_scale = {'easy': 1.0, 'medium': 1.4}.get(self.difficulty, 1.9)
        hp_scale = (1 + (self.wave - 1) * 0.35) * difficulty_scale
        
        enemy_type = force_type
        if not enemy_type:
            r = random.random()
            if r < 0.5:
                enemy_type = 'cockroach'
            elif r < 0.85:
                enemy_type = 'grasshopper'
            else:
                enemy_type = 'ladybug'

        type_def = ENEMY_TYPES[enemy_type]
        hp = config.enemy_hp_base * hp_scale * type_def.hp_mult
        
        enemy = {
            'id': self.next_enemy_id,
            'x': config.path[0][0],
            'y': config.path[0][1],
            'hp': hp,
            'max_hp': hp,
            'speed': config.enemy_speed * type_def.speed_mult,
            'segment': 0,
            'slow_until': 0,
            'type': enemy_type,
            'radius': type_def.radius
        }
        
        self.enemies.append(enemy)
        self.next_enemy_id += 1

    def update_enemies(self, dt):
        if not self.difficulty:
            return
            
        path = DIFFICULTIES[self.difficulty].path
        
        for enemy in self.enemies[:]:
            while enemy['segment'] < len(path) - 1:
                current_pos = path[enemy['segment']]
                next_pos = path[enemy['segment'] + 1]
                
                dx = next_pos[0] - current_pos[0]
                dy = next_pos[1] - current_pos[1]
                seg_len = math.sqrt(dx * dx + dy * dy)
                
                if seg_len < 1:
                    enemy['segment'] += 1
                    continue
                
                speed = enemy['speed'] * (0.5 if enemy['slow_until'] > pygame.time.get_ticks() else 1)
                move = speed * dt
                
                dir_x = dx / seg_len
                dir_y = dy / seg_len
                
                dist_to_end = math.sqrt((next_pos[0] - enemy['x']) ** 2 + (next_pos[1] - enemy['y']) ** 2)
                
                if move >= dist_to_end:
                    enemy['x'] = next_pos[0]
                    enemy['y'] = next_pos[1]
                    enemy['segment'] += 1
                else:
                    enemy['x'] += dir_x * move
                    enemy['y'] += dir_y * move
                    break
            
            # Check if enemy reached the end
            if enemy['segment'] >= len(path) - 1:
                self.lives -= 1
                self.enemies.remove(enemy)
                if self.lives <= 0:
                    self.end_game(False)
        
        if len(self.enemies) == 0:
            self.finalize_if_ready()

    def update_towers(self, dt):
        current_time = pygame.time.get_ticks()
        
        for tower in self.towers:
            stats = UNIT_STATS.get(tower['type'])
            if not stats or stats.rate == 0:
                continue
                
            if current_time < tower.get('next_fire', 0):
                continue
                
            # Find target
            target = None
            furthest_segment = -1
            
            for enemy in self.enemies:
                dist = math.sqrt((enemy['x'] - tower['x']) ** 2 + (enemy['y'] - tower['y']) ** 2)
                tower_range = stats.range * self.RANGE_SCALE
                
                if dist <= tower_range and enemy['segment'] > furthest_segment:
                    furthest_segment = enemy['segment']
                    target = enemy
            
            if target:
                fire_delay = 1000 / max(0.0001, stats.rate)
                tower['next_fire'] = current_time + fire_delay
                
                if stats.aoe:
                    # AOE projectile
                    projectile = {
                        'x': tower['x'],
                        'y': tower['y'],
                        'tx': target['x'],
                        'ty': target['y'],
                        'damage': stats.damage,
                        'type': 'aoe',
                        'splash': 50,
                        'created': current_time
                    }
                    self.projectiles.append(projectile)
                else:
                    # Regular projectile
                    dx = target['x'] - tower['x']
                    dy = target['y'] - tower['y']
                    dist = math.sqrt(dx * dx + dy * dy)
                    
                    if dist > 0:
                        speed = self.PROJECTILE_SPEED
                        vx = (dx / dist) * speed
                        vy = (dy / dist) * speed
                        
                        projectile = {
                            'x': tower['x'],
                            'y': tower['y'],
                            'prev_x': tower['x'],
                            'prev_y': tower['y'],
                            'vx': vx,
                            'vy': vy,
                            'damage': stats.damage,
                            'target_id': target['id'],
                            'type': tower['type']
                        }
                        self.projectiles.append(projectile)

    def update_projectiles(self, dt):
        for projectile in self.projectiles[:]:
            if projectile['type'] == 'aoe':
                self.apply_aoe(projectile['x'], projectile['y'], projectile['damage'], projectile['splash'])
                self.projectiles.remove(projectile)
                continue
            
            # Store previous position
            projectile['prev_x'] = projectile['x']
            projectile['prev_y'] = projectile['y']
            
            # Update position
            projectile['x'] += projectile['vx'] * dt
            projectile['y'] += projectile['vy'] * dt
            
            # Find target
            target = None
            for enemy in self.enemies:
                if enemy['id'] == projectile['target_id']:
                    target = enemy
                    break
            
            if not target:
                self.projectiles.remove(projectile)
                continue
            
            # Check collision
            hit_radius = target['radius'] + 6
            dist = math.sqrt((target['x'] - projectile['x']) ** 2 + (target['y'] - projectile['y']) ** 2)
            
            if dist <= hit_radius:
                self.damage_enemy(target, projectile['damage'])
                self.projectiles.remove(projectile)
                continue
            
            # Remove if out of bounds
            if (projectile['x'] < -50 or projectile['y'] < -50 or 
                projectile['x'] > CANVAS_WIDTH + 50 or projectile['y'] > CANVAS_HEIGHT + 50):
                self.projectiles.remove(projectile)

    def update_bees(self, dt):
        # Placeholder for bee AI - similar to original JavaScript
        pass

    def apply_income(self, dt):
        for tower in self.towers:
            stats = UNIT_STATS.get(tower['type'])
            if stats and stats.income:
                self.money += stats.income * dt

    def apply_aoe(self, x, y, damage, radius):
        for enemy in self.enemies[:]:
            dist = math.sqrt((enemy['x'] - x) ** 2 + (enemy['y'] - y) ** 2)
            if dist <= radius:
                self.damage_enemy(enemy, damage)

    def damage_enemy(self, enemy, damage):
        enemy['hp'] -= damage
        if enemy['hp'] <= 0:
            self.money += 10
            if enemy in self.enemies:
                self.enemies.remove(enemy)
            
            if len(self.enemies) == 0:
                self.finalize_if_ready()
                if self.wave >= DIFFICULTIES[self.difficulty].waves and not self.wave_in_progress:
                    self.end_game(True)

    def finalize_if_ready(self):
        if not self.wave_in_progress:
            return
        if not self.spawns_complete:
            return
        if len(self.enemies) > 0:
            return
            
        self.wave_in_progress = False
        self.grant_wave_reward(self.wave)

    def grant_wave_reward(self, wave):
        if wave in self.rewarded_waves:
            return
        reward = 100 + (wave - 1) * 25
        self.money += reward
        self.rewarded_waves.add(wave)

    def start_next_wave(self):
        self.wave += 1
        if self.wave > DIFFICULTIES[self.difficulty].waves:
            return
            
        self.wave_in_progress = True
        self.spawns_complete = False
        self.spawn_timer = 0
        self.boss_spawned_this_wave = False
        self.wave_elapsed = 0
        self.wave_time_limit = 45 if self.wave % 10 == 0 else 30
        self.enemies_spawned = 0
        
        # Calculate wave size
        config = DIFFICULTIES[self.difficulty]
        base = {'easy': 10, 'medium': 14}.get(self.difficulty, 18)
        growth_mult = {'easy': 1.5, 'medium': 2.0}.get(self.difficulty, 2.5)
        
        self.current_wave_size = base + int(self.wave * growth_mult)
        if self.wave % 5 == 0:
            self.current_wave_size += 20
        if self.wave % 10 == 0:
            self.current_wave_size = max(self.current_wave_size, 50)
            self.current_wave_size += 1  # Extra slot for boss
        
        # Spawn first enemy
        if self.wave % 10 == 0:
            self.spawn_enemy('rat')
            self.boss_spawned_this_wave = True
        else:
            self.spawn_enemy()

    def try_place_tower(self, x, y):
        if not self.placing_tower_type:
            return
            
        stats = UNIT_STATS.get(self.placing_tower_type)
        if not stats:
            return
            
        if self.money < stats.price:
            return
            
        # Check placement limits
        limit = PLACEMENT_LIMITS.get(self.placing_tower_type, float('inf'))
        if self.placed_counts.get(self.placing_tower_type, 0) >= limit:
            return
            
        # Check if near path
        if self.point_near_path(x, y, 8):
            return
            
        # Check if too close to other towers
        for tower in self.towers:
            if math.sqrt((tower['x'] - x) ** 2 + (tower['y'] - y) ** 2) < 36:
                return
        
        # Place tower
        tower = {
            'x': x,
            'y': y,
            'type': self.placing_tower_type,
            'next_fire': 0,
            'created': pygame.time.get_ticks()
        }
        
        self.towers.append(tower)
        self.placed_counts[self.placing_tower_type] = self.placed_counts.get(self.placing_tower_type, 0) + 1
        self.money -= stats.price

    def try_sell_tower(self, x, y):
        for i, tower in enumerate(self.towers):
            if math.sqrt((tower['x'] - x) ** 2 + (tower['y'] - y) ** 2) <= 18:
                stats = UNIT_STATS.get(tower['type'])
                if stats:
                    refund = int(stats.price * 0.5)
                    self.money += refund
                    self.placed_counts[tower['type']] = max(0, self.placed_counts.get(tower['type'], 0) - 1)
                
                self.towers.pop(i)
                break

    def point_near_path(self, px, py, margin):
        if not self.difficulty:
            return False
            
        path = DIFFICULTIES[self.difficulty].path
        for i in range(len(path) - 1):
            if self.point_segment_distance(px, py, path[i][0], path[i][1], 
                                         path[i+1][0], path[i+1][1]) <= (self.PATH_WIDTH / 2 + margin):
                return True
        return False

    def point_segment_distance(self, px, py, ax, ay, bx, by):
        dx = bx - ax
        dy = by - ay
        l2 = dx * dx + dy * dy
        
        if l2 == 0:
            return math.sqrt((px - ax) ** 2 + (py - ay) ** 2)
        
        t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / l2))
        cx = ax + t * dx
        cy = ay + t * dy
        return math.sqrt((px - cx) ** 2 + (py - cy) ** 2)

    def get_plant_rarity(self, plant_name):
        """Get the rarity of a plant from all crate tables"""
        all_tables = (BASIC_CRATE_TABLE + ADVANCED_CRATE_TABLE + ELITE_CRATE_TABLE + 
                     HALLOWEEN_CRATE_TABLE + CRYSTAL_CRATE_TABLE + ASTRAL_CRATE_TABLE + ADMIN_CRATE_TABLE)
        
        for entry in all_tables:
            if entry.name == plant_name:
                return entry.rarity
        return 'common'

    def open_basic_crates(self, count):
        cost = CRATE_COSTS[GameState.CRATE_BASIC] * count
        if self.seeds < cost:
            self.add_notification(f"Not enough seeds! Need {cost}, have {self.seeds}", (255, 100, 100))
            return
            
        self.seeds -= cost
        for _ in range(count):
            result = self.roll_basic_crate()
            self.units += 1
            self.last_unit = result
            self.inventory.add(result.name)
            self.unit_log.insert(0, result)
            if len(self.unit_log) > 25:
                self.unit_log.pop()
            
            # Add notification for godly plants
            if result.rarity == 'godly':
                self.add_notification(f"GODLY FIND: {result.name}!", RARITY_COLORS['godly'])

    def roll_basic_crate(self):
        total = sum(entry.chance for entry in BASIC_CRATE_TABLE)
        r = random.random() * total
        
        for entry in BASIC_CRATE_TABLE:
            if r < entry.chance:
                return entry
            r -= entry.chance
        
        return BASIC_CRATE_TABLE[-1]

    def open_advanced_crates(self, count):
        cost = CRATE_COSTS[GameState.CRATE_ADVANCED] * count
        if self.seeds < cost:
            self.add_notification(f"Not enough seeds! Need {cost}, have {self.seeds}", (255, 100, 100))
            return
            
        self.seeds -= cost
        for _ in range(count):
            result = self.roll_advanced_crate()
            self.units += 1
            self.last_unit = result
            self.inventory.add(result.name)
            self.unit_log.insert(0, result)
            if len(self.unit_log) > 25:
                self.unit_log.pop()
            
            # Add notification for godly plants
            if result.rarity == 'godly':
                self.add_notification(f"GODLY FIND: {result.name}!", RARITY_COLORS['godly'])

    def add_notification(self, text, color):
        """Add a notification that will be displayed temporarily"""
        notification = {
            'text': text,
            'color': color,
            'created_time': pygame.time.get_ticks(),
            'duration': 3000  # 3 seconds
        }
        self.notifications.append(notification)

    def update_notifications(self):
        """Update and remove expired notifications"""
        current_time = pygame.time.get_ticks()
        self.notifications = [n for n in self.notifications 
                            if current_time - n['created_time'] < n['duration']]

    def draw_notifications(self):
        """Draw all active notifications"""
        for i, notification in enumerate(self.notifications):
            y_pos = 50 + i * 40
            
            # Create notification background
            text_surface = self.font.render(notification['text'], True, notification['color'])
            text_rect = text_surface.get_rect()
            
            # Background with padding
            bg_rect = pygame.Rect(
                WINDOW_WIDTH // 2 - text_rect.width // 2 - 10,
                y_pos - 5,
                text_rect.width + 20,
                text_rect.height + 10
            )
            
            # Semi-transparent background
            bg_surface = pygame.Surface((bg_rect.width, bg_rect.height))
            bg_surface.set_alpha(200)
            bg_surface.fill((50, 20, 60))
            self.screen.blit(bg_surface, bg_rect.topleft)
            
            # Border
            pygame.draw.rect(self.screen, notification['color'], bg_rect, 2)
            
            # Text
            text_x = WINDOW_WIDTH // 2 - text_rect.width // 2
            self.screen.blit(text_surface, (text_x, y_pos))

    def roll_advanced_crate(self):
        total = sum(entry.chance for entry in ADVANCED_CRATE_TABLE)
        r = random.random() * total
        
        for entry in ADVANCED_CRATE_TABLE:
            if r < entry.chance:
                return entry
            r -= entry.chance
        
        return ADVANCED_CRATE_TABLE[-1]

    def open_admin_crates(self, count):
        for _ in range(count):
            result = self.roll_admin_crate()
            self.units += 1
            self.last_unit = result
            self.inventory.add(result.name)
            self.unit_log.insert(0, result)
            if len(self.unit_log) > 25:
                self.unit_log.pop()
            
            # Add notification for exclusive plants
            if result.rarity in ['exclusive', 'op']:
                self.add_notification(f"{result.rarity.upper()} FIND: {result.name}!", RARITY_COLORS[result.rarity])

    def open_elite_crates(self, count):
        cost = CRATE_COSTS[GameState.CRATE_ELITE] * count
        if self.seeds < cost:
            self.add_notification(f"Not enough seeds! Need {cost}, have {self.seeds}", (255, 100, 100))
            return
            
        self.seeds -= cost
        for _ in range(count):
            result = self.roll_elite_crate()
            self.units += 1
            self.last_unit = result
            self.inventory.add(result.name)
            self.unit_log.insert(0, result)
            if len(self.unit_log) > 25:
                self.unit_log.pop()
            
            # Add notification for rare plants
            if result.rarity in ['godly', 'legendary', 'mythical']:
                self.add_notification(f"{result.rarity.upper()} FIND: {result.name}!", RARITY_COLORS[result.rarity])

    def roll_elite_crate(self):
        total = sum(entry.chance for entry in ELITE_CRATE_TABLE)
        r = random.random() * total
        
        for entry in ELITE_CRATE_TABLE:
            if r < entry.chance:
                return entry
            r -= entry.chance
        
        return ELITE_CRATE_TABLE[-1]

    def open_halloween_crates(self, count):
        cost = CRATE_COSTS[GameState.CRATE_HALLOWEEN] * count
        if self.seeds < cost:
            self.add_notification(f"Not enough seeds! Need {cost}, have {self.seeds}", (255, 100, 100))
            return
            
        self.seeds -= cost
        for _ in range(count):
            result = self.roll_halloween_crate()
            self.units += 1
            self.last_unit = result
            self.inventory.add(result.name)
            self.unit_log.insert(0, result)
            if len(self.unit_log) > 25:
                self.unit_log.pop()
            
            # Add notification for rare Halloween plants
            if result.rarity in ['godly', 'legendary', 'mythical']:
                self.add_notification(f"{result.rarity.upper()} HALLOWEEN: {result.name}!", RARITY_COLORS[result.rarity])

    def roll_halloween_crate(self):
        total = sum(entry.chance for entry in HALLOWEEN_CRATE_TABLE)
        r = random.random() * total
        
        for entry in HALLOWEEN_CRATE_TABLE:
            if r < entry.chance:
                return entry
            r -= entry.chance
        
        return HALLOWEEN_CRATE_TABLE[-1]

    def open_crystal_crates(self, count):
        cost = CRATE_COSTS[GameState.CRATE_CRYSTAL] * count
        if self.seeds < cost:
            self.add_notification(f"Not enough seeds! Need {cost}, have {self.seeds}", (255, 100, 100))
            return
            
        self.seeds -= cost
        for _ in range(count):
            result = self.roll_crystal_crate()
            self.units += 1
            self.last_unit = result
            self.inventory.add(result.name)
            self.unit_log.insert(0, result)
            if len(self.unit_log) > 25:
                self.unit_log.pop()
            
            # Add notification for crystal plants
            if result.rarity in ['crystal', 'mythical', 'legendary', 'op']:
                self.add_notification(f"{result.rarity.upper()} CRYSTAL: {result.name}!", RARITY_COLORS[result.rarity])

    def roll_crystal_crate(self):
        total = sum(entry.chance for entry in CRYSTAL_CRATE_TABLE)
        r = random.random() * total
        
        for entry in CRYSTAL_CRATE_TABLE:
            if r < entry.chance:
                return entry
            r -= entry.chance
        
        return CRYSTAL_CRATE_TABLE[-1]

    def open_astral_crates(self, count):
        cost = CRATE_COSTS[GameState.CRATE_ASTRAL] * count
        if self.seeds < cost:
            self.add_notification(f"Not enough seeds! Need {cost}, have {self.seeds}", (255, 100, 100))
            return
            
        self.seeds -= cost
        for _ in range(count):
            result = self.roll_astral_crate()
            self.units += 1
            self.last_unit = result
            self.inventory.add(result.name)
            self.unit_log.insert(0, result)
            if len(self.unit_log) > 25:
                self.unit_log.pop()
            
            # Add notification for astral plants
            if result.rarity in ['astral', 'op']:
                self.add_notification(f"{result.rarity.upper()} POWER: {result.name}!", RARITY_COLORS[result.rarity])

    def roll_astral_crate(self):
        total = sum(entry.chance for entry in ASTRAL_CRATE_TABLE)
        r = random.random() * total
        
        for entry in ASTRAL_CRATE_TABLE:
            if r < entry.chance:
                return entry
            r -= entry.chance
        
        return ASTRAL_CRATE_TABLE[-1]

    def roll_admin_crate(self):
        total = sum(entry.chance for entry in ADMIN_CRATE_TABLE)
        r = random.random() * total
        
        for entry in ADMIN_CRATE_TABLE:
            if r < entry.chance:
                return entry
            r -= entry.chance
        
        return ADMIN_CRATE_TABLE[-1]

    def process_admin_command(self):
        """Process admin commands like setting seeds, auto-summoning units, etc."""
        cmd = self.admin_command.lower().strip()
        
        if cmd.startswith("seeds "):
            try:
                amount = int(cmd.split()[1])
                self.seeds = amount
                self.add_notification(f"Seeds set to {amount}!", (255, 255, 0))
            except (IndexError, ValueError):
                self.add_notification("Usage: seeds <amount>", (255, 100, 100))
        
        elif cmd.startswith("summon "):
            try:
                unit_name = cmd[7:]  # Remove "summon "
                
                # Check if unit exists in any crate table
                all_tables = (BASIC_CRATE_TABLE + ADVANCED_CRATE_TABLE + ELITE_CRATE_TABLE + 
                             HALLOWEEN_CRATE_TABLE + CRYSTAL_CRATE_TABLE + ASTRAL_CRATE_TABLE + ADMIN_CRATE_TABLE)
                
                valid_unit = False
                for entry in all_tables:
                    if entry.name.lower() == unit_name.lower():
                        self.inventory.add(entry.name)
                        self.units += 1
                        rarity = entry.rarity
                        self.add_notification(f"Summoned {entry.name} ({rarity})!", RARITY_COLORS.get(rarity, (255, 255, 0)))
                        valid_unit = True
                        break
                
                if not valid_unit:
                    self.add_notification(f"Unknown unit: {unit_name}", (255, 100, 100))
                    
            except IndexError:
                self.add_notification("Usage: summon <unit_name>", (255, 100, 100))
        
        elif cmd == "godmode":
            self.lives = 999
            self.money = 999999
            self.seeds = 999999
            self.add_notification("GOD MODE ACTIVATED!", (255, 0, 255))
        
        elif cmd == "clearall":
            self.enemies.clear()
            self.add_notification("All enemies cleared!", (255, 255, 0))
        
        elif cmd.startswith("money "):
            try:
                amount = int(cmd.split()[1])
                self.money = amount
                self.add_notification(f"Money set to {amount}!", (255, 255, 0))
            except (IndexError, ValueError):
                self.add_notification("Usage: money <amount>", (255, 100, 100))
        
        elif cmd.startswith("slots "):
            try:
                amount = int(cmd.split()[1])
                if amount >= 1 and amount <= 50:  # Reasonable limits
                    self.MAX_SELECTION = amount
                    # Clear current selection if it exceeds new limit
                    if len(self.selected_units) > self.MAX_SELECTION:
                        self.selected_units = set(list(self.selected_units)[:self.MAX_SELECTION])
                    self.add_notification(f"Equip slots set to {amount}!", (255, 255, 0))
                else:
                    self.add_notification("Slots must be between 1 and 50!", (255, 100, 100))
            except (IndexError, ValueError):
                self.add_notification("Usage: slots <amount>", (255, 100, 100))
        
        elif cmd == "help":
            help_text = "Commands: seeds <num>, summon <unit>, godmode, clearall, money <num>, slots <num>"
            self.add_notification(help_text, (255, 255, 0))
        
        else:
            self.add_notification("Unknown command. Type 'help' for commands.", (255, 100, 100))

    def end_game(self, won):
        self.state = GameState.GAME_OVER

    def draw_admin_textbox(self):
        """Draw the admin input textbox at the bottom of the screen"""
        # Admin textbox background
        textbox_rect = pygame.Rect(50, WINDOW_HEIGHT - 40, WINDOW_WIDTH - 100, 30)
        
        if self.admin_mode:
            # Admin mode - green background
            pygame.draw.rect(self.screen, (0, 100, 0), textbox_rect)
            pygame.draw.rect(self.screen, (0, 255, 0), textbox_rect, 2)
            
            # Admin command input
            display_text = f"ADMIN> {self.admin_command}"
            text_surface = self.small_font.render(display_text, True, WHITE)
            self.screen.blit(text_surface, (textbox_rect.x + 5, textbox_rect.y + 5))
            
            # Admin status
            admin_status = self.small_font.render("ADMIN MODE: Type commands (help for list)", True, (0, 255, 0))
            self.screen.blit(admin_status, (50, WINDOW_HEIGHT - 70))
            
            # Seeds display
            seeds_text = self.font.render(f"Seeds: {self.seeds}", True, (255, 255, 0))
            self.screen.blit(seeds_text, (WINDOW_WIDTH - 150, WINDOW_HEIGHT - 70))
        else:
            # Password input mode - dark background
            pygame.draw.rect(self.screen, (50, 50, 50), textbox_rect)
            pygame.draw.rect(self.screen, WHITE, textbox_rect, 2)
            
            # Hide password with asterisks
            display_text = f"Password: {'*' * len(self.admin_input)}"
            text_surface = self.small_font.render(display_text, True, WHITE)
            self.screen.blit(text_surface, (textbox_rect.x + 5, textbox_rect.y + 5))
            
            # Seeds display for non-admins
            seeds_text = self.font.render(f"Seeds: {self.seeds}", True, WHITE)
            self.screen.blit(seeds_text, (WINDOW_WIDTH - 150, WINDOW_HEIGHT - 70))

    def draw(self):
        self.screen.fill(DARK_GRAY)
        
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_game()
        elif self.state in [GameState.CRATE_BASIC, GameState.CRATE_ADVANCED, GameState.CRATE_ELITE, GameState.CRATE_HALLOWEEN, GameState.CRATE_CRYSTAL, GameState.CRATE_ASTRAL, GameState.CRATE_ADMIN]:
            self.draw_crate_screen()
        elif self.state == GameState.INVENTORY:
            self.draw_inventory()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        
        # Draw notifications on top of everything
        self.draw_notifications()
        
        # Draw admin textbox on all screens
        self.draw_admin_textbox()
        
        pygame.display.flip()

    def draw_menu(self):
        # Title
        title_text = self.large_font.render("Tower Defense", True, WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Difficulty selection
        diff_text = self.font.render("Select Difficulty", True, WHITE)
        diff_rect = diff_text.get_rect(center=(WINDOW_WIDTH // 2, 160))
        self.screen.blit(diff_text, diff_rect)
        
        # Difficulty buttons
        difficulties = ['Easy', 'Medium', 'Hard', 'Insane', 'Impossible']
        for i, diff in enumerate(difficulties):
            button_rect = pygame.Rect(400 + i * 80, 200, 70, 40)
            pygame.draw.rect(self.screen, DARKER_GRAY, button_rect)
            pygame.draw.rect(self.screen, WHITE, button_rect, 2)
            
            text = self.small_font.render(diff, True, WHITE)
            text_rect = text.get_rect(center=button_rect.center)
            self.screen.blit(text, text_rect)
        
        # Crate buttons - All 7 crate types (centered)
        crate_names = ['Basic', 'Adv', 'Elite', 'Hallo', 'Crystal', 'Astral', 'Admin']
        crate_colors = [DARKER_GRAY, DARKER_GRAY, DARKER_GRAY, (255, 100, 0), (255, 255, 150), (100, 200, 200), (80, 50, 120)]
        
        # Center the buttons (7 buttons * 70px + 6 gaps * 10px = 550px total width)
        start_x = (WINDOW_WIDTH - 550) // 2
        
        for i, (name, color) in enumerate(zip(crate_names, crate_colors)):
            button_rect = pygame.Rect(start_x + i * 80, 300, 70, 40)
            pygame.draw.rect(self.screen, color, button_rect)
            pygame.draw.rect(self.screen, WHITE, button_rect, 2)
            
            text = self.small_font.render(name, True, WHITE)
            text_rect = text.get_rect(center=button_rect.center)
            self.screen.blit(text, text_rect)
        
        # Inventory button
        inv_rect = pygame.Rect(400, 360, 340, 40)
        pygame.draw.rect(self.screen, DARKER_GRAY, inv_rect)
        pygame.draw.rect(self.screen, WHITE, inv_rect, 2)
        
        inv_text = self.font.render("Inventory", True, WHITE)
        inv_text_rect = inv_text.get_rect(center=inv_rect.center)
        self.screen.blit(inv_text, inv_text_rect)
        
        # Units count
        units_text = self.font.render(f"Units: {self.units}", True, WHITE)
        self.screen.blit(units_text, (400, 420))
        
        # Selection status
        if len(self.selected_units) != self.MAX_SELECTION:
            status_text = f"Select exactly {self.MAX_SELECTION} plants in Inventory before starting"
            status_surface = self.small_font.render(status_text, True, (255, 200, 200))
            status_rect = status_surface.get_rect(center=(WINDOW_WIDTH // 2, 460))
            self.screen.blit(status_surface, status_rect)

    def draw_game(self):
        # Draw sidebar
        sidebar_rect = pygame.Rect(10, 10, SIDEBAR_WIDTH, WINDOW_HEIGHT - 20)
        pygame.draw.rect(self.screen, DARKER_GRAY, sidebar_rect)
        pygame.draw.rect(self.screen, WHITE, sidebar_rect, 2)
        
        # Sidebar title
        sidebar_title = self.font.render("Towers", True, WHITE)
        self.screen.blit(sidebar_title, (20, 20))
        
        # Tower buttons
        y_offset = 50
        for unit in self.selected_units:
            stats = UNIT_STATS.get(unit)
            if not stats:
                continue
                
            button_rect = pygame.Rect(20, y_offset, SIDEBAR_WIDTH - 20, 30)
            
            # Highlight if selected
            color = (100, 150, 255) if self.placing_tower_type == unit else GRAY
            pygame.draw.rect(self.screen, color, button_rect)
            pygame.draw.rect(self.screen, WHITE, button_rect, 1)
            
            # Button text
            if stats.income:
                text = f"{unit} ({stats.price}) ${stats.income}/s"
            else:
                text = f"{unit} ({stats.price}) D{stats.damage} R{stats.range}"
            
            button_text = self.small_font.render(text[:30], True, WHITE)
            self.screen.blit(button_text, (button_rect.x + 5, button_rect.y + 5))
            
            y_offset += 35
        
        # Game canvas
        canvas_rect = pygame.Rect(SIDEBAR_WIDTH + 20, 50, CANVAS_WIDTH, CANVAS_HEIGHT)
        pygame.draw.rect(self.screen, BLACK, canvas_rect)
        pygame.draw.rect(self.screen, WHITE, canvas_rect, 2)
        
        # Draw game elements within canvas
        canvas_surface = pygame.Surface((CANVAS_WIDTH, CANVAS_HEIGHT))
        canvas_surface.fill(BLACK)
        
        if self.difficulty:
            self.draw_path(canvas_surface)
            self.draw_towers(canvas_surface)
            self.draw_enemies(canvas_surface)
            self.draw_projectiles(canvas_surface)
        
        self.screen.blit(canvas_surface, canvas_rect.topleft)
        
        # HUD
        hud_y = 10
        hud_items = [
            f"Difficulty: {self.difficulty or 'None'}",
            f"Lives: {self.lives}",
            f"Money: {int(self.money)}",
            f"Wave: {self.wave}"
        ]
        
        for i, item in enumerate(hud_items):
            text = self.small_font.render(item, True, WHITE)
            self.screen.blit(text, (SIDEBAR_WIDTH + 30 + i * 120, hud_y))
        
        # Wave button
        if self.difficulty:
            max_waves = DIFFICULTIES[self.difficulty].waves
            if self.wave < max_waves and not self.wave_in_progress:
                wave_button_rect = pygame.Rect(SIDEBAR_WIDTH + 30, 30, 120, 30)
                pygame.draw.rect(self.screen, (0, 150, 0), wave_button_rect)
                pygame.draw.rect(self.screen, WHITE, wave_button_rect, 2)
                
                wave_text = self.small_font.render(f"Start Wave {self.wave + 1}", True, WHITE)
                wave_text_rect = wave_text.get_rect(center=wave_button_rect.center)
                self.screen.blit(wave_text, wave_text_rect)

    def draw_path(self, surface):
        if not self.difficulty:
            return
            
        path = DIFFICULTIES[self.difficulty].path
        if len(path) < 2:
            return
        
        # Draw path segments
        for i in range(len(path) - 1):
            start = path[i]
            end = path[i + 1]
            pygame.draw.line(surface, PATH_DARK, start, end, self.PATH_WIDTH)
            pygame.draw.line(surface, PATH_LIGHT, start, end, self.PATH_WIDTH - 24)

    def draw_towers(self, surface):
        for tower in self.towers:
            stats = UNIT_STATS.get(tower['type'])
            if not stats:
                continue
                
            # Draw range circle
            if stats.range > 0:
                range_pixels = stats.range * self.RANGE_SCALE
                color = (255, 125, 61) if stats.aoe else (255, 200, 77)
                try:
                    pygame.draw.circle(surface, color, (int(tower['x']), int(tower['y'])), int(range_pixels), 2)
                except ValueError:
                    pass  # Skip if coordinates are invalid
            
            # Draw tower
            color = (107, 214, 95) if stats.income else ((255, 94, 24) if stats.aoe else (255, 178, 40))
            pygame.draw.circle(surface, color, (int(tower['x']), int(tower['y'])), 16)

    def draw_enemies(self, surface):
        for enemy in self.enemies:
            type_def = ENEMY_TYPES[enemy['type']]
            
            # Draw enemy
            pygame.draw.circle(surface, type_def.color, 
                             (int(enemy['x']), int(enemy['y'])), enemy['radius'])
            
            # Draw boss border
            if type_def.boss:
                pygame.draw.circle(surface, (255, 215, 0), 
                                 (int(enemy['x']), int(enemy['y'])), enemy['radius'] + 4, 4)
            
            # Draw health bar
            hp_pct = enemy['hp'] / enemy['max_hp']
            bar_width = max(32, enemy['radius'] * 2 + 4)
            bar_height = 5
            bar_x = int(enemy['x'] - bar_width // 2)
            bar_y = int(enemy['y'] - enemy['radius'] - 12)
            
            # Background
            pygame.draw.rect(surface, (34, 34, 34), (bar_x, bar_y, bar_width, bar_height))
            
            # Health
            if hp_pct < 0.3:
                hp_color = (255, 69, 69)
            elif hp_pct < 0.6:
                hp_color = (255, 204, 69)
            else:
                hp_color = (72, 216, 96)
            
            pygame.draw.rect(surface, hp_color, (bar_x, bar_y, int(bar_width * hp_pct), bar_height))

    def draw_projectiles(self, surface):
        for projectile in self.projectiles:
            if projectile['type'] == 'aoe':
                color = (255, 110, 42)
                radius = 18
                # Draw explosion effect
                pygame.draw.circle(surface, (255, 110, 42, 89), 
                                 (int(projectile['x']), int(projectile['y'])), 50, 2)
            else:
                color = (255, 226, 132)
                radius = 6
            
            pygame.draw.circle(surface, color, (int(projectile['x']), int(projectile['y'])), radius)

    def draw_crate_screen(self):
        # Title
        crate_titles = {
            GameState.CRATE_BASIC: "Basic Crate",
            GameState.CRATE_ADVANCED: "Advanced Crate", 
            GameState.CRATE_ELITE: "Elite Crate",
            GameState.CRATE_HALLOWEEN: "Halloween Crate",
            GameState.CRATE_CRYSTAL: "Crystal Crate",
            GameState.CRATE_ASTRAL: "Astral Crate",
            GameState.CRATE_ADMIN: "Admin Crate"
        }
        
        title = crate_titles.get(self.state, "Crate")
        title_text = self.large_font.render(title, True, WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Units count
        units_text = self.font.render(f"Units: {self.units}", True, WHITE)
        self.screen.blit(units_text, (400, 150))
        
        # Crate buttons - Show for all crate types
        crate_button_texts = {
            GameState.CRATE_BASIC: "Open Basic",
            GameState.CRATE_ADVANCED: "Open Advanced",
            GameState.CRATE_ELITE: "Open Elite", 
            GameState.CRATE_HALLOWEEN: "Open Halloween",
            GameState.CRATE_CRYSTAL: "Open Crystal",
            GameState.CRATE_ASTRAL: "Open Astral",
            GameState.CRATE_ADMIN: "Open Admin"
        }
        
        button_text = crate_button_texts.get(self.state, "Open")
        
        buttons = [
            (pygame.Rect(400, 200, 100, 40), button_text, 1),
            (pygame.Rect(520, 200, 100, 40), "Open 10", 10),
            (pygame.Rect(640, 200, 100, 40), "Open 100", 100)
        ]
        
        for rect, text, count in buttons:
            pygame.draw.rect(self.screen, DARKER_GRAY, rect)
            pygame.draw.rect(self.screen, WHITE, rect, 2)
            
            button_text_surface = self.small_font.render(text, True, WHITE)
            button_text_rect = button_text_surface.get_rect(center=rect.center)
            self.screen.blit(button_text_surface, button_text_rect)
        
        # Last unit
        if self.last_unit:
            last_text = f"Last Unit: {self.last_unit.name}"
            color = RARITY_COLORS.get(self.last_unit.rarity, WHITE)
            last_surface = self.font.render(last_text, True, color)
            self.screen.blit(last_surface, (400, 280))
        
        # Unit log
        y_offset = 320
        for i, entry in enumerate(self.unit_log[:10]):
            if y_offset > WINDOW_HEIGHT - 100:
                break
            color = RARITY_COLORS.get(entry.rarity, WHITE)
            log_text = self.small_font.render(entry.name, True, color)
            self.screen.blit(log_text, (400, y_offset))
            y_offset += 20
        
        # Back button
        back_rect = pygame.Rect(50, 600, 80, 40)
        pygame.draw.rect(self.screen, DARKER_GRAY, back_rect)
        pygame.draw.rect(self.screen, WHITE, back_rect, 2)
        
        back_text = self.font.render("Back", True, WHITE)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)

    def draw_inventory(self):
        # Title
        title_text = self.large_font.render("Inventory", True, WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 50))
        self.screen.blit(title_text, title_rect)
        
        # Selection status
        status_text = f"Selected {len(self.selected_units)} / {self.MAX_SELECTION}"
        status_surface = self.font.render(status_text, True, WHITE)
        self.screen.blit(status_surface, (400, 100))
        
        # Inventory items
        y_offset = 150
        sorted_inventory = sorted(self.inventory, key=lambda x: (
            {'op': 0, 'exclusive': 1, 'astral': 2, 'crystal': 3, 'mythical': 4, 'legendary': 5, 'godly': 6, 'epic': 7, 'rare': 8, 'uncommon': 9, 'common': 10}.get(
                self.get_plant_rarity(x), 'common'),
            x
        ))
        
        # Debug: show total inventory count and scroll info
        debug_text = f"Total plants: {len(self.inventory)} | Scroll: {self.inventory_scroll} | Use mouse wheel to scroll"
        debug_surface = self.small_font.render(debug_text, True, WHITE)
        self.screen.blit(debug_surface, (400, 120))
        
        # Skip items based on scroll position
        visible_items = sorted_inventory[self.inventory_scroll:]
        
        for item in visible_items:
            if y_offset > WINDOW_HEIGHT - 100:  # Increased display area
                break
                
            # Get rarity using the helper function
            rarity = self.get_plant_rarity(item)
            
            # Checkbox
            checkbox_rect = pygame.Rect(400, y_offset, 20, 20)
            
            if item in self.selected_units:
                # Fill background green when selected
                pygame.draw.rect(self.screen, (0, 150, 0), checkbox_rect)
                pygame.draw.rect(self.screen, (0, 255, 0), checkbox_rect, 2)
                
                # Draw proper checkmark - more centered and visible
                center_x = checkbox_rect.x + checkbox_rect.width // 2
                center_y = checkbox_rect.y + checkbox_rect.height // 2
                
                # Left part of checkmark
                pygame.draw.line(self.screen, WHITE, 
                               (checkbox_rect.x + 3, center_y),
                               (center_x - 1, checkbox_rect.y + 15), 3)
                # Right part of checkmark
                pygame.draw.line(self.screen, WHITE,
                               (center_x - 1, checkbox_rect.y + 15),
                               (checkbox_rect.x + 17, checkbox_rect.y + 5), 3)
            else:
                # Empty checkbox
                pygame.draw.rect(self.screen, (50, 50, 50), checkbox_rect)
                pygame.draw.rect(self.screen, WHITE, checkbox_rect, 2)
            
            # Item name and stats
            stats = UNIT_STATS.get(item)
            if stats:
                if stats.income:
                    text = f"{item} - {stats.price}c | Income ${stats.income}/s"
                else:
                    text = f"{item} - {stats.price}c | Dmg {stats.damage} | Rate {stats.rate}/s | Rng {stats.range}"
                    if stats.aoe:
                        text += " AOE"
            else:
                text = item
            
            item_color = RARITY_COLORS.get(rarity, WHITE)
            item_surface = self.small_font.render(text, True, item_color)
            self.screen.blit(item_surface, (430, y_offset + 2))
            
            y_offset += 30
        
        # Back button
        back_rect = pygame.Rect(50, 600, 80, 40)
        pygame.draw.rect(self.screen, DARKER_GRAY, back_rect)
        pygame.draw.rect(self.screen, WHITE, back_rect, 2)
        
        back_text = self.font.render("Back", True, WHITE)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)

    def draw_game_over(self):
        # Overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Message box
        box_rect = pygame.Rect(WINDOW_WIDTH // 2 - 200, WINDOW_HEIGHT // 2 - 100, 400, 200)
        pygame.draw.rect(self.screen, DARKER_GRAY, box_rect)
        pygame.draw.rect(self.screen, WHITE, box_rect, 3)
        
        # Title
        title_text = self.large_font.render("Game Over", True, WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
        self.screen.blit(title_text, title_rect)
        
        # Play again button
        button_rect = pygame.Rect(WINDOW_WIDTH // 2 - 60, WINDOW_HEIGHT // 2, 120, 40)
        pygame.draw.rect(self.screen, DARKER_GRAY, button_rect)
        pygame.draw.rect(self.screen, WHITE, button_rect, 2)
        
        button_text = self.font.render("Menu", True, WHITE)
        button_text_rect = button_text.get_rect(center=button_rect.center)
        self.screen.blit(button_text, button_text_rect)

if __name__ == "__main__":
    game = TowerDefenseGame()
    game.run()
