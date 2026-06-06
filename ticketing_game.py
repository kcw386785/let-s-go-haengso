import pygame
import sys
import os
import time
import random

# ─── 색상 정의 ────────────────────────────────────────────
WHITE   = (255, 255, 255)
BLACK   = (0,   0,   0)
GRAY    = (180, 180, 180)
DARK    = (30,  30,  30)
GREEN   = (50,  200, 100)
RED     = (220, 60,  60)
YELLOW  = (255, 220, 0)
BLUE    = (60,  120, 220)
ORANGE  = (255, 140, 0)

# ─── 공통 유틸 ────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "NanumGothic.ttf")

def draw_text(surface, text, size, color, x, y, center=True):
    font = pygame.font.Font(FONT_PATH, size)
    img  = font.render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(img, rect)

def draw_text_outline(surface, text, size, color, x, y,
                      outline_color=(0, 0, 0), thickness=2, bold=True):
    font = pygame.font.Font(FONT_PATH, size)
    font.bold = bold
    for dx in range(-thickness, thickness + 1):
        for dy in range(-thickness, thickness + 1):
            if dx == 0 and dy == 0:
                continue
            img  = font.render(text, True, outline_color)
            rect = img.get_rect(center=(x + dx, y + dy))
            surface.blit(img, rect)
    img  = font.render(text, True, color)
    rect = img.get_rect(center=(x, y))
    surface.blit(img, rect)

