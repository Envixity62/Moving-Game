import json
import os
import pygame
import random
import sys
import threading
from network import SpaceServer, SpaceClient

# --- DYNAMIC DIRECTORY ANCHOR ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(SCRIPT_DIR, "level.json")
LOGO_FILE = os.path.join(SCRIPT_DIR, "Logo.png")
SOUND_FILE = os.path.join(SCRIPT_DIR, "LogoSound.mp3")

CHANGELOG = [
    "v0.4.0 - Added dedicated Singleplayer mode alongside LAN mode",
    "v0.3.0 - Alpha Multiplayer LAN support for up to 5 players",
    "v0.2.1 - Added rendering matrix for infinite starry backdrop",
    "v0.2.0 - Post-Earth space debris salvaging game loop"
]

# --- INITIALIZE PYGAME ENGINE ---
pygame.init()
pygame.font.init()
if not pygame.mixer.get_init(): 
    pygame.mixer.init()

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Resurgence: Orbital Rebuild")
clock = pygame.time.Clock()

# --- COLORS & FONTS ---
BACKGROUND_COLOR = (8, 8, 14)
PLAYER_COLORS = [(0, 180, 255), (255, 80, 80), (230, 230, 50), (200, 80, 255), (0, 255, 150)]
SCRAP_COLOR = (240, 130, 40)
STATION_COLOR = (0, 220, 130)
TEXT_COLOR = (220, 240, 255)
HOVER_COLOR = (255, 215, 0)
MUTED_COLOR = (90, 105, 120)

FONT_TITLE = pygame.font.SysFont("Courier New", 42, bold=True)
FONT_MENU = pygame.font.SysFont("Courier New", 22, bold=True)
FONT_SUB = pygame.font.SysFont("Courier New", 18)

# --- PROCEDURAL BACKGROUND GENERATOR ---
STARS = []
for _ in range(120):
    star_x = random.randint(0, WINDOW_WIDTH)
    star_y = random.randint(0, WINDOW_HEIGHT)
    brightness = random.randint(100, 255)
    star_size = random.choice([1, 2])
    STARS.append((star_x, star_y, brightness, star_size))

# --- SPLASH SOUND AND LOGO ENGINE ---
game_state = "MENU"
logo_img = None
splash_start_time = 0
SPLASH_DURATION = 3000

if os.path.exists(LOGO_FILE):
    try:
        logo_img = pygame.image.load(LOGO_FILE).convert_alpha()
        logo_img = pygame.transform.smoothscale(logo_img, (WINDOW_WIDTH, WINDOW_HEIGHT))
        splash_start_time = pygame.time.get_ticks()
        game_state = "SPLASH"
        if os.path.exists(SOUND_FILE):
            pygame.mixer.music.load(SOUND_FILE)
            pygame.mixer.music.play(0)
    except Exception:
        game_state = "MENU"

# --- GAMEPLAY CONFIGURATIONS ---
PLAYER_SIZE = 26
player_speed = 5
pilot_name = f"Pilot-{random.randint(10,99)}"
player_x, player_y = 400, 300
scrap_count = 0
colony_tier = 0

