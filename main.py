#main 파일
import pygame
import sys
import os
from quiz_game import QuizGame
from ticketing_game import TicketingGame

pygame.init()
SCREEN_W, SCREEN_H = 800, 600
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("행소박물관에 가자!")
clock = pygame.time.Clock()

# ─── 이미지 로드 ──────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_bg(filename):
    """이미지를 불러와서 화면 크기(800x600)에 맞게 조정."""
    path = os.path.join(BASE_DIR, "assets", filename)
    img  = pygame.image.load(path).convert()
    return pygame.transform.scale(img, (SCREEN_W, SCREEN_H))

BG_MAIN      = load_bg("bg_main.jpg")       # 타이틀 화면 배경
BG_NARRATION = load_bg("bg_narration.jpg")  # 나레이션 화면 배경
BG_RESULT    = load_bg("bg_result.jpg")     # 결과 화면 배경

# ─── 색상 ─────────────────────────────────────────────────
DARK    = (20,  20,  30)
WHITE   = (255, 255, 255)
GRAY    = (150, 150, 150)
YELLOW  = (255, 220,  0)
GREEN   = (50,  200, 100)
RED     = (220,  60,  60)
BLUE    = (60,  120, 220)
ORANGE  = (220, 130,  40)

LEVEL_COLOR = {"easy": GREEN, "normal": YELLOW, "hard": RED}
LEVEL_LABEL = {"easy": "쉬움", "normal": "보통", "hard": "어려움"}

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "NanumGothic.ttf")

def draw_text(surface, text, size, color, x, y):
    font = pygame.font.Font(FONT_PATH, size)  # SysFont → Font
    img  = font.render(text, True, color)
    rect = img.get_rect(center=(x, y))
    surface.blit(img, rect)

def draw_text_left(surface, text, size, color, x, y):
    """왼쪽 정렬 텍스트"""
    font = pygame.font.Font(FONT_PATH, size)
    img  = font.render(text, True, color)
    rect = img.get_rect(topleft=(x, y))
    surface.blit(img, rect)

def wait_for_key():
    """아무 키나 누를 때까지 대기."""
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                return
            
def draw_text_outline(surface, text, size, color, x, y,
                      outline_color=(0, 0, 0), thickness=2):
    """외곽선 텍스트"""
    font = pygame.font.Font(FONT_PATH, size)
    font.bold = True  # 굵게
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

