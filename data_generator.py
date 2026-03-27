"""
data_generator.py
시뮬레이션용 가상 유저 데이터 생성기

실제 당근 데이터가 없으므로,
사용자 상태별로 현실적인 행동 패턴을 가정해 생성한다.
"""

import random
from user import UserSignal, UserState


def generate_users(n: int = 200, seed: int = 42) -> list[UserSignal]:
    """
    가상 유저 200명 생성

    상태별 비율 (당근 키워드 설정 유저 기준 가정):
        관심없음  20% - 키워드만 설정하고 별 행동 없는 유저
        탐색중    25% - 보긴 하는데 아직 의도 미형성
        망설임    25% - 사고 싶은데 아직 안 한 유저 (알림 타겟)
        결정완료  15% - 이미 거래했거나 포기한 유저
        제약상태  15% - 원하는 게 없거나 지금 못 사는 유저
    """
    random.seed(seed)
    users = []

    state_distribution = [
        (UserState.UNINTERESTED, 0.20),
        (UserState.EXPLORING,    0.25),
        (UserState.HESITATING,   0.25),
        (UserState.DECIDED,      0.15),
        (UserState.CONSTRAINED,  0.15),
    ]

    # 각 상태별 유저 수 계산
    counts = {}
    remaining = n
    for i, (state, ratio) in enumerate(state_distribution):
        if i == len(state_distribution) - 1:
            counts[state] = remaining
        else:
            count = round(n * ratio)
            counts[state] = count
            remaining -= count

    uid = 1
    for state, count in counts.items():
        for _ in range(count):
            signal = _make_signal(uid, state)
            users.append(signal)
            uid += 1

    random.shuffle(users)
    return users


def _make_signal(user_id: int, state: UserState) -> UserSignal:
    """상태별 현실적인 행동 신호 생성"""

    base = UserSignal(user_id=user_id, true_state=state)

    if state == UserState.UNINTERESTED:
        # 키워드만 설정하고 별로 안 봄
        base.keyword_set = True
        base.keyword_count = random.randint(1, 2)
        base.view_count = random.randint(0, 2)
        base.category_repeat = False
        base.days_since_last_visit = random.randint(5, 30)
        base.revisited_after_keyword = False
        base.favorited = False
        base.chat_attempted = False
        base.matching_supply_exists = random.choice([True, False])
        base.days_since_last_notified = random.randint(2, 30)
        base.notification_ignored_streak = random.randint(0, 2)
        base.would_click = random.random() < 0.03      # 클릭 확률 3%
        base.would_convert = False
        base.would_opt_out = random.random() < 0.25    # 옵트아웃 확률 25%

    elif state == UserState.EXPLORING:
        # 보긴 하는데 아직 살지 모르는 상태
        base.keyword_set = True
        base.keyword_count = random.randint(1, 3)
        base.view_count = random.randint(2, 5)
        base.category_repeat = random.choice([True, False])
        base.days_since_last_visit = random.randint(1, 5)
        base.revisited_after_keyword = random.choice([True, False])
        base.favorited = random.random() < 0.2
        base.chat_attempted = False
        base.matching_supply_exists = True
        base.days_since_last_notified = random.randint(1, 14)
        base.notification_ignored_streak = random.randint(0, 2)
        base.would_click = random.random() < 0.12      # 클릭 확률 12%
        base.would_convert = random.random() < 0.04
        base.would_opt_out = random.random() < 0.10

    elif state == UserState.HESITATING:
        # 사고 싶은데 아직 못 한 상태 → 알림 핵심 타겟
        base.keyword_set = True
        base.keyword_count = random.randint(2, 5)
        base.view_count = random.randint(3, 10)
        base.category_repeat = True
        base.days_since_last_visit = random.randint(0, 2)
        base.revisited_after_keyword = True
        base.favorited = random.random() < 0.7
        base.chat_attempted = random.random() < 0.3
        base.matching_supply_exists = True
        base.days_since_last_notified = random.randint(2, 14)
        base.notification_ignored_streak = random.randint(0, 1)
        base.would_click = random.random() < 0.45      # 클릭 확률 45%
        base.would_convert = random.random() < 0.25
        base.would_opt_out = random.random() < 0.03

    elif state == UserState.DECIDED:
        # 이미 거래했거나 포기한 상태
        base.keyword_set = True
        base.keyword_count = random.randint(1, 3)
        base.view_count = random.randint(1, 8)
        base.category_repeat = random.choice([True, False])
        base.days_since_last_visit = random.randint(3, 20)
        base.revisited_after_keyword = False
        base.favorited = random.random() < 0.3
        base.chat_attempted = random.random() < 0.4
        base.trade_completed = random.random() < 0.6
        base.trade_completed_other = random.random() < 0.4
        base.matching_supply_exists = True
        base.days_since_last_notified = random.randint(1, 10)
        base.notification_ignored_streak = random.randint(1, 5)
        base.would_click = random.random() < 0.05      # 클릭 확률 5%
        base.would_convert = False
        base.would_opt_out = random.random() < 0.20

    elif state == UserState.CONSTRAINED:
        # 원하는 게 없거나 지금 당장 살 수 없는 상태
        base.keyword_set = True
        base.keyword_count = random.randint(2, 4)
        base.view_count = random.randint(2, 8)
        base.category_repeat = True
        base.days_since_last_visit = random.randint(1, 7)
        base.revisited_after_keyword = random.choice([True, False])
        base.favorited = random.random() < 0.4
        base.chat_attempted = False
        base.matching_supply_exists = random.random() < 0.3   # 원하는 물건 없음
        base.days_since_last_notified = random.randint(2, 20)
        base.notification_ignored_streak = random.randint(0, 3)
        base.would_click = random.random() < 0.08      # 클릭 확률 8%
        base.would_convert = False
        base.would_opt_out = random.random() < 0.12

    return base
