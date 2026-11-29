import asyncio
import os
import random
import pygame

pygame.init()

BASE = os.path.dirname(__file__)
ASSET = BASE

W, H = 480, 360

screen = pygame.display.set_mode((W, H), pygame.SCALED)
pygame.display.set_caption("Ёжик — игра")
clock = pygame.time.Clock()


def build_image_map(asset_dir: str, names: list[str]) -> dict[str, pygame.Surface]:
    """Загружает изображения в словарь (map) по имени файла."""
    images: dict[str, pygame.Surface] = {}
    for name in names:
        path = os.path.join(asset_dir, name)
        images[name] = pygame.image.load(path).convert_alpha()
    return images


IMAGE_FILES = [
    "canyon.png",
    "forest_castle.png",
    "house_background.png",
    "girl.png",
    "toy_car.png",
]
IMAGES = build_image_map(ASSET, IMAGE_FILES)

bg_canyon = IMAGES["canyon.png"]
bg_forest = IMAGES["forest_castle.png"]
bg_house = IMAGES["house_background.png"]

font = pygame.font.SysFont("monospace", 18, bold=True)
small_font = pygame.font.SysFont("monospace", 13)

try:
    collision_sound = pygame.mixer.Sound(os.path.join(ASSET, "collision.ogg"))
except Exception:
    collision_sound = None


class Player:
    """Синглтон игрока."""

    _instance: "Player | None" = None

    def __new__(
        cls,
        sprite: pygame.Surface | None = None,
        x: float = 60,
        y: float | None = None,
        width: int = 90,
        height: int = 120,
        speed: float = 10,
    ) -> "Player":
        if cls._instance is None:
            instance = super().__new__(cls)
            instance.width = width
            instance.height = height
            instance.speed = speed
            instance.x = float(x)
            instance.y = float(y if y is not None else H - height // 2)
            base_sprite = sprite if sprite is not None else IMAGES["girl.png"]
            instance.sprite = pygame.transform.smoothscale(
                base_sprite.copy(), (width, height)
            )
            cls._instance = instance
        return cls._instance

    def move(self, keys: pygame.key.ScancodeWrapper) -> None:
        if keys[pygame.K_RIGHT]:
            self.x += self.speed
        if keys[pygame.K_LEFT]:
            self.x -= self.speed
        # При необходимости можно раскомментировать ограничение по краям:
        # self.x = max(-20, min(410, self.x))

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            int(self.x - self.width // 2),
            int(self.y - self.height // 2),
            self.width,
            self.height,
        )


class FallingCar:
    """Машинка, летящая сверху вниз."""

    def __init__(
        self,
        sprite: pygame.Surface,
        x: float = 62,
        y: float | None = None,
        width: int = 40,
        height: int = 40,
        speed: float = 5,
        spawn_x_range: tuple[int, int] = (-210, 210),
    ) -> None:
        self.width = width
        self.height = height
        self.speed = speed
        self.spawn_x_range = spawn_x_range
        self.sprite = pygame.transform.smoothscale(sprite.copy(), (width, height))
        self.x = float(x)
        self.y = float(y if y is not None else -height // 2)

    def respawn(self) -> None:
        self.x = float(random.randint(*self.spawn_x_range))
        self.y = float(-self.height // 2)

    def update(self) -> None:
        self.y += self.speed
        if self.y > H + self.height // 2:
            self.respawn()

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            int(self.x - self.width // 2),
            int(self.y - self.height // 2),
            self.width,
            self.height,
        )


def draw_play_icon(surface: pygame.Surface, rect: pygame.Rect) -> None:
    pygame.draw.polygon(
        surface,
        (15, 15, 15),
        [
            (rect.left + 12, rect.top + 9),
            (rect.left + 12, rect.bottom - 9),
            (rect.right - 10, rect.centery),
        ],
        width=0,
    )


def draw_stop_icon(surface: pygame.Surface, rect: pygame.Rect) -> None:
    pygame.draw.rect(
        surface,
        (15, 15, 15),
        pygame.Rect(rect.centerx - 6, rect.centery - 6, 12, 12),
    )


def play_collision_sound() -> None:
    if collision_sound:
        try:
            collision_sound.play()
        except Exception:
            pass


async def main() -> None:
    player = Player(sprite=IMAGES["girl.png"])
    car = FallingCar(sprite=IMAGES["toy_car.png"])
    score = 0
    running = False

    while True:
        sw, sh = screen.get_size()
        scale = min(sw / W, sh / H)
        vw, vh = int(W * scale), int(H * scale)
        ox, oy = (sw - vw) // 2, (sh - vh) // 2
        stage_rect = pygame.Rect(ox, oy, vw, vh)

        mouse = pygame.mouse.get_pos()
        play_rect = pygame.Rect(ox + vw - 100, oy + 12, 38, 38)
        stop_rect = pygame.Rect(ox + vw - 52, oy + 12, 38, 38)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.display.toggle_fullscreen()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                click_pos = getattr(event, "pos", mouse)
                if play_rect.collidepoint(click_pos):
                    running = True
                elif stop_rect.collidepoint(click_pos):
                    running = False
                elif not running and stage_rect.collidepoint(click_pos):
                    running = True
            if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                running = not running

        keys = pygame.key.get_pressed()
        if running:
            player.move(keys)
            car.update()

            if player.rect.colliderect(car.rect):
                score += 1
                play_collision_sound()
                car.respawn()

        bg = bg_canyon
        scaled_bg = pygame.transform.smoothscale(bg, (vw, vh))
        screen.fill((255, 255, 255))
        screen.blit(scaled_bg, stage_rect)

        sx = vw / W
        sy = vh / H
        girl_draw = pygame.transform.smoothscale(
            player.sprite, (int(player.width * sx), int(player.height * sy))
        )
        car_draw = pygame.transform.smoothscale(
            car.sprite, (int(car.width * sx), int(car.height * sy))
        )
        screen.blit(
            girl_draw,
            (
                ox + (player.x - player.width / 2) * sx,
                oy + (player.y - player.height / 2) * sy,
            ),
        )
        screen.blit(
            car_draw,
            (
                ox + (car.x - car.width / 2) * sx,
                oy + (car.y - car.height / 2) * sy,
            ),
        )

        score_text = font.render(f"SCORE  {score:03d}", True, (0, 0, 0))
        score_plate = score_text.get_rect(topleft=(ox + 12, oy + 12)).inflate(16, 10)
        pygame.draw.rect(screen, (255, 255, 255), score_plate)
        pygame.draw.rect(screen, (0, 0, 0), score_plate, max(1, int(1.5 * sx)))
        screen.blit(score_text, (score_plate.x + 8, score_plate.y + 5))

        if not running:
            overlay = pygame.Surface((vw, vh), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 55))
            screen.blit(overlay, (ox, oy))
            hint = font.render("CLICK TO PLAY", True, (255, 255, 255))
            hint_rect = hint.get_rect(center=(ox + vw // 2, oy + vh // 2))
            screen.blit(hint, hint_rect)

        for r in (play_rect, stop_rect):
            pygame.draw.rect(screen, (255, 255, 255), r, border_radius=7)
            pygame.draw.rect(screen, (0, 0, 0), r, max(1, int(1.5 * sx)), border_radius=7)
        draw_play_icon(screen, play_rect)
        draw_stop_icon(screen, stop_rect)

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


asyncio.run(main())
