#퀴즈 게임 로직

import pygame
import sys
import os
import time
import random
from quiz_data import QUESTIONS

# ─── 색상 ─────────────────────────────────────────────────
WHITE  = (255, 255, 255)
BLACK  = (0,   0,   0)
GRAY   = (160, 160, 160)
DARK   = (30,  30,  30)
GREEN  = (50,  200, 100)
RED    = (220, 60,  60)
YELLOW = (255, 220, 0)
BLUE   = (60,  120, 220)
ORANGE = (255, 140, 0)

LEVEL_COLOR = {"easy": GREEN, "normal": YELLOW, "hard": RED}
LEVEL_LABEL = {"easy": "쉬움", "normal": "보통", "hard": "어려움"}

# ─── 유틸 ─────────────────────────────────────────────────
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

def draw_wrapped_text(surface, text, size, color, x, y, max_width):
    font    = pygame.font.Font(FONT_PATH, size)
    lines   = []
    current = ""
    for char in text:
        test = current + char
        if font.size(test)[0] > max_width:
            lines.append(current)
            current = char
        else:
            current = test
    if current:
        lines.append(current)

    for i, line in enumerate(lines):
        img  = font.render(line, True, color)
        rect = img.get_rect(center=(x, y + i * (size + 6)))
        surface.blit(img, rect)
    return len(lines) * (size + 6)

def draw_timer_bar(surface, elapsed, limit, x, y, w, h):
    ratio     = max(0, 1 - elapsed / limit)
    bar_color = GREEN if ratio > 0.5 else (YELLOW if ratio > 0.25 else RED)
    pygame.draw.rect(surface, GRAY,      (x, y, w, h),              border_radius=6)
    pygame.draw.rect(surface, bar_color, (x, y, int(w * ratio), h), border_radius=6)
    pygame.draw.rect(surface, WHITE,     (x, y, w, h), 2,           border_radius=6)

# ══════════════════════════════════════════════════════════
# OX 문제 화면
# ══════════════════════════════════════════════════════════
class OXQuestion:
    TIME_LIMIT = 10.0

    def __init__(self, screen, data):
        self.screen  = screen
        self.data    = data
        self.start   = time.time()
        self.chosen  = None   # "O" / "X" / None
        self.correct = None   # True / False
        path     = os.path.join(BASE_DIR, "assets", "bg_quiz.jpg")
        bg       = pygame.image.load(path).convert()
        self.bg  = pygame.transform.scale(bg, (800, 600))
        # 버튼 영역
        self.btn_O = pygame.Rect(130, 320, 200, 100)
        self.btn_X = pygame.Rect(470, 320, 200, 100)
    

    def handle_event(self, event):
        if self.chosen:
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_o:
                self._judge("O")
            elif event.key == pygame.K_x:
                self._judge("X")
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.btn_O.collidepoint(event.pos):
                self._judge("O")
            elif self.btn_X.collidepoint(event.pos):
                self._judge("X")

    def _judge(self, choice):
        self.chosen  = choice
        self.correct = (choice == self.data["answer"])

    def update(self):
        if not self.chosen and time.time() - self.start >= self.TIME_LIMIT:
            self.chosen  = "시간초과"
            self.correct = False

    def draw(self):
        s       = self.screen
        elapsed = time.time() - self.start
        s.blit(self.bg, (0, 0))
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        s.blit(overlay, (0, 0))

        # 난이도 뱃지
        lv    = self.data["level"]
        label = f"[ {LEVEL_LABEL[lv]} ]"
        draw_text(s, label, 20, LEVEL_COLOR[lv], 400, 40)

        # 문제
        draw_wrapped_text(s, self.data["question"], 28, WHITE, 400, 120, 680)

        # 타이머
        draw_timer_bar(s, elapsed, self.TIME_LIMIT, 100, 220, 600, 16)

        # O / X 버튼
        o_color = (40, 180, 90)  if not self.chosen else (GREEN if self.data["answer"] == "O" else GRAY)
        x_color = (200, 50, 50)  if not self.chosen else (RED   if self.data["answer"] == "X" else GRAY)
        pygame.draw.rect(s, o_color, self.btn_O, border_radius=16)
        pygame.draw.rect(s, x_color, self.btn_X, border_radius=16)
        draw_text(s, "O",  64, WHITE, self.btn_O.centerx, self.btn_O.centery)
        draw_text(s, "X",  64, WHITE, self.btn_X.centerx, self.btn_X.centery)
        draw_text(s, "[ O 키 ]", 18, GRAY, self.btn_O.centerx, self.btn_O.bottom + 16)
        draw_text(s, "[ X 키 ]", 18, GRAY, self.btn_X.centerx, self.btn_X.bottom + 16)

        # 결과 + 해설
        if self.chosen:
            if self.correct:
                draw_text(s, "정답!", 40, GREEN, 400, 460)
            else:
                draw_text(s, f"오답  (정답: {self.data['answer']})", 36, RED, 400, 460)
            draw_text(s, self.data["comment"], 20, YELLOW, 400, 510)
            draw_text(s, "아무 키나 눌러 계속...", 18, GRAY, 400, 555)

    def is_done(self):
        return self.chosen is not None

