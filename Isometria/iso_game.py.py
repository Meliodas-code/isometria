import pygame
import sys
import math

pygame.init()

# ===============================
# CONFIG
# ===============================

WIDTH, HEIGHT = 960, 640
FPS = 60

TILE_W = 64
TILE_H = 32

MAP_W = 30
MAP_H = 30

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Isometric Game")
clock = pygame.time.Clock()

# ===============================
# LOAD PLAYER
# ===============================

sheet = pygame.image.load("assets/player.png").convert_alpha()
FRAME = 64

def load_frames(sheet, size):
    frames = []
    rows = sheet.get_height() // size
    cols = sheet.get_width() // size

    for y in range(rows):
        row = []
        for x in range(cols):
            rect = pygame.Rect(x*size, y*size, size, size)
            img = pygame.Surface((size, size), pygame.SRCALPHA)
            img.blit(sheet, (0, 0), rect)
            row.append(img)
        frames.append(row)

    return frames

frames = load_frames(sheet, FRAME)

# ===============================
# WORLD → ISO
# ===============================

def world_to_iso(x, y):
    iso_x = (x - y) * (TILE_W // 2)
    iso_y = (x + y) * (TILE_H // 2)
    return iso_x, iso_y

# ===============================
# PLAYER
# ===============================

class Player:
    def __init__(self):
        self.x = MAP_W / 2
        self.y = MAP_H / 2
        self.speed = 0.1

        self.dir = 0
        self.frame = 0
        self.anim_timer = 0

        self.falling = False
        self.fall_offset = 0
        self.fall_speed = 200

        self.last_key = None  # guarda última tecla pulsada

    def update(self, dt, keys, events):

        if self.falling:
            self.fall_offset += self.fall_speed * dt
            return

        move_x = 0
        move_y = 0

        # Detectar última tecla pulsada
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d):
                    self.last_key = event.key

        # Movimiento isométrico correcto
        if keys[pygame.K_w]:
            move_x -= 1
            move_y -= 1
        if keys[pygame.K_s]:
            move_x += 1
            move_y += 1
        if keys[pygame.K_a]:
            move_x -= 1
            move_y += 1
        if keys[pygame.K_d]:
            move_x += 1
            move_y -= 1

        if move_x == 0 and move_y == 0:
            self.frame = 0
            return

        # Normalizar
        length = math.hypot(move_x, move_y)
        move_x /= length
        move_y /= length

        self.x += move_x * self.speed
        self.y += move_y * self.speed

        # Dirección según última tecla pulsada
        if self.last_key == pygame.K_w:
            self.dir = 3
        elif self.last_key == pygame.K_s:
            self.dir = 0
        elif self.last_key == pygame.K_a:
            self.dir = 1
        elif self.last_key == pygame.K_d:
            self.dir = 2

        # Animación
        self.anim_timer += dt
        if self.anim_timer > 0.12:
            self.frame = (self.frame + 1) % 4
            self.anim_timer = 0

        # Detectar caída
        if self.x < 0 or self.y < 0 or self.x > MAP_W or self.y > MAP_H:
            self.falling = True


# CAMARA


class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0

    def update(self, target):
        iso_x, iso_y = world_to_iso(target.x, target.y)
        self.x = iso_x
        self.y = iso_y

# ===============================
# DRAW TILE
# ===============================

def draw_tile(surface, x, y):
    points = [
        (x, y - TILE_H//2),
        (x + TILE_W//2, y),
        (x, y + TILE_H//2),
        (x - TILE_W//2, y)
    ]
    pygame.draw.polygon(surface, (70,120,70), points)
    pygame.draw.polygon(surface, (40,80,40), points, 1)

# ===============================
# INIT
# ===============================

player = Player()
camera = Camera()
font = pygame.font.SysFont(None, 72)

# ===============================
# LOOP
# ===============================

while True:
    dt = clock.tick(FPS) / 1000

    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()

    player.update(dt, keys, events)
    camera.update(player)

    screen.fill((20,20,25))

    # Dibujar mapa
    for x in range(MAP_W):
        for y in range(MAP_H):
            iso_x, iso_y = world_to_iso(x, y)
            sx = iso_x - camera.x + WIDTH//2
            sy = iso_y - camera.y + HEIGHT//2
            draw_tile(screen, sx, sy)

    # Dibujar jugador
    iso_x, iso_y = world_to_iso(player.x, player.y)
    sx = iso_x - camera.x + WIDTH//2
    sy = iso_y - camera.y + HEIGHT//2

    sprite = frames[player.dir][player.frame]

    screen.blit(
        sprite,
        (sx - sprite.get_width()//2,
         sy - sprite.get_height() + TILE_H//2 + player.fall_offset)
    )

    if player.falling and player.fall_offset > 150:
        text = font.render("Te caiste", True, (255,60,60))
        screen.blit(text, (WIDTH//2 - text.get_width()//2, 40))

    pygame.display.flip()