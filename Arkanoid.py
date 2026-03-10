import pygame as pg
import sys

YELLOW = (200, 200, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
GRAY = (150, 150, 150)

WIDTH = 500
HEIGHT = 500

pg.init()
pg.mixer.init()

screen = pg.display.set_mode((WIDTH, HEIGHT))
pg.display.set_caption("Arkanoid by Kostiantyn")

try:
    image_ball = pg.image.load("Ball.png").convert_alpha()
    image_block1 = pg.image.load("Block1.png").convert_alpha()
    image_block2 = pg.image.load("Block2.png").convert_alpha()
    image_block3 = pg.image.load("Block3.png").convert_alpha()
    image_platform1 = pg.image.load("Platform1.png").convert_alpha()
    image_platform2 = pg.image.load("Platform2.png").convert_alpha()
    image_platform3 = pg.image.load("Platform3.png").convert_alpha()
    image_bg = pg.image.load("background.png").convert()
except:
    image_ball = pg.Surface((20, 20))
    image_ball.fill(WHITE)
    image_block1 = pg.Surface((60, 20))
    image_block1.fill(RED)
    image_block2 = pg.Surface((60, 20))
    image_block2.fill(GREEN)
    image_block3 = pg.Surface((60, 20))
    image_block3.fill(BLUE)
    image_platform1 = pg.Surface((100, 20))
    image_platform1.fill(YELLOW)
    image_platform2 = image_platform1
    image_platform3 = image_platform1
    image_bg = pg.Surface((WIDTH, HEIGHT))
    image_bg.fill(BLACK)

try:
    pg.mixer.music.load("3.mp3")
    pg.mixer.music.set_volume(0.2)
    pg.mixer.music.play(-1)
except:
    pass


class TextLabel:
    def __init__(self, x, y, size=32, color=BLACK, center=False):
        self.x = x
        self.y = y
        self.color = color
        self.font = pg.font.Font(None, size)
        self.center = center
        self.image = None

    def set_text(self, text):
        self.image = self.font.render(text, True, self.color)
        if self.center:
            self.rect = self.image.get_rect(center=(self.x, self.y))
        else:
            self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def draw(self, screen):
        if self.image:
            screen.blit(self.image, self.rect)


class Button:
    def __init__(self, x, y, w, h, text, color, hover_color):
        self.rect = pg.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.font = pg.font.Font(None, 36)

    def draw(self, screen):
        mouse_pos = pg.mouse.get_pos()
        current_color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color
        pg.draw.rect(screen, current_color, self.rect, border_radius=10)
        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def is_clicked(self, event):
        return event.type == pg.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class Sprite:
    def __init__(self, x, y, image):
        self.image = image
        self.rect = pg.Rect(x, y, self.image.get_width(), self.image.get_height())

    def collide(self, sprite):
        return self.rect.colliderect(sprite.rect)

    def draw(self, screen):
        screen.blit(self.image, self.rect)


class Player(Sprite):
    def __init__(self, x, y, image_base, image_right, image_left):
        self.image_base = image_base
        self.image_left = image_left
        self.image_right = image_right
        super().__init__(x, y, image_base)
        self.dir = "stop"

    def update(self):
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT] and self.rect.left > 0:
            self.rect.left -= 8
            self.image = self.image_left
            self.dir = "left"
        elif keys[pg.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.left += 8
            self.image = self.image_right
            self.dir = "right"
        else:
            self.image = self.image_base
            self.dir = "stop"


class Ball(Sprite):
    def __init__(self, x, y, image, velocity):
        self.base_image = image
        super().__init__(x, y, image)
        self.SPEED = velocity
        self.velocityx = velocity
        self.velocityy = -velocity
        self.angle = 0
        self.dir = "stop"

    def update(self):
        self.rect.left += self.velocityx
        self.rect.top += self.velocityy
        if self.dir == "right":
            self.angle += 10
        elif self.dir == "left":
            self.angle -= 10
        self.image = pg.transform.rotate(self.base_image, self.angle)
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.velocityx *= -1
        if self.rect.top < 0:
            self.velocityy = self.SPEED
        if self.rect.bottom > HEIGHT:
            return True
        return False

    def change_velocity(self, player):
        self.velocityy = -self.SPEED
        self.dir = player.dir
        if player.dir == "right":
            self.velocityx += 2
        elif player.dir == "left":
            self.velocityx -= 2
        self.velocityx = max(-6, min(6, self.velocityx))


def reset_game():
    global ball, player, score, label, blocks
    ball = Ball(WIDTH // 2, HEIGHT // 2, image_ball, 4)
    player = Player(WIDTH // 2 - 50, HEIGHT - 60, image_platform1, image_platform2, image_platform3)
    score = 0
    label = TextLabel(370, 470, 28, color=BLUE)
    label.set_text(f"Score: {score}")
    blocks = []
    for i in range(15):
        row, col = i // 5, i % 5
        blocks.append(Sprite(50 + col * 80, 20 + row * 40,
                             [image_block1, image_block2, image_block3][row]))


btn_play = Button(150, 150, 200, 50, "ГРАТИ", GREEN, (0, 200, 0))
btn_info = Button(150, 220, 200, 50, "ПРО ГРУ", BLUE, (0, 0, 200))
btn_exit = Button(150, 290, 200, 50, "ВИХІД", RED, (200, 0, 0))
btn_back = Button(150, 350, 200, 50, "НАЗАД", GRAY, (100, 100, 100))

STATE_MENU = 0
STATE_GAME = 1
STATE_INFO = 2
STATE_WIN = 3
STATE_GAMEOVER = 4

current_state = STATE_MENU

clock = pg.time.Clock()
reset_game()

while True:
    events = pg.event.get()
    for event in events:
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

        if current_state == STATE_MENU:
            if btn_play.is_clicked(event):
                reset_game()
                current_state = STATE_GAME
            if btn_info.is_clicked(event):
                current_state = STATE_INFO
            if btn_exit.is_clicked(event):
                pg.quit()
                sys.exit()

        elif current_state == STATE_INFO:
            if btn_back.is_clicked(event):
                current_state = STATE_MENU

        elif current_state in (STATE_WIN, STATE_GAMEOVER):
            if btn_back.is_clicked(event):
                current_state = STATE_MENU

    screen.blit(image_bg, (0, 0))

    if current_state == STATE_MENU:
        title = TextLabel(WIDTH // 2, 80, 50, GREEN, True)
        title.set_text("ARKANOID BY KOSTIA")
        title.draw(screen)
        btn_play.draw(screen)
        btn_info.draw(screen)
        btn_exit.draw(screen)

    elif current_state == STATE_INFO:
        info = TextLabel(WIDTH // 2, HEIGHT // 2, 30, WHITE, True)
        info.set_text("Керуйте стрілками та переможіть!")
        info.draw(screen)
        btn_back.draw(screen)

    elif current_state == STATE_GAME:
        if ball.update():
            current_state = STATE_GAMEOVER

        player.update()

        if player.collide(ball):
            ball.change_velocity(player)

        for b in blocks[:]:
            if b.collide(ball):
                if ball.velocityy > 0:
                    ball.velocityy = -ball.SPEED
                else:
                    ball.velocityy = ball.SPEED

                blocks.remove(b)
                score += 100
                label.set_text(f"Score: {score}")

                if score >= 1500:
                    current_state = STATE_WIN

            b.draw(screen)

        ball.draw(screen)
        label.draw(screen)
        player.draw(screen)

    elif current_state == STATE_WIN:
        win_text = TextLabel(WIDTH // 2, HEIGHT // 2 - 50, 50, GREEN, True)
        win_text.set_text("ВИ ПЕРЕМОГЛИ!")
        win_text.draw(screen)
        btn_back.draw(screen)

    elif current_state == STATE_GAMEOVER:
        lose_text = TextLabel(WIDTH // 2, HEIGHT // 2 - 50, 60, RED, True)
        lose_text.set_text("GAME OVER")
        lose_text.draw(screen)
        btn_back.draw(screen)

    pg.display.flip()
    clock.tick(50)