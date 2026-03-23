#!/usr/bin/env python3
"""
조기축구 시장 리서치 — Agent SDK 병렬 버전

Claude Code 없이 Python으로 직접 병렬 에이전트를 돌리는 스크립트.
Agent SDK 또는 일반 API를 사용.

사용법:
  # Agent SDK 방식 (추천)
  pip install anthropic claude-agent-sdk
  python3 scripts/research_parallel.py

  # 일반 API 방식 (Agent SDK 없이)
  pip install anthropic
  python3 scripts/research_parallel.py --api-only
"""

import os
import json
import asyncio
import argparse
from datetime import datetime, timezone
from pathlib import Path

PROJECT_DIR = Path(__file__).parent.parent
DATA_DIR = PROJECT_DIR / "data"
REPORTS_DIR = PROJECT_DIR / "reports"

DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# ── 에이전트 정의 ─────────────────────────────────────
AGENTS = {
    "community": {
        "name": "커뮤니티 조사 에이전트",
        "emoji": "💬",
        "output_file": "findings-community.jsonl",
        "prompt": """너는 조기축구/풋살 커뮤니티 전문 리서치 에이전트야.

웹 검색으로 다음 소스에서 사용자 불만과 니즈를 수집해:
- 디시인사이드 조기축구 갤러리
- 에펨코리아 국내축구
- 네이버 카페/블로그/지식인

검색 키워드: "조기축구 불편", "풋살 힘든점", "조기축구회 운영 스트레스",
"축구팀 인원 안모임", "경기장 예약 힘들어", "조기축구 카톡 읽씹"

JSON 배열로 응답해. 각 항목:
{{"category":"카테고리","subcategory":"서브","finding":"내용","source":"출처","sentiment":"negative/positive/neutral","confidence":1-10,"raw_snippet":"원문일부"}}

최소 5개 이상 찾아."""
    },
    "competition": {
        "name": "경쟁 서비스 리뷰 에이전트",
        "emoji": "📱",
        "output_file": "findings-competition.jsonl",
        "prompt": """너는 스포츠 앱 리뷰 분석 전문 에이전트야.

웹 검색으로 기존 서비스의 리뷰/불만을 수집해:
- 플랩풋볼(PLAB) 리뷰
- 풋살매치 리뷰
- 네이버 밴드 축구팀 불만
- 기타 스포츠 매칭 앱

검색 키워드: "플랩풋볼 리뷰 별로", "풋살매치 단점", "플랩 별점 1점",
"축구 매칭 앱 비교", "풋살 앱 추천"

JSON 배열로 응답. 형식 동일."""
    },
    "overseas": {
        "name": "해외 벤치마킹 에이전트",
        "emoji": "🌏",
        "output_file": "findings-overseas.jsonl",
        "prompt": """너는 해외 스포츠테크 전문 리서치 에이전트야.

웹 검색으로 해외 아마추어 스포츠 팀 관리 앱을 조사해:
- Spond, TeamSnap, Footy Addicts, Playfinder

검색: "amateur football team management app", "Spond vs TeamSnap",
"recreational soccer app 2025 2026", "best app organizing football"

특히 한국에 없는 기능/접근법을 찾아.
JSON 배열로 응답. 형식 동일."""
    },
    "management": {
        "name": "팀운영/재정 심화 에이전트",
        "emoji": "💰",
        "output_file": "findings-management.jsonl",
        "prompt": """너는 동호회 운영 전문 리서치 에이전트야.

웹 검색으로 조기축구팀 운영/회비 관련 불만을 깊이 조사해:
검색: "조기축구 회비 관리", "축구팀 회비 정산", "조기축구 팀장 스트레스",
"동호회 운영 힘든점", "축구팀 출석 확인", "밴드 동호회 회비"

특히 현재 워크어라운드(엑셀, 카톡 투표 등)를 찾아.
JSON 배열로 응답."""
    },
    "matching": {
        "name": "용병/매칭 에이전트",
        "emoji": "🤝",
        "output_file": "findings-matching.jsonl",
        "prompt": """너는 스포츠 매칭 전문 리서치 에이전트야.

웹 검색으로 용병/매칭/경기 관련 불만을 조사해:
검색: "조기축구 용병 구하기", "풋살 용병 실력", "조기축구 실력 차이",
"초보 축구 시작", "조기축구 매칭", "팀 대 팀 경기 잡기"

JSON 배열로 응답."""
    }
}

