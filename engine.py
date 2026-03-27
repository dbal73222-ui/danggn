"""
engine.py
알림 발송 판단 엔진

당근 FDS 룰엔진 구조를 참고해
조건(Condition) → 규칙(Rule) → 정책(Policy) 3층 구조로 설계했다.

핵심 원칙:
    "누구에게 보내야 하는가"보다
    "누구에게 보내면 안 되는가"를 먼저 정의한다.
"""

from dataclasses import dataclass
from typing import Callable, List
from user import UserSignal, UserState


# ─────────────────────────────────────────────
# 1층: 조건 (Condition)
# 사용자 신호 하나에 대한 단일 판단
# ─────────────────────────────────────────────

@dataclass
class Condition:
    name: str
    description: str
    check: Callable[[UserSignal], bool]

    def evaluate(self, signal: UserSignal) -> bool:
        return self.check(signal)


# ─────────────────────────────────────────────
# 2층: 규칙 (Rule)
# 여러 조건의 조합 → 하나의 판단 기준
# ─────────────────────────────────────────────

@dataclass
class Rule:
    name: str
    description: str
    conditions: List[Condition]
    require_all: bool = True  # True: AND 조건 / False: OR 조건

    def evaluate(self, signal: UserSignal) -> bool:
        results = [c.evaluate(signal) for c in self.conditions]
        return all(results) if self.require_all else any(results)


# ─────────────────────────────────────────────
# 3층: 정책 (Policy)
# 규칙 조합으로 최종 발송 여부 결정
# ─────────────────────────────────────────────

@dataclass
class Policy:
    name: str
    block_rules: List[Rule]   # 하나라도 통과하면 → 발송 안 함
    allow_rules: List[Rule]   # 모두 통과해야 → 발송 가능

    def should_send(self, signal: UserSignal) -> tuple[bool, str]:
        """
        Returns:
            (발송 여부, 판단 이유)
        """
        # 1. 차단 규칙 먼저 확인 (배제 우선 원칙)
        for rule in self.block_rules:
            if rule.evaluate(signal):
                return False, f"차단: {rule.name}"

        # 2. 허용 규칙 확인
        for rule in self.allow_rules:
            if rule.evaluate(signal):
                return True, f"허용: {rule.name}"

        return False, "허용 조건 미충족"


# ─────────────────────────────────────────────
# 실제 조건 정의
# ─────────────────────────────────────────────

# --- 차단 조건들 ---

COND_ALREADY_TRADED = Condition(
    name="거래완료",
    description="이미 거래가 완료된 사용자",
    check=lambda s: s.trade_completed or s.trade_completed_other
)

COND_LOST_INTEREST = Condition(
    name="관심소멸",
    description="키워드 설정 후 3일 이상 미방문",
    check=lambda s: s.days_since_last_visit > 3 and not s.revisited_after_keyword
)

COND_RECENT_NOTIFIED = Condition(
    name="최근알림수신",
    description="24시간 이내 이미 알림을 받은 사용자",
    check=lambda s: s.days_since_last_notified < 1
)

COND_IGNORE_STREAK = Condition(
    name="반복무시",
    description="알림을 3회 연속 무시한 사용자",
    check=lambda s: s.notification_ignored_streak >= 3
)

COND_NO_SUPPLY = Condition(
    name="공급없음",
    description="키워드 일치 상품이 존재하지 않음",
    check=lambda s: not s.matching_supply_exists
)

# --- 허용 조건들 ---

COND_KEYWORD_SET = Condition(
    name="키워드설정",
    description="사용자가 능동적으로 키워드를 설정함",
    check=lambda s: s.keyword_set
)

COND_REVISITED = Condition(
    name="재방문",
    description="키워드 설정 후 48시간 이내 재방문",
    check=lambda s: s.revisited_after_keyword and s.days_since_last_visit <= 2
)

COND_HIGH_ENGAGEMENT = Condition(
    name="높은관여도",
    description="찜 또는 채팅 시도 이력 있음",
    check=lambda s: s.favorited or s.chat_attempted
)

COND_REPEAT_VIEW = Condition(
    name="반복조회",
    description="동일 카테고리 상품 3회 이상 조회",
    check=lambda s: s.view_count >= 3 and s.category_repeat
)


# ─────────────────────────────────────────────
# 규칙 조합
# ─────────────────────────────────────────────

RULE_BLOCK_DECIDED = Rule(
    name="결정완료 사용자",
    description="이미 행동 여부를 결정한 사용자는 제외",
    conditions=[COND_ALREADY_TRADED],
    require_all=False
)

RULE_BLOCK_FATIGUE = Rule(
    name="피로도 위험",
    description="알림 피로도가 높은 사용자는 제외",
    conditions=[COND_RECENT_NOTIFIED, COND_IGNORE_STREAK],
    require_all=False
)

RULE_BLOCK_NO_VALUE = Rule(
    name="알림 가치 없음",
    description="보내도 의미 없는 상황",
    conditions=[COND_LOST_INTEREST, COND_NO_SUPPLY],
    require_all=False
)

RULE_ALLOW_HESITATING = Rule(
    name="망설임 상태",
    description="키워드 설정 + 재방문 + 높은 관여도",
    conditions=[COND_KEYWORD_SET, COND_REVISITED, COND_HIGH_ENGAGEMENT],
    require_all=True
)

RULE_ALLOW_ACTIVE_SEEKER = Rule(
    name="활성 탐색자",
    description="키워드 설정 + 재방문 + 반복 조회",
    conditions=[COND_KEYWORD_SET, COND_REVISITED, COND_REPEAT_VIEW],
    require_all=True
)


# ─────────────────────────────────────────────
# 최종 정책 정의
# ─────────────────────────────────────────────

KEYWORD_NOTIFICATION_POLICY = Policy(
    name="키워드 알림 발송 정책 v1",
    block_rules=[
        RULE_BLOCK_DECIDED,    # 결정 완료 → 차단
        RULE_BLOCK_FATIGUE,    # 피로도 위험 → 차단
        RULE_BLOCK_NO_VALUE,   # 알림 가치 없음 → 차단
    ],
    allow_rules=[
        RULE_ALLOW_HESITATING,      # 망설임 상태 → 허용
        RULE_ALLOW_ACTIVE_SEEKER,   # 활성 탐색자 → 허용
    ]
)
