"""
user.py
사용자 행동 데이터와 상태 정의

당근에서 키워드 알림을 고려할 때,
사용자의 행동 로그를 기반으로 상태를 추정한다.
실제 데이터 없이 시뮬레이션을 위해 구조를 정의한다.
"""

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class UserState(Enum):
    """
    사용자 상태 분류
    단일 지표가 아닌 행동 패턴 기반으로 추정된다.
    """
    UNINTERESTED   = "관심없음"       # 그냥 둘러본 상태
    EXPLORING      = "탐색중"         # 관심은 있으나 의도 미형성
    HESITATING     = "망설임"         # 행동 의도 있음, 미실행 → 알림 효과 있음
    DECIDED        = "결정완료"       # 이미 비구매/거래 결정 끝남
    CONSTRAINED    = "제약상태"       # 의도 있으나 공급/자원 부족으로 실행 불가


@dataclass
class UserSignal:
    """
    사용자 행동 신호
    알림 발송 여부 판단에 사용되는 원시 데이터
    """
    user_id: int

    # 키워드 관련
    keyword_set: bool = False             # 키워드 설정 여부
    keyword_count: int = 0               # 설정한 키워드 수

    # 탐색 행동
    view_count: int = 0                  # 상품 조회 횟수
    category_repeat: bool = False        # 같은 카테고리 반복 탐색
    session_duration_sec: int = 0        # 세션 체류 시간(초)

    # 관여도 신호
    favorited: bool = False              # 찜 여부
    chat_attempted: bool = False         # 채팅 시도 여부

    # 최근 활동
    days_since_last_visit: int = 999     # 마지막 방문 이후 일수
    revisited_after_keyword: bool = False # 키워드 설정 후 재방문 여부

    # 거래 상태
    trade_completed: bool = False        # 거래 완료 여부
    trade_completed_other: bool = False  # 다른 상품으로 거래 완료

    # 공급 상태
    matching_supply_exists: bool = True  # 키워드 일치 상품 존재 여부

    # 알림 이력
    days_since_last_notified: int = 999  # 마지막 알림 수신 이후 일수
    notification_ignored_streak: int = 0 # 연속 알림 무시 횟수

    # 시뮬레이션용 실제 상태 (검증용, 실제로는 알 수 없음)
    true_state: UserState = UserState.UNINTERESTED
    # 알림이 왔을 때 실제로 반응할지 (시뮬레이션 정답지)
    would_click: bool = False
    would_convert: bool = False
    would_opt_out: bool = False
