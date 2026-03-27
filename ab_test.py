"""
ab_test.py
A/B 시뮬레이션 실행기

A그룹: 키워드 설정한 사람 전체에게 발송 (기존 방식)
B그룹: 발송 정책(Policy) 기준을 적용해 선별 발송 (개선 방식)

측정 지표:
    - 발송 수 (sent count)
    - CTR (클릭률)
    - 전환율 (거래 전환)
    - 옵트아웃률 (알림 거부)
"""

from dataclasses import dataclass
from user import UserSignal
from engine import KEYWORD_NOTIFICATION_POLICY


@dataclass
class GroupResult:
    name: str
    total_users: int
    sent: int
    clicked: int
    converted: int
    opted_out: int

    @property
    def send_rate(self) -> float:
        return self.sent / self.total_users * 100

    @property
    def ctr(self) -> float:
        return self.clicked / self.sent * 100 if self.sent > 0 else 0

    @property
    def conversion_rate(self) -> float:
        return self.converted / self.sent * 100 if self.sent > 0 else 0

    @property
    def opt_out_rate(self) -> float:
        return self.opted_out / self.sent * 100 if self.sent > 0 else 0


def run_simulation(users: list[UserSignal]) -> tuple[GroupResult, GroupResult]:
    """
    A/B 시뮬레이션 실행
    Returns: (A그룹 결과, B그룹 결과)
    """
    total = len(users)

    # A그룹: 키워드 설정한 사람 전체 발송
    a_sent = a_clicked = a_converted = a_opted_out = 0
    for user in users:
        if user.keyword_set:  # 기존 기준: 키워드만 있으면 발송
            a_sent += 1
            if user.would_click:    a_clicked += 1
            if user.would_convert:  a_converted += 1
            if user.would_opt_out:  a_opted_out += 1

    # B그룹: 정책 기준 적용 후 선별 발송
    b_sent = b_clicked = b_converted = b_opted_out = 0
    for user in users:
        should_send, reason = KEYWORD_NOTIFICATION_POLICY.should_send(user)
        if should_send:
            b_sent += 1
            if user.would_click:    b_clicked += 1
            if user.would_convert:  b_converted += 1
            if user.would_opt_out:  b_opted_out += 1

    group_a = GroupResult("A그룹 (기존: 전체 발송)", total, a_sent, a_clicked, a_converted, a_opted_out)
    group_b = GroupResult("B그룹 (개선: 정책 적용)", total, b_sent, b_clicked, b_converted, b_opted_out)

    return group_a, group_b


def print_results(group_a: GroupResult, group_b: GroupResult):
    """결과 출력"""

    def bar(value, max_value=100, width=30):
        filled = int(value / max_value * width)
        return "█" * filled + "░" * (width - filled)

    print("\n" + "=" * 60)
    print("  알림 발송 정책 A/B 시뮬레이션 결과")
    print("=" * 60)

    metrics = [
        ("발송률 (%)",    group_a.send_rate,       group_b.send_rate,       100),
        ("CTR (%)",       group_a.ctr,              group_b.ctr,              50),
        ("전환율 (%)",    group_a.conversion_rate,  group_b.conversion_rate,  30),
        ("옵트아웃률 (%)", group_a.opt_out_rate,    group_b.opt_out_rate,     30),
    ]

    for label, a_val, b_val, max_val in metrics:
        print(f"\n  {label}")
        print(f"  A  {bar(a_val, max_val)}  {a_val:.1f}%")
        print(f"  B  {bar(b_val, max_val)}  {b_val:.1f}%")

        if label != "발송률 (%)":
            diff = b_val - a_val
            sign = "+" if diff >= 0 else ""
            print(f"     → {sign}{diff:.1f}%p {'▲ 개선' if diff > 0 else '▼ 하락'}")
        else:
            reduction = a_val - b_val
            print(f"     → 발송 수 {reduction:.1f}%p 감소")

    print("\n" + "=" * 60)
    print("  절대 수치 비교")
    print("=" * 60)
    print(f"  {'항목':<12} {'A그룹':>8} {'B그룹':>8} {'차이':>8}")
    print(f"  {'-'*40}")
    print(f"  {'전체 유저':<12} {group_a.total_users:>8} {group_b.total_users:>8}")
    print(f"  {'발송 수':<12} {group_a.sent:>8} {group_b.sent:>8} {group_b.sent - group_a.sent:>+8}")
    print(f"  {'클릭 수':<12} {group_a.clicked:>8} {group_b.clicked:>8} {group_b.clicked - group_a.clicked:>+8}")
    print(f"  {'전환 수':<12} {group_a.converted:>8} {group_b.converted:>8} {group_b.converted - group_a.converted:>+8}")
    print(f"  {'옵트아웃':<12} {group_a.opted_out:>8} {group_b.opted_out:>8} {group_b.opted_out - group_a.opted_out:>+8}")
    print("=" * 60)