# ── API 호출 (일반 Anthropic API) ─────────────────────
async def run_agent_api(client, agent_key: str, round_num: int) -> list:
    """단일 에이전트 실행 (일반 API)"""
    agent = AGENTS[agent_key]
    print(f"  {agent['emoji']} {agent['name']} 시작...")

    try:
        from anthropic import Anthropic
        # 동기 API를 asyncio에서 실행
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(None, lambda: client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4000,
            tools=[{"type": "web_search_20250305", "name": "web_search"}],
            messages=[{"role": "user", "content": f"라운드 {round_num}. {agent['prompt']}"}]
        ))

        # 텍스트 추출
        text_parts = []
        for block in response.content:
            if hasattr(block, "text"):
                text_parts.append(block.text)
        full_text = "\n".join(text_parts)

        # JSON 파싱 시도
        findings = []
        try:
            # JSON 배열 찾기
            import re
            json_match = re.search(r'\[[\s\S]*?\]', full_text)
            if json_match:
                findings = json.loads(json_match.group())
        except (json.JSONDecodeError, AttributeError):
            # JSON 파싱 실패 시 텍스트를 단일 finding으로
            findings = [{"category": "기타", "finding": full_text[:500], "confidence": 5, "source": agent_key}]

        # 라운드/타임스탬프 추가
        for f in findings:
            f["round"] = round_num
            f["timestamp"] = datetime.now(timezone.utc).isoformat()
            f["agent"] = agent_key

        # 파일에 기록
        output_path = DATA_DIR / agent["output_file"]
        with open(output_path, "a", encoding="utf-8") as fp:
            for f in findings:
                fp.write(json.dumps(f, ensure_ascii=False) + "\n")

        print(f"  {agent['emoji']} {agent['name']} 완료 — {len(findings)}건 발견")
        return findings

    except Exception as e:
        print(f"  ❌ {agent['name']} 실패: {e}")
        return []

# ── 병렬 실행 ─────────────────────────────────────────
async def run_discover_parallel(client, round_num: int) -> dict:
    """5개 에이전트 병렬 실행"""
    print(f"\n🔍 DISCOVER — 5개 에이전트 병렬 실행 중...")

    tasks = [
        run_agent_api(client, key, round_num)
        for key in AGENTS
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)

    all_findings = []
    for key, result in zip(AGENTS.keys(), results):
        if isinstance(result, Exception):
            print(f"  ❌ {key} 에러: {result}")
        else:
            all_findings.extend(result)

    # 병합 파일에 추가
    merged_path = DATA_DIR / "findings-merged.jsonl"
    with open(merged_path, "a", encoding="utf-8") as fp:
        for f in all_findings:
            fp.write(json.dumps(f, ensure_ascii=False) + "\n")

    return {"total": len(all_findings), "by_agent": {k: len(r) if not isinstance(r, Exception) else 0 for k, r in zip(AGENTS.keys(), results)}}