def draw_button_3d(surface, rect, text, size, hovered, pressed=False):
    font = pygame.font.Font(FONT_PATH, size)
    font.bold = True
    offset = 3 if pressed else 0

    # 그림자
    shadow_rect = pygame.Rect(rect.x + 4, rect.y + 6, rect.width, rect.height)
    pygame.draw.rect(surface, (20, 50, 120), shadow_rect, border_radius=12)

    # 본체
    body_rect = pygame.Rect(rect.x, rect.y + offset, rect.width, rect.height)
    btn_color = (100, 170, 255) if hovered else (60, 120, 220)
    pygame.draw.rect(surface, btn_color, body_rect, border_radius=12)

    # 상단 하이라이트
    hl_rect = pygame.Rect(body_rect.x + 6, body_rect.y + 5,
                          body_rect.width - 12, body_rect.height // 3)
    hl = pygame.Surface((hl_rect.width, hl_rect.height), pygame.SRCALPHA)
    hl.fill((255, 255, 255, 50))
    surface.blit(hl, hl_rect.topleft)

    # 테두리
    border_color = (180, 220, 255) if hovered else (100, 160, 240)
    pygame.draw.rect(surface, border_color, body_rect, 2, border_radius=12)

    # 텍스트 외곽선 + 본문
    tx, ty = body_rect.centerx, body_rect.centery
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        img  = font.render(text, True, (20, 50, 120))
        rect_t = img.get_rect(center=(tx + dx, ty + dy))
        surface.blit(img, rect_t)
    img  = font.render(text, True, WHITE)
    rect_t = img.get_rect(center=(tx, ty))
    surface.blit(img, rect_t)

def draw_timer_bar(surface, elapsed, limit, x, y, w, h):
    """남은 시간을 막대로 표시. 촉박할수록 빨간색."""
    ratio     = max(0, 1 - elapsed / limit)
    bar_color = GREEN if ratio > 0.5 else (YELLOW if ratio > 0.25 else RED)
    pygame.draw.rect(surface, GRAY,      (x, y, w, h),           border_radius=6)
    pygame.draw.rect(surface, bar_color, (x, y, int(w * ratio), h), border_radius=6)
    pygame.draw.rect(surface, WHITE,     (x, y, w, h), 2,         border_radius=6)

# ══════════════════════════════════════════════════════════
# 미션 1 — 타이밍 바 클릭
#   움직이는 마커가 초록 구간 안에 있을 때 SPACE를 눌러야 함
# ══════════════════════════════════════════════════════════

class Mission1:
    TIME_LIMIT  = 5.0     # 초
    BAR_X, BAR_Y = 100, 300
    BAR_W, BAR_H = 600, 40
    ZONE_W      = 100     # 성공 구간 너비
    MARKER_SPEED = 400    # px/s

    def __init__(self, screen):
        self.screen = screen
        path        = os.path.join(BASE_DIR, "assets", "bg_ticketing.jpg")
        bg          = pygame.image.load(path).convert()
        self.bg     = pygame.transform.scale(bg, (800, 600))
        self.marker_x  = self.BAR_X
        self.direction = 1
        self.start     = time.time()
        # 초록 구간 위치는 매번 랜덤
        self.zone_x = random.randint(self.BAR_X + 20,
                                     self.BAR_X + self.BAR_W - self.ZONE_W - 20)
        self.result = None   # None / "success" / "fail"

    def update(self, dt):
        if self.result:
            return
        # 마커 이동
        self.marker_x += self.MARKER_SPEED * self.direction * dt
        if self.marker_x >= self.BAR_X + self.BAR_W:
            self.marker_x  = self.BAR_X + self.BAR_W
            self.direction = -1
        elif self.marker_x <= self.BAR_X:
            self.marker_x  = self.BAR_X
            self.direction = 1
        # 시간 초과
        if time.time() - self.start >= self.TIME_LIMIT:
            self.result = "fail"

    def handle_event(self, event):
        if self.result:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            in_zone = self.zone_x <= self.marker_x <= self.zone_x + self.ZONE_W
            self.result = "success" if in_zone else "fail"

    def draw(self):
        s = self.screen
        s.blit(self.bg, (0, 0))
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        s.blit(overlay, (0, 0))

    # 미션 제목 + 설명
        draw_text_outline(s, "정확한 시간에 맞춰 신청하자!", 38,
                      (80, 240, 180), 400, 70,
                      outline_color=(0, 80, 60), thickness=3)
        draw_text_outline(s, "마커가 초록 구간에 들어왔을 때  SPACE !",
                      22, WHITE, 400, 125,
                      outline_color=(0, 0, 0), thickness=2)

    # 타임바
        elapsed = time.time() - self.start
        draw_timer_bar(s, elapsed, self.TIME_LIMIT, 200, 185, 400, 18)
        draw_text_outline(s, f"{max(0, self.TIME_LIMIT - elapsed):.1f}s",
                      20, YELLOW, 400, 170,
                      outline_color=(80, 40, 0), thickness=1)

    # 리듬 바 트랙
        pygame.draw.rect(s, GRAY,
                     (self.BAR_X, self.BAR_Y, self.BAR_W, self.BAR_H),
                     border_radius=8)
    # 성공 구간
        pygame.draw.rect(s, GREEN,
                     (self.zone_x, self.BAR_Y, self.ZONE_W, self.BAR_H),
                     border_radius=8)
    # 마커
        pygame.draw.rect(s, WHITE,
                     (int(self.marker_x) - 3, self.BAR_Y - 6, 6, self.BAR_H + 12),
                     border_radius=3)

    # SPACE 안내 버튼 느낌으로
        key_rect = pygame.Rect(300, 365, 200, 46)
        pygame.draw.rect(s, (60, 60, 60), key_rect, border_radius=8)
        pygame.draw.rect(s, (180, 180, 180), key_rect, 2, border_radius=8)
        draw_text_outline(s, "[ SPACE ]", 22, YELLOW, 400, 388,
                      outline_color=(0, 0, 0), thickness=1)

    # 결과
        if self.result == "success":
            draw_text_outline(s, "성공!", 56, GREEN, 400, 470,
                          outline_color=(0, 60, 0), thickness=3)
        elif self.result == "fail":
            draw_text_outline(s, "실패...", 56, RED, 400, 470,
                          outline_color=(60, 0, 0), thickness=3)

    def is_done(self):
        return self.result is not None

# ══════════════════════════════════════════════════════════
# 미션 2 — 연속 클릭 (클릭 수 채우기)
#   제한 시간 안에 버튼을 N번 클릭해야 함
# ══════════════════════════════════════════════════════════
class Mission2:
    TIME_LIMIT  = 4.0
    TARGET_CLICKS = 15

    def __init__(self, screen):
        self.screen = screen
        path        = os.path.join(BASE_DIR, "assets", "bg_ticketing.jpg")
        bg          = pygame.image.load(path).convert()
        self.bg     = pygame.transform.scale(bg, (800, 600))
        self.clicks  = 0
        self.start   = time.time()
        self.result  = None
        # 클릭 버튼 영역
        self.btn_rect = pygame.Rect(250, 280, 300, 80)

    def update(self, dt):
        if self.result:
            return
        if time.time() - self.start >= self.TIME_LIMIT:
            self.result = "success" if self.clicks >= self.TARGET_CLICKS else "fail"

    def handle_event(self, event):
        if self.result:
            return
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.btn_rect.collidepoint(event.pos):
                self.clicks += 1
                if self.clicks >= self.TARGET_CLICKS:
                    self.result = "success"

    def draw(self):
        s = self.screen
        s.blit(self.bg, (0, 0))
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        s.blit(overlay, (0, 0))

    # 미션 제목 + 설명
        draw_text_outline(s, "경쟁자가 많다! 빠르게 티켓을 얻어야 한다!", 38,
                        (80, 240, 180), 400, 70,
                        outline_color=(0, 80, 60), thickness=3)
        draw_text_outline(s, f"버튼을 {self.TARGET_CLICKS}번 클릭하세요!",
                        22, WHITE, 400, 125,
                        outline_color=(0, 0, 0), thickness=2)

        elapsed = time.time() - self.start
        draw_timer_bar(s, elapsed, self.TIME_LIMIT, 200, 175, 400, 18)
        draw_text_outline(s, f"{max(0, self.TIME_LIMIT - elapsed):.1f}s",
                         20, YELLOW, 400, 160,
                         outline_color=(80, 40, 0), thickness=1)

    # 진행도 바
        ratio = min(1.0, self.clicks / self.TARGET_CLICKS)
        pygame.draw.rect(s, GRAY,  (100, 220, 600, 22), border_radius=6)
        pygame.draw.rect(s, BLUE,  (100, 220, int(600 * ratio), 22), border_radius=6)
        pygame.draw.rect(s, WHITE, (100, 220, 600, 22), 2, border_radius=6)
        draw_text_outline(s, f"{self.clicks} / {self.TARGET_CLICKS}",
                         20, WHITE, 400, 231,
                        outline_color=(0, 0, 0), thickness=1)

    # 클릭 버튼 — 3D 스타일
        mx, my = pygame.mouse.get_pos()
        hovered = self.btn_rect.collidepoint(mx, my) and not self.result
        pressed = hovered and pygame.mouse.get_pressed()[0]
        if not self.result:
            draw_button_3d(s, self.btn_rect, "클릭 !", 32, hovered, pressed)
        else:
        # 완료 후 버튼 흐리게
            pygame.draw.rect(s, GRAY, self.btn_rect, border_radius=12)
            draw_text_outline(s, "클릭 !", 32, DARK,
                            self.btn_rect.centerx, self.btn_rect.centery,
                             outline_color=(0, 0, 0), thickness=1)

    # 결과
        if self.result == "success":
            draw_text_outline(s, "완료!", 56, GREEN, 400, 440,
                             outline_color=(0, 60, 0), thickness=3)
        elif self.result == "fail":
            draw_text_outline(s, f"실패...  ({self.clicks}/{self.TARGET_CLICKS})",
                             42, RED, 400, 440,
                             outline_color=(60, 0, 0), thickness=3)

    def is_done(self):
        return self.result is not None

# ══════════════════════════════════════════════════════════
# 미션 3 — 최종 결제 버튼 (정확한 타이밍)
#   카운트다운이 0이 되는 순간 ENTER를 눌러야 함
# ══════════════════════════════════════════════════════════
class Mission3:
    COUNTDOWN   = 3.0   # 이 시간 후에 버튼 활성화
    WINDOW      = 0.6   # 활성화 후 클릭 가능한 창

    def __init__(self, screen):
        self.screen = screen
        path        = os.path.join(BASE_DIR, "assets", "bg_ticketing.jpg")
        bg          = pygame.image.load(path).convert()
        self.bg     = pygame.transform.scale(bg, (800, 600))
        self.start   = time.time()
        self.result  = None
        self.pressed = False

    def update(self, dt):
        if self.result:
            return
        elapsed = time.time() - self.start
        # 클릭 창이 지나면 실패
        if elapsed > self.COUNTDOWN + self.WINDOW and not self.pressed:
            self.result = "fail"

    def handle_event(self, event):
        if self.result or self.pressed:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            elapsed = time.time() - self.start
            self.pressed = True
            if self.COUNTDOWN <= elapsed <= self.COUNTDOWN + self.WINDOW:
                self.result = "success"
            else:
                self.result = "fail"

    def draw(self):
        s       = self.screen
        elapsed = time.time() - self.start
        s.blit(self.bg, (0, 0))
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        s.blit(overlay, (0, 0))

    # 미션 제목
        draw_text_outline(s, "마지막... 최종 결제!", 38,
                        (80, 240, 180), 400, 70,
                        outline_color=(0, 80, 60), thickness=3)

        remaining = max(0, self.COUNTDOWN - elapsed)

        if elapsed < self.COUNTDOWN:
        # 카운트다운 숫자
            draw_text_outline(s, f"{remaining:.1f}", 80,
                            ORANGE, 400, 290,
                            outline_color=(100, 40, 0), thickness=4)
            draw_text_outline(s, "준비하세요...", 26, GRAY, 400, 410,
                            outline_color=(0, 0, 0), thickness=2)
        else:
            window_left = max(0, self.COUNTDOWN + self.WINDOW - elapsed)
            if window_left > 0 and not self.pressed:
            # 활성화 버튼 — 3D 스타일로 강조
                active_rect = pygame.Rect(150, 230, 500, 110)
                draw_button_3d(s, active_rect, "SPACE!", 48,
                            hovered=True, pressed=False)
                draw_timer_bar(s, self.WINDOW - window_left,
                            self.WINDOW, 150, 360, 500, 14)

    # 결과
        if self.result == "success":
            draw_text_outline(s, " 티켓 획득!", 60, GREEN, 400, 470,
                            outline_color=(0, 60, 0), thickness=3)
        elif self.result == "fail":
            draw_text_outline(s, "다시 도전해보자...", 48, RED, 400, 470,
                            outline_color=(60, 0, 0), thickness=3)

    def is_done(self):
        return self.result is not None

# ══════════════════════════════════════════════════════════
# 메인 티켓팅 게임 컨트롤러
# ══════════════════════════════════════════════════════════
class TicketingGame:
    def __init__(self, screen):
        self.screen  = screen
        self.clock   = pygame.time.Clock()
        path        = os.path.join(BASE_DIR, "assets", "bg_ticketing.jpg")
        bg          = pygame.image.load(path).convert()
        self.bg     = pygame.transform.scale(bg, (800, 600))
        self._init_stage(1)

    def _init_stage(self, stage):
        self.stage = stage
        if stage == 1:
            self.mission = Mission1(self.screen)
        elif stage == 2:
            self.mission = Mission2(self.screen)
        elif stage == 3:
            self.mission = Mission3(self.screen)
        else:
            self.mission = None   # 모두 클리어

    def run(self):
        """게임 루프. 'clear' or 'fail' 반환."""
        while True:
            dt = self.clock.tick(60) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return "quit"
                if self.mission:
                    self.mission.handle_event(event)

            if self.mission:
                self.mission.update(dt)
                self.mission.draw()

                # 미션 완료 처리
                if self.mission.is_done():
                    pygame.display.flip()
                    pygame.time.wait(1200)   # 결과 잠깐 보여주기

                    if self.mission.result == "fail":
                        return "fail"
                    else:
                        # 다음 미션으로
                        next_stage = self.stage + 1
                        if next_stage > 3:
                            self._show_clear()
                            return "clear"
                        self._init_stage(next_stage)

            pygame.display.flip()

    def _show_clear(self):
        self.screen.blit(self.bg, (0, 0))            # fill(DARK) → 배경 이미지
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        draw_text_outline(self.screen, "티켓 예매 성공!", 56, GREEN, 400, 220,
                      outline_color=(0, 60, 0), thickness=0, bold=True)
        draw_text(self.screen, "축하합니다! 이제 체험하러 갈 수 있어요!", 28, WHITE, 400, 310)
        draw_text(self.screen, "아무 키나 눌러 계속...", 20, GRAY, 400, 420)
        pygame.display.flip()
        self._wait_key()

    def _wait_key(self):
        while True:
            for event in pygame.event.get():
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()