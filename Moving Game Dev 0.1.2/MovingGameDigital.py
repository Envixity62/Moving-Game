import json
import os
import pygame

SAVE_FILE = "level.json"
LOGO_FILE = "Logo.png"
CHANGELOG = [
    "v0.1.2 - Added visual main menu system",
    "v0.1.1 - Added screen boundary limits",
    "v0.1.0 - Initial prototype with save/load"
]

def save_game(username, x, y):
    data = {"username": username, "x": x, "y": y}
    try:
        with open(SAVE_FILE, "w") as file:
            json.dump(data, file, indent=4)
        print("Game Saved.")
    except Exception as e:
        print(f"Error saving game: {e}")

def load_game():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as file:
                data = json.load(file)
            return data["username"], data["x"], data["y"]
        except Exception:
            return None
    return None

# --- INITIALIZE PYGAME ---
pygame.init()
pygame.font.init()

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Moving Game Dev-0.1.2")
clock = pygame.time.Clock()

# --- COLORS & FONTS ---
BACKGROUND_COLOR = (30, 30, 40)
PLAYER_COLOR = (0, 255, 150)
TEXT_COLOR = (255, 255, 255)
HOVER_COLOR = (255, 215, 0)
MUTED_COLOR = (150, 150, 160)

FONT_TITLE = pygame.font.SysFont("Arial", 50, bold=True)
FONT_MENU = pygame.font.SysFont("Arial", 32)
FONT_SUB = pygame.font.SysFont("Arial", 20)

# --- LOAD LOGO IMAGE ---
logo_img = None
splash_start_time = 0
SPLASH_DURATION = 3000  

# Force explicit default initialization state
game_state = "MENU"

if os.path.exists(LOGO_FILE):
    try:
        logo_img = pygame.image.load(LOGO_FILE).convert_alpha()
        if logo_img.get_width() > WINDOW_WIDTH or logo_img.get_height() > WINDOW_HEIGHT:
            logo_img = pygame.transform.smoothscale(logo_img, (400, 300))
        splash_start_time = pygame.time.get_ticks()
        game_state = "SPLASH"
    except Exception as e:
        print(f"Failed to load logo: {e}")
        game_state = "MENU"

# --- GAME VARIABLES ---
PLAYER_SIZE = 40
player_speed = 4
name = "Player 1"
player_x, player_y = 400, 300

running = True

def draw_text(text, font, color, surface, x, y):
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect(center=(x, y))
    surface.blit(text_obj, text_rect)
    return text_rect

while running:
    mouse_pos = pygame.mouse.get_pos()
    click = False
    current_time = pygame.time.get_ticks()

    # --- 1. EVENT HANDLING (Captures ESC and Clicks Instantly) ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            if game_state == "GAME":
                save_game(name, player_x, player_y)
            running = False
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                click = True
                
        elif event.type == pygame.KEYDOWN:
            if game_state == "SPLASH":
                game_state = "MENU"
            elif game_state == "GAME" and event.key == pygame.K_ESCAPE:
                save_game(name, player_x, player_y)
                game_state = "MENU"

    # Clear screen frame
    screen.fill(BACKGROUND_COLOR)

    # --- 2. STATE MACHINE (Forces screen separation) ---
    
    # STATE: SPLASH LOGO
    if game_state == "SPLASH":
        if logo_img:
            logo_rect = logo_img.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            screen.blit(logo_img, logo_rect)
            draw_text("Press any key to skip", FONT_SUB, MUTED_COLOR, screen, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 40)
        
        if (current_time - splash_start_time >= SPLASH_DURATION) or click:
            game_state = "MENU"

    # STATE: MAIN MENU
    elif game_state == "MENU":
        draw_text("MOVING GAME", FONT_TITLE, PLAYER_COLOR, screen, WINDOW_WIDTH // 2, 100)

        btn_new = draw_text("New Game", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 250)
        btn_load = draw_text("Load Game", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 330)
        btn_change = draw_text("Changelog", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 410)

        # Hover and Selection Math
        if btn_new.collidepoint(mouse_pos):
            draw_text("New Game", FONT_MENU, HOVER_COLOR, screen, WINDOW_WIDTH // 2, 250)
            if click:
                player_x, player_y = 400, 300
                game_state = "GAME"
                
        if btn_load.collidepoint(mouse_pos):
            saved = load_game()
            if saved:
                draw_text("Load Game", FONT_MENU, HOVER_COLOR, screen, WINDOW_WIDTH // 2, 330)
                if click:
                    name, player_x, player_y = saved
                    game_state = "GAME"
            else:
                draw_text("Load Game (No Save Found)", FONT_MENU, MUTED_COLOR, screen, WINDOW_WIDTH // 2, 330)

        if btn_change.collidepoint(mouse_pos):
            draw_text("Changelog", FONT_MENU, HOVER_COLOR, screen, WINDOW_WIDTH // 2, 410)
            if click:
                game_state = "CHANGELOG"

    # STATE: CHANGELOG
    elif game_state == "CHANGELOG":
        draw_text("CHANGELOG", FONT_TITLE, PLAYER_COLOR, screen, WINDOW_WIDTH // 2, 100)
        
        y_offset = 220
        for line in CHANGELOG:
            draw_text(line, FONT_SUB, TEXT_COLOR, screen, WINDOW_WIDTH // 2, y_offset)
            y_offset += 40

        btn_back = draw_text("Back to Menu", FONT_MENU, TEXT_COLOR, screen, WINDOW_WIDTH // 2, 500)
        if btn_back.collidepoint(mouse_pos):
            draw_text("Back to Menu", FONT_MENU, HOVER_COLOR, screen, WINDOW_WIDTH // 2, 500)
            if click:
                game_state = "MENU"

    # STATE: ACTIVE GAME (Completely Isolated)
    elif game_state == "GAME":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player_y -= player_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player_y += player_speed

        # Screen boundaries
        player_x = max(0, min(player_x, WINDOW_WIDTH - PLAYER_SIZE))
        player_y = max(0, min(player_y, WINDOW_HEIGHT - PLAYER_SIZE))

        # Render Active World Components
        pygame.draw.rect(screen, PLAYER_COLOR, (player_x, player_y, PLAYER_SIZE, PLAYER_SIZE))
        draw_text(f"Player: {name}", FONT_SUB, MUTED_COLOR, screen, 80, 20)
        draw_text("Press ESC to exit to menu", FONT_SUB, MUTED_COLOR, screen, WINDOW_WIDTH - 150, 20)

    pygame.display.flip()
    clock.tick(FPS)


pygame.quit()