def draw_text_box(surface, text, size, color, x, y,
                  padding=16, box_alpha=160):
    """반투명 박스 + 텍스트"""
    font   = pygame.font.Font(FONT_PATH, size)
    font.bold = True  # 굵게
    img    = font.render(text, True, color)
    tw, th = img.get_size()
    box    = pygame.Surface((tw + padding * 2, th + padding), pygame.SRCALPHA)
    box.fill((0, 0, 0, box_alpha))
    surface.blit(box, (x - tw // 2 - padding, y - th // 2 - padding // 2))
    rect = img.get_rect(center=(x, y))
    surface.blit(img, rect)

def draw_button_3d(surface, rect, text, size, hovered, pressed=False):
    """입체감 있는 버튼"""
    font = pygame.font.Font(FONT_PATH, size)
    font.bold = True

    # 눌렸을 때 버튼이 아래로 살짝 내려가는 효과
    offset = 3 if pressed else 0

    # ─── 그림자 (버튼 아래 어두운 사각형) ───────────────
    shadow_rect = pygame.Rect(rect.x + 4, rect.y + 6, rect.width, rect.height)
    pygame.draw.rect(surface, (20, 50, 120), shadow_rect, border_radius=12)

    # ─── 버튼 본체 ────────────────────────────────────────
    body_rect = pygame.Rect(rect.x, rect.y + offset, rect.width, rect.height)
    btn_color = (100, 170, 255) if hovered else (60, 120, 220)
    pygame.draw.rect(surface, btn_color, body_rect, border_radius=12)

    # ─── 버튼 상단 하이라이트 (밝은 줄) ──────────────────
    highlight_rect = pygame.Rect(body_rect.x + 6, body_rect.y + 5,
                                 body_rect.width - 12, body_rect.height // 3)
    highlight = pygame.Surface((highlight_rect.width, highlight_rect.height),
                                pygame.SRCALPHA)
    highlight.fill((255, 255, 255, 50))   # 흰색 반투명
    surface.blit(highlight, highlight_rect.topleft)

    # ─── 테두리 ───────────────────────────────────────────
    border_color = (180, 220, 255) if hovered else (100, 160, 240)
    pygame.draw.rect(surface, border_color, body_rect, 2, border_radius=12)

    # ─── 텍스트 (외곽선 포함) ─────────────────────────────
    tx, ty = body_rect.centerx, body_rect.centery
    # 외곽선
    for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
        img  = font.render(text, True, (20, 50, 120))
        rect_t = img.get_rect(center=(tx + dx, ty + dy))
        surface.blit(img, rect_t)
    # 본문
    img  = font.render(text, True, WHITE)
    rect_t = img.get_rect(center=(tx, ty))
    surface.blit(img, rect_t)

def wrong_note_screen(wrong_list):
    """오답노트 화면 — 틀린 문제와 정답/해설 표시"""

    # 스크롤 변수
    scroll_y  = 0
    ITEM_H    = 160    # 문제 한 개당 높이
    scroll_max = max(0, len(wrong_list) * ITEM_H - 400)

    # 닫기 버튼
    btn_close = pygame.Rect(SCREEN_W - 120, 20, 100, 40)

    font_path = FONT_PATH

    def draw_wrapped(surface, text, size, color, x, y, max_width):
        font    = pygame.font.Font(font_path, size)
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
            rect = img.get_rect(topleft=(x, y + i * (size + 4)))
            surface.blit(img, rect)
        return len(lines) * (size + 4)

    while True:
        clock.tick(60)
        screen.blit(BG_RESULT, (0, 0))
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        # 타이틀
        draw_text(screen, "오답노트", 38, YELLOW, SCREEN_W // 2, 45)

        # 오답이 없을 때
        if not wrong_list:
            draw_text(screen, "틀린 문제가 없습니다!  만점이에요!", 28, GREEN,
                      SCREEN_W // 2, SCREEN_H // 2)
        else:
            # 스크롤 가능한 영역 클리핑
            clip_rect = pygame.Rect(0, 80, SCREEN_W, SCREEN_H - 100)
            screen.set_clip(clip_rect)

            for i, q in enumerate(wrong_list):
                base_y = 90 + i * ITEM_H - scroll_y

                # 문제 박스 배경
                box = pygame.Surface((740, ITEM_H - 10), pygame.SRCALPHA)
                box.fill((255, 255, 255, 20))
                screen.blit(box, (30, base_y))
                pygame.draw.rect(screen, (100, 100, 100),
                                 (30, base_y, 740, ITEM_H - 10), 1,
                                 border_radius=8)

                # 번호 + 난이도
                lv_color = LEVEL_COLOR[q["level"]]
                draw_text_left(screen, f"Q{i+1}  [{LEVEL_LABEL[q['level']]}]",
                                18, lv_color, 60, base_y + 16)

                # 문제
                draw_wrapped(screen, q["question"],
                             20, WHITE, 60, base_y + 40, 680)

                # 정답
                if q["type"] == "ox":
                    answer_text = f"정답:  {q['answer']}"
                else:
                    answer_text = f"정답:  {q['choices'][q['answer']]}"
                draw_text_left(screen, answer_text, 19, GREEN,
                                60, base_y + 100)

                # 해설
                draw_text_left(screen, f"해설:  {q['comment']}", 17, YELLOW,
                                60, base_y + 126)

            screen.set_clip(None)   # 클리핑 해제

            # 스크롤 안내
            if scroll_max > 0:
                draw_text(screen, "↑ ↓ 방향키로 스크롤", 16, GRAY,
                          SCREEN_W // 2, SCREEN_H - 16)

        # 닫기 버튼
        mx, my = pygame.mouse.get_pos()
        hovered      = btn_close.collidepoint(mx, my)
        btn_color    = (200, 60, 60) if hovered else (150, 40, 40)
        pygame.draw.rect(screen, btn_color, btn_close, border_radius=8)
        draw_text(screen, "닫기", 20, WHITE,
                  btn_close.centerx, btn_close.centery)

        pygame.mouse.set_cursor(
            pygame.SYSTEM_CURSOR_HAND if hovered else pygame.SYSTEM_CURSOR_ARROW
        )

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key == pygame.K_DOWN:
                    scroll_y = min(scroll_y + 30, scroll_max)
                if event.key == pygame.K_UP:
                    scroll_y = max(scroll_y - 30, 0)
            if event.type == pygame.MOUSEWHEEL:
                scroll_y = max(0, min(scroll_y - event.y * 20, scroll_max))
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_close.collidepoint(event.pos):
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    return
                

# ══════════════════════════════════════════════════════════
# 1. 메인 화면 (버튼 클릭으로 시작)
# ══════════════════════════════════════════════════════════
def main_screen():
    btn = pygame.Rect(300, 380, 200, 60)   # 버튼 영역 (x, y, 너비, 높이)

    while True:
        clock.tick(60)
        mx, my = pygame.mouse.get_pos()
        screen.blit(BG_MAIN, (0, 0))

        # 텍스트 가독성을 위한 반투명 어두운 오버레이
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))   # 마지막 숫자가 투명도 (0~255)
        screen.blit(overlay, (0, 0))

        # 타이틀 — 굵게 + 외곽선
        draw_text_outline(screen, "행소박물관에 가자!", 52,
                  color=(255, 220, 80),       # 노란색 본문
                  x=400, y=160,
                  outline_color=(60, 30, 0),  # 어두운 외곽선
                  thickness=3)

# 부제목 — 굵게 + 반투명 박스
        draw_text_box(screen, "티켓을 구하고 전시물에 대해 알아보자", 22,
              color=WHITE,
              x=400, y=230,
              padding=14, box_alpha=150)

        # 버튼 — 마우스가 올라가면 밝아짐
        hovered  = btn.collidepoint(mx, my)
        pressed  = hovered and pygame.mouse.get_pressed()[0]  # 클릭 중일 때
        draw_button_3d(screen, btn, "박물관 가기", 26, hovered, pressed)

        # 커서 모양 변경 (호버 시 손가락)
        pygame.mouse.set_cursor(
            pygame.SYSTEM_CURSOR_HAND if hovered else pygame.SYSTEM_CURSOR_ARROW
        )

        draw_text(screen, "[ ESC ] 종료", 18, GRAY, 400, 500)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn.collidepoint(event.pos):
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    return   # 게임 시작

# ══════════════════════════════════════════════════════════
# 2. 나레이션 화면 (텍스트를 한 줄씩 순서대로 보여줌)
# ══════════════════════════════════════════════════════════
NARRATIONS = {
    # 티켓팅 전 — 게임 배경 설명
    "intro": [
        "당신은 계명의 K-STAR가 되고싶은 성실한 학생입니다.",
        "학업에 지쳐 힘들어하는 당신의 눈에 보인",
        "행소박물관 체험!!",
        "간단하고 재밌게 점수를 받을 절호의 기회!",
        "체험을 위한 신청을 하러 가보자",
        "",
        "[ SPACE ] 티켓팅 도전하기!",
    ],
    # 퀴즈 전 — 티켓을 얻은 이유 설명
    "pre_quiz": [
        "티켓 획득 성공!",
        "이제 체험 중 알 수 있는 퀴즈를 풀어보면서",
        "전시된 품목들을 알아보고",
        "재밌게 체험을 즐겨보자",
        "",
        "[ SPACE ] 퀴즈 시작하기!",
    ],
}

def narration_screen(key):
    lines     = NARRATIONS[key]
    visible   = 0          # 현재까지 보이는 줄 수
    timer     = 0.0
    INTERVAL  = 1.2        # 줄 등장 간격 (초)

    while True:
        dt = clock.tick(60) / 1000
        timer += dt

        # 일정 간격마다 한 줄씩 공개
        if visible < len(lines) and timer >= INTERVAL:
            visible += 1
            timer = 0.0

        screen.blit(BG_NARRATION, (0, 0))
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        # 줄 출력
        start_y = 160
        for i, line in enumerate(lines[:visible]):
            if line == "":
                continue
            # 마지막 줄(안내 문구)은 노란색으로 강조
            color = YELLOW if i == len(lines) - 1 else WHITE
            size  = 22 if i == len(lines) - 1 else 26
            draw_text(screen, line, size, color, 400, start_y + i * 54)

        # 모든 줄이 나온 뒤에만 계속 진행 가능
        if visible >= len(lines):
            draw_text(screen, "계속하려면 SPACE를 누르세요", 18, GRAY, 400, 550)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                # 모두 표시된 후에만 SPACE로 진행
                if event.key == pygame.K_SPACE and visible >= len(lines):
                    return

# ══════════════════════════════════════════════════════════
# 3. 최종 결과 화면
# ══════════════════════════════════════════════════════════
def final_result_screen(score, total, wrong_list):   # ← wrong_list 추가
    ratio = score / total if total > 0 else 0

    if ratio >= 0.8:
        grade, comment, color = "S등급", "완벽한 K-STAR가 될 수 있어요!", GREEN
    elif ratio >= 0.6:
        grade, comment, color = "A등급", "당신은 계명인!", BLUE
    elif ratio >= 0.4:
        grade, comment, color = "B등급", "조금만 더 노력해볼까요?", YELLOW
    else:
        grade, comment, color = "C등급", "학교를 더 알아가볼까요?", RED

    btn_retry = pygame.Rect(SCREEN_W - 170, 20, 150, 46)
    btn_wrong = pygame.Rect(SCREEN_W - 170, 76, 150, 46)  # ← 오답노트 버튼

    while True:
        clock.tick(60)
        mx, my = pygame.mouse.get_pos()
        screen.blit(BG_RESULT, (0, 0))
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        draw_text(screen, "— 최종 결과 —",           28, GRAY,  400, 100)
        draw_text(screen, f"{score} / {total} 정답",  42, WHITE, 400, 200)
        draw_text(screen, grade,                      60, color, 400, 290)
        draw_text(screen, comment,                    26, WHITE, 400, 370)
        draw_text(screen, "K-STAR를 향한 일보 전진!",  20, GRAY,  400, 440)
        draw_text(screen, "[ SPACE ] 처음으로  [ ESC ] 종료", 20, GRAY, 400, 540)

        # 퀴즈 다시 풀기 버튼
        hovered      = btn_retry.collidepoint(mx, my)
        btn_color    = (90, 160, 255) if hovered else (60, 120, 220)
        border_color = (150, 200, 255) if hovered else (80, 140, 220)
        pygame.draw.rect(screen, btn_color,    btn_retry, border_radius=10)
        pygame.draw.rect(screen, border_color, btn_retry, 2, border_radius=10)
        draw_text(screen, "퀴즈 다시 풀기", 18, WHITE,
                  btn_retry.centerx, btn_retry.centery)

        # 오답노트 버튼
        hovered_w      = btn_wrong.collidepoint(mx, my)
        btn_color_w    = (200, 140, 40) if hovered_w else (160, 100, 20)
        border_color_w = (255, 180, 80) if hovered_w else (200, 140, 40)
        pygame.draw.rect(screen, btn_color_w,    btn_wrong, border_radius=10)
        pygame.draw.rect(screen, border_color_w, btn_wrong, 2, border_radius=10)
        draw_text(screen, "오답노트", 18, WHITE,
                  btn_wrong.centerx, btn_wrong.centery)

        pygame.mouse.set_cursor(
            pygame.SYSTEM_CURSOR_HAND if (hovered or hovered_w)
            else pygame.SYSTEM_CURSOR_ARROW
        )

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if event.key == pygame.K_SPACE:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    return "home"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_retry.collidepoint(event.pos):
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    return "retry"
                if btn_wrong.collidepoint(event.pos):
                    wrong_note_screen(wrong_list)
                
# ══════════════════════════════════════════════════════════
# 4. 메인 루프 — 전체 흐름 연결
# ══════════════════════════════════════════════════════════
def main():
    while True:
        # 1) 메인 화면
        main_screen()

        # 2) 나레이션 1 (티켓팅 전 배경 설명)
        narration_screen("intro")

        # 3) 티켓팅 게임 — 성공할 때까지 반복
        while True:
            result = TicketingGame(screen).run()
            if result == "clear":
                break          # 성공 → 다음 단계
            # "fail"이면 루프를 돌며 재도전

        # 4) 나레이션 2 (퀴즈 전 연결 설명)
        narration_screen("pre_quiz")

        # 5) 퀴즈 — 재도전 시 이 블록만 반복
        while True:
            quiz = QuizGame(screen)
            quiz.run()

            action = final_result_screen(quiz.score, quiz.total,
                                         quiz.wrong_list)

            if action == "retry":
                continue   # 퀴즈만 다시 (문제도 새로 랜덤 추출됨)
            else:
                break      # "home" → 바깥 while True로 나가 처음부터

       

if __name__ == "__main__":
    main()