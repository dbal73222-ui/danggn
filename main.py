"""
main.py
알림 발송 기준 설계 프로젝트 — 실행 진입점

실행 방법:
    python main.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_generator import generate_users
from ab_test import run_simulation, print_results
from engine import KEYWORD_NOTIFICATION_POLICY
from user import UserState


def print_policy_summary():
    """현재 적용된 정책 요약 출력"""
    print("\n" + "=" * 60)
    print(f"  적용 정책: {KEYWORD_NOTIFICATION_POLICY.name}")
    print("=" * 60)
    print("\n  [차단 규칙] — 하나라도 해당되면 발송 안 함")
    for rule in KEYWORD_NOTIFICATION_POLICY.block_rules:
        print(f"    ✗ {rule.name}: {rule.description}")
    print("\n  [허용 규칙] — 해당되면 발송")
    for rule in KEYWORD_NOTIFICATION_POLICY.allow_rules:
        print(f"    ✓ {rule.name}: {rule.description}")


def print_user_state_breakdown(users):
    """유저 상태별 분포 출력"""
    from collections import Counter
    state_counts = Counter(u.true_state for u in users)

    print("\n" + "=" * 60)
    print("  유저 상태 분포")
    print("=" * 60)
    for state in UserState:
        count = state_counts.get(state, 0)
        ratio = count / len(users) * 100
        bar = "█" * int(ratio / 2)
        print(f"  {state.value:<8} {bar:<25} {count:>3}명 ({ratio:.0f}%)")


def print_policy_decision_breakdown(users):
    """정책 적용 결과 상태별 분석"""
    print("\n" + "=" * 60)
    print("  상태별 정책 적용 결과")
    print("=" * 60)
    print(f"  {'상태':<10} {'전체':>6} {'발송':>6} {'차단':>6} {'발송률':>8}")
    print(f"  {'-'*45}")

    from collections import defaultdict
    state_total = defaultdict(int)
    state_sent = defaultdict(int)

    for user in users:
        state = user.true_state
        state_total[state] += 1
        should_send, _ = KEYWORD_NOTIFICATION_POLICY.should_send(user)
        if should_send:
            state_sent[state] += 1

    for state in UserState:
        total = state_total[state]
        sent = state_sent[state]
        blocked = total - sent
        rate = sent / total * 100 if total > 0 else 0
        print(f"  {state.value:<10} {total:>6} {sent:>6} {blocked:>6} {rate:>7.0f}%")


def main():
    print("\n▶ 가상 유저 200명 생성 중...")
    users = generate_users(n=200)

    print_policy_summary()
    print_user_state_breakdown(users)
    print_policy_decision_breakdown(users)

    print("\n▶ A/B 시뮬레이션 실행 중...")
    group_a, group_b = run_simulation(users)
    print_results(group_a, group_b)

    print("\n▶ 핵심 인사이트")
    print("=" * 60)
    ctr_lift = group_b.ctr - group_a.ctr
    send_reduction = group_a.sent - group_b.sent
    opt_out_reduction = group_a.opted_out - group_b.opted_out
    print(f"  • 발송 수 {send_reduction}건 감소 → 사용자 피로도 경감")
    print(f"  • CTR {ctr_lift:.1f}%p 상승 → 정확한 타겟에게만 도달")
    print(f"  • 옵트아웃 {opt_out_reduction}건 감소 → 장기 알림 신뢰도 보호")
    print(f"\n  → 발송 수를 줄이면서 효율은 높이는 정책이 유효함을 시뮬레이션으로 확인")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