# ══════════════════════════════════════════════════════════
# 객관식 문제 화면
# ══════════════════════════════════════════════════════════
class MCQuestion:
    TIME_LIMIT = 15.0

    def __init__(self, screen, data):
        self.screen  = screen
        self.data    = data
        self.start   = time.time()
        self.chosen  = None   # 선택한 인덱스 or "시간초과"
        self.correct = None
        path     = os.path.join(BASE_DIR, "assets", "bg_quiz.jpg")
        bg       = pygame.image.load(path).convert()
        self.bg  = pygame.transform.scale(bg, (800, 600))
        # 보기 버튼 (2×2 배치)
        self.btns = [
            pygame.Rect(80,  290, 260, 60),
            pygame.Rect(460, 290, 260, 60),
            pygame.Rect(80,  370, 260, 60),
            pygame.Rect(460, 370, 260, 60),
        ]

    

    def handle_event(self, event):
        if self.chosen is not None:
            return
        if event.type == pygame.KEYDOWN:
            key_map = {pygame.K_1: 0, pygame.K_2: 1,
                       pygame.K_3: 2, pygame.K_4: 3}
            if event.key in key_map:
                self._judge(key_map[event.key])
        if event.type == pygame.MOUSEBUTTONDOWN:
            for i, btn in enumerate(self.btns):
                if btn.collidepoint(event.pos):
                    self._judge(i)

    def _judge(self, idx):
        self.chosen  = idx
        self.correct = (idx == self.data["answer"])

    def update(self):
        if self.chosen is None and time.time() - self.start >= self.TIME_LIMIT:
            self.chosen  = "시간초과"
            self.correct = False

    def draw(self):
        s       = self.screen
        elapsed = time.time() - self.start
        s.blit(self.bg, (0, 0))
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        s.blit(overlay, (0, 0))

        lv = self.data["level"]
        draw_text(s, f"[ {LEVEL_LABEL[lv]} ]", 20, LEVEL_COLOR[lv], 400, 40)

        draw_wrapped_text(s, self.data["question"], 26, WHITE, 400, 120, 680)

        draw_timer_bar(s, elapsed, self.TIME_LIMIT, 100, 230, 600, 16)
        draw_text(s, f"{max(0, self.TIME_LIMIT - elapsed):.0f}s", 18, YELLOW, 740, 238)

        # 보기 버튼
        for i, (btn, choice) in enumerate(zip(self.btns, self.data["choices"])):
            if self.chosen is None:
                color = BLUE
            elif i == self.data["answer"]:
                color = GREEN           # 정답은 항상 초록
            elif i == self.chosen:
                color = RED             # 내가 고른 오답은 빨강
            else:
                color = (60, 60, 80)    # 나머지는 흐리게

            pygame.draw.rect(s, color, btn, border_radius=10)
            draw_text(s, f"{i+1}. {choice}", 20, WHITE, btn.centerx, btn.centery)

        draw_text(s, "키보드 1·2·3·4 또는 마우스로 선택", 17, GRAY, 400, 450)

        if self.chosen is not None:
            if self.correct:
                draw_text(s, "정답!", 40, GREEN, 400, 490)
            else:
                correct_text = self.data["choices"][self.data["answer"]]
                draw_text(s, f"오답  (정답: {correct_text})", 30, RED, 400, 490)
            draw_text(s, self.data["comment"], 19, YELLOW, 400, 530)
            draw_text(s, "아무 키나 눌러 계속...", 18, GRAY, 400, 565)

    def is_done(self):
        return self.chosen is not None

# ══════════════════════════════════════════════════════════
# 퀴즈 게임 컨트롤러
# ══════════════════════════════════════════════════════════


class QuizGame:
    # 난이도별 출제 개수 설정
    PICK = {
        "easy":   3,
        "normal": 4,
        "hard":   3,
    }

    def __init__(self, screen):
        path     = os.path.join(BASE_DIR, "assets", "bg_quiz.jpg")
        bg       = pygame.image.load(path).convert()
        self.bg  = pygame.transform.scale(bg, (800, 600))
        self.screen    = screen
        self.clock     = pygame.time.Clock()
        # ─── 난이도별로 분리 후 랜덤 추출 ──────────────────
        pool = {}
        for level in ("easy", "normal", "hard"):
            pool[level] = [q for q in QUESTIONS if q["level"] == level]

        selected = []
        for level, count in self.PICK.items():
            picked = random.sample(pool[level], count)
            selected.extend(picked)

        # ─── 쉬움 → 보통 → 어려움 순서 유지 ───────────────
        order = {"easy": 0, "normal": 1, "hard": 2}
        self.questions = sorted(selected, key=lambda q: order[q["level"]])

        self.index  = 0
        self.score  = 0
        self.total  = len(self.questions)   # 항상 7
        self._load_question()
        self.wrong_list = []   # 오답 문제 저장

    def _load_question(self):
        data = self.questions[self.index]
        if data["type"] == "ox":
            self.current = OXQuestion(self.screen, data)
        else:
            self.current = MCQuestion(self.screen, data)

    def _wait_next(self):
        """결과 화면에서 키 입력 대기."""
        while True:
            self.clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return

    def run(self):
        while True:
            dt = self.clock.tick(60) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return
                self.current.handle_event(event)

            self.current.update()
            self.current.draw()

            # 헤더: 진행도 표시
            progress = f"{self.index + 1} / {self.total}"
            draw_text(self.screen, progress, 20, GRAY, 720, 20)

            pygame.display.flip()

            # 문제 완료 처리
            if self.current.is_done():
                if self.current.correct:
                    self.score += 1
                else:
                    self.wrong_list.append(self.current.data)  # ← 오답 저장
                pygame.display.flip()
                self._wait_next()

                self.index += 1
                if self.index >= self.total:
                    return
                self._load_question()