# ── Critique + Synthesize ─────────────────────────────
async def run_critique_and_synthesize(client, round_num: int):
    """메인 에이전트가 직접 비판 + 종합"""
    print(f"\n🔥 CRITIQUE + 🎯 SYNTHESIZE...")

    # 전체 findings 로딩
    merged_path = DATA_DIR / "findings-merged.jsonl"
    findings = []
    if merged_path.exists():
        for line in merged_path.read_text(encoding="utf-8").strip().split("\n"):
            if line.strip():
                try:
                    findings.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    # Critique + Synthesize 한 번에
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(None, lambda: client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8000,
        tools=[{"type": "web_search_20250305", "name": "web_search"}],
        messages=[{"role": "user", "content": f"""
라운드 {round_num} Critique + Synthesize.

## 전체 Findings ({len(findings)}건)
최근 30건:
{json.dumps(findings[-30:], ensure_ascii=False, indent=1)}

## 지시사항

### CRITIQUE (3가지 모자)
1. 🎩 회의론자: 표본 편향? 확증 편향? 단일 소스?
2. 🎩 경쟁자: 이미 해결된 문제? 기존 서비스가 커버?
3. 🎩 현실주의자: 비즈니스 가능성? 돈 낼 의향?

각 주요 인사이트를 리프레이밍해봐:
표면 → Level 1 → Level 2 → Root Cause

반례가 있으면 웹 검색으로 찾아봐.

### SYNTHESIZE
기회 스코어링: 심각도(1-10) × 빈도(1-10) × 미해결도(1-10) × 수익가능성(1-10) / 100

JSON으로 응답:
{{
  "critique_results": [
    {{"insight":"인사이트","skeptic":"회의론","competitor":"경쟁자","realist":"현실","confidence_change":"8→6","reframing":"표면→L1→L2→Root"}}
  ],
  "opportunities": [
    {{"name":"기회명","severity":N,"frequency":N,"unresolved":N,"monetizable":N,"score":N,"description":"설명"}}
  ],
  "confidence_tracker": {{"항목":{{"confidence":N,"reason":"이유"}}}},
  "next_direction": "다음 라운드 방향",
  "converged": false,
  "summary": "이번 라운드 3줄 요약"
}}
"""}]
    ))

    # 응답 처리
    text_parts = []
    for block in response.content:
        if hasattr(block, "text"):
            text_parts.append(block.text)
    full_text = "\n".join(text_parts)

    # 리포트 저장
    report_path = REPORTS_DIR / f"round-{round_num}-report.md"
    report_path.write_text(f"# 라운드 {round_num} 리포트\n\n{full_text}", encoding="utf-8")

    print(f"  📄 리포트: {report_path}")
    return full_text

# ── 메인 ──────────────────────────────────────────────
async def main():
    parser = argparse.ArgumentParser(description="조기축구 리서치 병렬 에이전트")
    parser.add_argument("--max-rounds", type=int, default=5)
    parser.add_argument("--api-only", action="store_true", help="Agent SDK 없이 일반 API만 사용")
    args = parser.parse_args()

    from anthropic import Anthropic
    client = Anthropic()

    counter_file = DATA_DIR / ".round-counter"
    start = int(counter_file.read_text().strip()) if counter_file.exists() else 0

    print(f"""
╔══════════════════════════════════════════════════╗
║  ⚽ 조기축구 시장 리서치 — 병렬 에이전트 모드     ║
║  에이전트: {len(AGENTS)}개 병렬 + Critique/Synthesize   ║
║  최대 라운드: {args.max_rounds}                              ║
╚══════════════════════════════════════════════════╝
""")

    for round_num in range(start + 1, start + 1 + args.max_rounds):
        counter_file.write_text(str(round_num))
        print(f"\n{'='*50}")
        print(f"🔄 라운드 {round_num}")
        print(f"{'='*50}")

        # 병렬 Discover
        stats = await run_discover_parallel(client, round_num)
        print(f"\n📊 Discover 결과: 총 {stats['total']}건")
        for k, v in stats["by_agent"].items():
            print(f"   {AGENTS[k]['emoji']} {AGENTS[k]['name']}: {v}건")

        # Critique + Synthesize
        result = await run_critique_and_synthesize(client, round_num)

        # 수렴 체크
        if stats["total"] == 0:
            print("\n🏁 새 발견 없음 — 수렴!")
            break

        print(f"\n💤 다음 라운드까지 3초 대기...")
        await asyncio.sleep(3)

    print(f"\n🏁 리서치 완료! reports/ 확인해봐.")

if __name__ == "__main__":
    asyncio.run(main())
