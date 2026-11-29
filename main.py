import asyncio, pygame, random, os, sys

pygame.init()

BASE = os.path.dirname(__file__)
ASSET = BASE

W, H = 480, 360

screen = pygame.display.set_mode((W, H), pygame.SCALED)
pygame.display.set_caption('Ёжик — игра')
clock = pygame.time.Clock()

def load_img(name):
    return pygame.image.load(os.path.join(ASSET, name)).convert_alpha()

bg_canyon = load_img('canyon.png')
bg_forest = load_img('forest_castle.png')
bg_house = load_img('house_background.png')
girl_img = load_img('girl.png')
car_img = load_img('toy_car.png')

# Original Scratch sprite proportions (scaled to stage coordinates).
girl = girl_img.copy()
car = car_img.copy()
girl_w, girl_h = 90, 120
car_w, car_h = 40, 40
girl = pygame.transform.smoothscale(girl, (girl_w, girl_h))
car = pygame.transform.smoothscale(car, (car_w, car_h))
player_x, player_y = 60, H - girl_h // 2
car_x, car_y = 62, -car_h // 2
score = 0
running = False
font = pygame.font.SysFont('monospace', 18, bold=True)
small_font = pygame.font.SysFont('monospace', 13)
try:
    collision_sound = pygame.mixer.Sound(os.path.join(ASSET, 'collision.ogg'))
except Exception:
    collision_sound = None

# Minimal UI controls drawn with line geometry, no emoji/icon fonts.
def draw_play_icon(surface, rect):
    pygame.draw.polygon(surface, (15,15,15), [(rect.left+12,rect.top+9),(rect.left+12,rect.bottom-9),(rect.right-10,rect.centery)], width=0)
def draw_stop_icon(surface, rect):
    pygame.draw.rect(surface, (15,15,15), pygame.Rect(rect.centerx-6,rect.centery-6,12,12))

async def main():
    global player_x, car_x, car_y, score, running
    while True:
        # Responsive, centered stage mapping
        sw, sh = screen.get_size()
        stage = pygame.Rect(0, 0, sw, sh)
        # fit 4:3 stage in fullscreen; image/canvas is letterbox-free where possible
        scale = min(sw / W, sh / H)
        vw, vh = int(W*scale), int(H*scale)
        ox, oy = (sw-vw)//2, (sh-vh)//2
        stage_rect = pygame.Rect(ox, oy, vw, vh)
        mouse = pygame.mouse.get_pos()
        play_rect = pygame.Rect(ox+vw-100, oy+12, 38, 38)
        stop_rect = pygame.Rect(ox+vw-52, oy+12, 38, 38)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.display.toggle_fullscreen()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Use the coordinates attached to the event. In browser builds,
                # pygame.mouse.get_pos() can lag behind the click event.
                click_pos = getattr(event, "pos", mouse)
                if play_rect.collidepoint(click_pos):
                    running = True
                elif stop_rect.collidepoint(click_pos):
                    running = False
                elif not running and stage_rect.collidepoint(click_pos):
                    # The play control remains easy to activate on touch screens
                    # and when the browser scales the canvas.
                    running = True
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                running = not running
        keys = pygame.key.get_pressed()
        if running:
            if keys[pygame.K_RIGHT]: player_x += 10
            if keys[pygame.K_LEFT]: player_x -= 10
            # player_x = max(-20, min(410, player_x))
            car_y += 5
            if car_y > H + car_h // 2:
                car_x = random.randint(-210, 210)
                car_y = -car_h // 2
                
            # Collision detection, score increase and random reset
            pbox = pygame.Rect(player_x-girl_w//2, player_y-girl_h//2, girl_w, girl_h)
            cbox = pygame.Rect(car_x-car_w//2, car_y-car_h//2, car_w, car_h)
            
            if pbox.colliderect(cbox):
                score += 1
                if collision_sound:
                    try: collision_sound.play()
                    except: pass
                car_x = random.randint(-210, 210)
                car_y = -car_h // 2
                
        # Background rotates among the 3 supplied photo backgrounds for demo continuity
        bg = bg_canyon
        scaled_bg = pygame.transform.smoothscale(bg, (vw, vh))
        screen.fill((255,255,255))
        screen.blit(scaled_bg, stage_rect)
        # Sprites are scaled to Scratch stage coordinates
        sx = vw/W; sy = vh/H
        girl_draw = pygame.transform.smoothscale(girl, (int(girl_w*sx), int(girl_h*sy)))
        car_draw = pygame.transform.smoothscale(car, (int(car_w*sx), int(car_h*sy)))
        screen.blit(girl_draw, (ox+(player_x-girl_w/2)*sx, oy+(player_y-girl_h/2)*sy))
        screen.blit(car_draw, (ox+(car_x-car_w/2)*sx, oy+(car_y-car_h/2)*sy))
        # Score: black monospaced label on white plate with black outline.
        score_text = font.render(f'SCORE  {score:03d}', True, (0,0,0))
        score_plate = score_text.get_rect(topleft=(ox+12, oy+12)).inflate(16, 10)
        pygame.draw.rect(screen, (255,255,255), score_plate)
        pygame.draw.rect(screen, (0,0,0), score_plate, max(1,int(1.5*sx)))
        screen.blit(score_text, (score_plate.x+8, score_plate.y+5))
        # Clear running-state hint and large start target before the first move.
        if not running:
            overlay = pygame.Surface((vw, vh), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 55))
            screen.blit(overlay, (ox, oy))
            hint = font.render('CLICK TO PLAY', True, (255, 255, 255))
            hint_rect = hint.get_rect(center=(ox + vw // 2, oy + vh // 2))
            screen.blit(hint, hint_rect)

        # minimal Play / Stop outlined buttons
        for r in (play_rect, stop_rect):
            pygame.draw.rect(screen, (255,255,255), r, border_radius=7)
            pygame.draw.rect(screen, (0,0,0), r, max(1,int(1.5*sx)), border_radius=7)
        draw_play_icon(screen, play_rect); draw_stop_icon(screen, stop_rect)
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)

asyncio.run(main())
