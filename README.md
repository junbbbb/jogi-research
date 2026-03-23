# ⚽ 조기축구 시장 리서치 에이전트

Claude Code에 `/research` 한 마디면 5개 에이전트가 병렬로 시장 조사를 시작한다.

## 30초 퀵스타트

```bash
# 1. 클론 또는 압축 해제
cd jogi-research

# 2. 셋업
chmod +x setup.sh && ./setup.sh

# 3. Claude Code 실행
claude

# 4. 한 마디
> /research
```

끝. 나머지는 에이전트가 알아서 한다.

---

## 아키텍처

```
┌─────────────────────────────────────────────┐
│          🧠 Orchestrator (메인 Claude)        │
│  /research 커맨드 실행, 라운드 관리            │
└──────┬──────┬──────┬──────┬──────┬──────────┘
       │      │      │      │      │
       ▼      ▼      ▼      ▼      ▼     ← 병렬 Sub-Agent
   ┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐
   │💬    ││📱    ││🌏    ││💰    ││🤝    │
   │커뮤니││경쟁서││해외벤││재정/팀││용병/ │
   │티조사││비스  ││치마킹││운영  ││매칭  │
   └──┬───┘└──┬───┘└──┬───┘└──┬───┘└──┬───┘
      └───────┴───────┴───┬───┴───────┘
                          ▼
   ┌──────────────────────────────────────┐
   │  🔥 Critique → 🎯 Synthesize → 🔄 Loop │
   └──────────────────────────────────────┘
```

### 왜 병렬인가?

- **Discover 단계**는 완전히 독립적 — 커뮤니티 보는 에이전트와 앱 리뷰 보는 에이전트는 겹칠 게 없음
- **Critique 단계**는 순차 — 모든 findings가 모여야 교차 검증 가능
- 순차보다 **3-5배 빠름** (5개 검색이 동시에 돌아감)

---

## 커맨드 목록

| 커맨드 | 설명 |
|--------|------|
| `/research` | 병렬 에이전트 풀 루프 시작. 수렴까지 자동 반복. |
| `/research-sequential` | 순차 모드. 토큰 절약. 단일 에이전트. |
| `/research-status` | 현재 진행 상황 대시보드 |
| `/research-report` | 현재 라운드 리포트 생성 |
| `/research-report final` | 최종 종합 리포트 생성 |

---

## 리서치 루프 상세

### 매 라운드:

**Step 1 — Discover (병렬)**
5개 sub-agent가 동시에 웹 검색:
- 💬 커뮤니티 (디시, 에펨, 네카)
- 📱 경쟁 서비스 리뷰 (플랩, 풋살매치)
- 🌏 해외 벤치마크 (Spond, TeamSnap)
- 💰 재정/팀운영 심화
- 🤝 용병/매칭

**Step 2 — Merge**
5개 에이전트 결과를 합치고 중복 제거

**Step 3 — Critique (3가지 모자)**
- 🎩 회의론자: 편향은? 표본은?
- 🎩 경쟁자: 이미 해결된 거 아니야?
- 🎩 현실주의자: 돈이 되긴 해?

**Step 4 — Synthesize**
- Confidence Dashboard 출력
- 기회 스코어링 (심각도 × 빈도 × 미해결 × 수익성)
- 라운드 리포트 생성

**Step 5 — Loop**
수렴 안 했으면 자동으로 다음 라운드 시작

### 멈추는 조건
- "중지"라고 말하기
- 연속 2라운드 새 발견 0건
- 전체 확신도 8+
- 10라운드 완료

---

## 파일 구조

```
jogi-research/
├── CLAUDE.md                          # 에이전트 두뇌
├── setup.sh                           # 셋업
├── README.md                          # 이 파일
│
├── .claude/
│   └── commands/                      # 슬래시 커맨드
│       ├── research.md                # /research (병렬 풀 루프)
│       ├── research-sequential.md     # /research-sequential (순차)
│       ├── research-status.md         # /research-status (대시보드)
│       └── research-report.md         # /research-report (리포트)
│
├── skills/
│   ├── critique/SKILL.md              # 자기 비판 가이드
│   └── synthesize/SKILL.md            # 종합/스코어링 가이드
│
├── scripts/
│   └── research_parallel.py           # Python API 병렬 스크립트
│
├── data/                              # 자동 생성됨
│   ├── .round-counter
│   ├── findings-community.jsonl       # 에이전트별 결과
│   ├── findings-competition.jsonl
│   ├── findings-overseas.jsonl
│   ├── findings-management.jsonl
│   ├── findings-matching.jsonl
│   ├── findings-merged.jsonl          # 전체 병합
│   ├── insights.md                    # 누적 인사이트
│   ├── confidence-tracker.json        # 확신도 추적
│   ├── competition.json               # 경쟁 분석
│   └── next-round-direction.md        # 다음 방향
│
└── reports/
    ├── round-1-report.md
    ├── round-2-report.md
    └── final-report.md
```

---

## 다른 시장에 적용하기

이 프레임워크는 조기축구에 한정되지 않아.
3곳만 수정하면 어떤 시장이든 리서치 가능:

1. **CLAUDE.md** — 리서치 대상, 카테고리, 소스 변경
2. **.claude/commands/research.md** — Sub-Agent 프롬프트 변경
3. **skills/critique/SKILL.md** — 경쟁자 체크리스트 변경

예시:
- 반려동물 산책 시장 → "강아지 산책 앱 리뷰", "반려견 커뮤니티 불만"
- 독서 모임 시장 → "독서 모임 앱", "북클럽 운영 힘든점"
- 등산 동호회 → "등산 동호회 불편", "올라 앱 리뷰"

---

## 라이선스

MIT. 자유롭게 쓰고 수정해.