station_rect = pygame.Rect(WINDOW_WIDTH // 2 - 50, WINDOW_HEIGHT - 90, 100, 45)
network_client = None
lan_ip_input = "127.0.0.1"
typing_active = False
play_mode = "SINGLE"  

local_scrap_x = random.randint(50, WINDOW_WIDTH - 50)
local_scrap_y = random.randint(50, WINDOW_HEIGHT - 140)

def draw_text(text, font, color, surface, x, y):
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect(center=(x, y))
    surface.blit(text_obj, text_rect)
    return text_rect

def launch_local_server():
    server = SpaceServer()
    threading.Thread(target=server.start, daemon=True).start()

running = True
# --- MAIN LOOP ---
while running:
    mouse_pos = pygame.mouse.get_pos()
    click = False
    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: 
                click = True
        elif event.type == pygame.KEYDOWN:
            if game_state == "SPLASH":
                pygame.mixer.music.stop()
                game_state = "MENU"
            elif game_state == "GAME" and event.key == pygame.K_ESCAPE:
                game_state = "MENU"
            
            if typing_active and game_state == "MENU":
                if event.key == pygame.K_BACKSPACE:
                    lan_ip_input = lan_ip_input[:-1]
                elif event.key == pygame.K_RETURN:
                    typing_active = False
                else:
                    if len(lan_ip_input) < 15:
                        lan_ip_input += event.unicode

    screen.fill(BACKGROUND_COLOR)
    for star in STARS:
        pygame.draw.circle(screen, (star[2], star[2], star[2]), (star[0], star[1]), star[3])

    # --- STATE: SPLASH LOGO ---
    if game_state == "SPLASH":
        if logo_img: 
            screen.blit(logo_img, (0, 0))
        if (current_time - splash_start_time >= SPLASH_DURATION) or click:
            pygame.mixer.music.stop()
            game_state = "MENU"

    # --- STATE: MAIN MENU ---
    elif game_state == "MENU":
        draw_text("RESURGENCE: ORBIT", FONT_TITLE, PLAYER_COLORS[0], screen, WINDOW_WIDTH // 2, 70)
        
        btn_single = draw_text("[ Start Singleplayer Mission ]", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 180)
        btn_host = draw_text("[ Host LAN System Server ]", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 250)
        btn_join = draw_text("[ Connect to Server IP ]", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 320)
        
        ip_box_color = HOVER_COLOR if typing_active else MUTED_COLOR
        ip_label = draw_text(f"Target Server IP: {lan_ip_input}", FONT_SUB, ip_box_color, screen, WINDOW_WIDTH // 2, 380)
        
        btn_change = draw_text("[ Databank Logs ]", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 450)

        if ip_label.collidepoint(mouse_pos) and click:
            typing_active = True
        elif click:
            typing_active = False

        if btn_single.collidepoint(mouse_pos):
            draw_text("[ Start Singleplayer Mission ]", FONT_MENU, HOVER_COLOR, screen, WINDOW_WIDTH // 2, 180)
            if click:
                play_mode = "SINGLE"
                player_x, player_y = 400, 300
                scrap_count = 0
                colony_tier = 0
                game_state = "GAME"

        if btn_host.collidepoint(mouse_pos):
            draw_text("[ Host LAN System Server ]", FONT_MENU, HOVER_COLOR, screen, WINDOW_WIDTH // 2, 250)
            if click:
                play_mode = "MULTI"
                launch_local_server()
                network_client = SpaceClient("127.0.0.1")
                if network_client.connect():
                    game_state = "GAME"
                
        if btn_join.collidepoint(mouse_pos):
            draw_text("[ Connect to Server IP ]", FONT_MENU, HOVER_COLOR, screen, WINDOW_WIDTH // 2, 320)
            if click:
                play_mode = "MULTI"
                network_client = SpaceClient(lan_ip_input.strip())
                if network_client.connect():
                    game_state = "GAME"
                else:
                    typing_active = True

        if btn_change.collidepoint(mouse_pos):
            draw_text("[ Databank Logs ]", FONT_MENU, HOVER_COLOR, screen, WINDOW_WIDTH // 2, 450)
            if click: 
                game_state = "CHANGELOG"

    # --- STATE: CHANGELOG ---
    elif game_state == "CHANGELOG":
        draw_text("ARCHIVE TRANSMISSIONS", FONT_TITLE, PLAYER_COLORS[0], screen, WINDOW_WIDTH // 2, 100)
        y_offset = 220
        for line in CHANGELOG:
            draw_text(line, FONT_SUB, TEXT_COLOR, screen, WINDOW_WIDTH // 2, y_offset)
            y_offset += 40
        btn_back = draw_text("<< Return to Comms", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 500)
        if btn_back.collidepoint(mouse_pos) and click: 
            game_state = "MENU"

    # --- STATE: ACTIVE GAME ---
    elif game_state == "GAME":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: player_x -= player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: player_x += player_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]: player_y -= player_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: player_y += player_speed

        player_x = max(0, min(player_x, WINDOW_WIDTH - PLAYER_SIZE))
        player_y = max(0, min(player_y, WINDOW_HEIGHT - PLAYER_SIZE))

        player_rect = pygame.Rect(player_x, player_y, PLAYER_SIZE, PLAYER_SIZE)

        # -----------------------------
        # BRANCH A: SINGLEPLAYER MODE
        # -----------------------------
        if play_mode == "SINGLE":
            scrap_rect = pygame.Rect(local_scrap_x, local_scrap_y, 14, 14)

            if player_rect.colliderect(scrap_rect):
                scrap_count += 1
                local_scrap_x = random.randint(50, WINDOW_WIDTH - 50)
                local_scrap_y = random.randint(50, WINDOW_HEIGHT - 140)

            if player_rect.colliderect(station_rect):
                if scrap_count > 0:
                    colony_tier += scrap_count
                    scrap_count = 0

            pygame.draw.rect(screen, STATION_COLOR, station_rect, border_radius=4)
            draw_text("COLONY HUB", FONT_SUB, STATION_COLOR, screen, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 110)
            pygame.draw.rect(screen, SCRAP_COLOR, scrap_rect, border_radius=2)
            
            pygame.draw.rect(screen, PLAYER_COLORS[0], player_rect, border_radius=4)
            draw_text(pilot_name, FONT_SUB, PLAYER_COLORS[0], screen, player_x + 13, player_y - 14)

        # -----------------------------
        # BRANCH B: MULTIPLAYER MODE
        # -----------------------------
        elif play_mode == "MULTI":
            packet = {
                "player": {"x": player_x, "y": player_y, "scrap": scrap_count, "name": pilot_name},
                "scrap_collected": False
            }

            world_sync = network_client.send_and_receive(packet)

            if world_sync:
                current_scrap_x = world_sync.get("scrap_x", 400)
                current_scrap_y = world_sync.get("scrap_y", 300)
                scrap_rect = pygame.Rect(current_scrap_x, current_scrap_y, 14, 14)

                if player_rect.colliderect(scrap_rect):
                    scrap_count += 1
                    packet["scrap_collected"] = True
                    packet["new_scrap_x"] = random.randint(50, WINDOW_WIDTH - 50)
                    packet["new_scrap_y"] = random.randint(50, WINDOW_HEIGHT - 140)
                    world_sync = network_client.send_and_receive(packet)

                if player_rect.colliderect(station_rect):
                    if scrap_count > 0:
                        colony_tier += scrap_count
                        scrap_count = 0

                pygame.draw.rect(screen, STATION_COLOR, station_rect, border_radius=4)
                draw_text("COLONY HUB", FONT_SUB, STATION_COLOR, screen, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 110)
                pygame.draw.rect(screen, SCRAP_COLOR, scrap_rect, border_radius=2)

                all_players = world_sync.get("players", {})
                for pid_str, pdata in all_players.items():
                    p_id = int(pid_str)
                    assigned_color = PLAYER_COLORS[(p_id - 1) % len(PLAYER_COLORS)]
                    
                    p_rect = pygame.Rect(pdata["x"], pdata["y"], PLAYER_SIZE, PLAYER_SIZE)
                    pygame.draw.rect(screen, assigned_color, p_rect, border_radius=4)
                    draw_text(pdata["name"], FONT_SUB, assigned_color, screen, pdata["x"] + 13, pdata["y"] - 14)

        # Sci-Fi Dashboard HUD Overlays
        pygame.draw.rect(screen, (16, 18, 28), (0, 0, WINDOW_WIDTH, 45))
        mode_label = "SOLO" if play_mode == "SINGLE" else "LAN"
        draw_text(f"CALLSIGN: {pilot_name} ({mode_label})", FONT_SUB, TEXT_COLOR, screen, 150, 22)
        draw_text(f"LOCAL CARGO: {scrap_count}", FONT_SUB, SCRAP_COLOR, screen, WINDOW_WIDTH // 2 - 50, 22)
        draw_text(f"HUB UPGRADES: {colony_tier}", FONT_SUB, STATION_COLOR, screen, WINDOW_WIDTH - 130, 22)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
