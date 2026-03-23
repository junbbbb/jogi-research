#!/bin/bash
set -e

echo "⚽ 조기축구 시장 리서치 에이전트 — 셋업"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

mkdir -p data reports .claude/commands .claude/agents skills/{critique,synthesize}

# 초기 데이터 파일
[ ! -f data/.round-counter ] && echo "0" > data/.round-counter
[ ! -f data/confidence-tracker.json ] && echo '{}' > data/confidence-tracker.json
[ ! -f data/competition.json ] && echo '{}' > data/competition.json
touch data/findings-merged.jsonl

# Python (API 스크립트용)
if command -v pip3 &>/dev/null; then
    pip3 install anthropic --quiet --break-system-packages 2>/dev/null || pip3 install anthropic --quiet 2>/dev/null || true
fi

# API 키 확인
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo ""
    echo "⚠️  ANTHROPIC_API_KEY 미설정 (Python 스크립트 사용 시 필요)"
    echo "   export ANTHROPIC_API_KEY='sk-ant-...'"
    echo "   Claude Code 사용 시에는 불필요 (이미 인증됨)"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 셋업 완료!"
echo ""
echo "📋 사용법:"
echo ""
echo "  ┌─────────────────────────────────────────────┐"
echo "  │ 방법 1: Claude Code (추천)                    │"
echo "  │                                               │"
echo "  │   cd $(pwd)                                   │"
echo "  │   claude                                      │"
echo "  │   > /research                                 │"
echo "  │                                               │"
echo "  │ 커맨드 목록:                                   │"
echo "  │   /research          병렬 에이전트 풀 루프     │"
echo "  │   /research-sequential  순차 모드              │"
echo "  │   /research-status   진행 상황 대시보드        │"
echo "  │   /research-report   리포트 생성               │"
echo "  │   /research-report final  최종 리포트          │"
echo "  ├─────────────────────────────────────────────┤"
echo "  │ 방법 2: Python 스크립트 (API 직접 호출)       │"
echo "  │                                               │"
echo "  │   python3 scripts/research_parallel.py        │"
echo "  │   python3 scripts/research_parallel.py \\      │"
echo "  │     --max-rounds 10                           │"
echo "  └─────────────────────────────────────────────┘"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
