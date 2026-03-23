# 조기축구 시장 리서치 — 병렬 에이전트 풀 루프

$ARGUMENTS 가 있으면 집중할 카테고리로 사용. 없으면 전체 탐색.

## 실행 순서

### Step 0: 상태 확인
```bash
mkdir -p data reports
ROUND=$(cat data/.round-counter 2>/dev/null || echo "0")
ROUND=$((ROUND + 1))
echo "$ROUND" > data/.round-counter
echo "🔄 라운드 $ROUND 시작"
echo "기존 findings: $(wc -l < data/findings-merged.jsonl 2>/dev/null || echo 0)건"
```

이전 라운드 데이터가 있으면 읽어서 컨텍스트 파악:
- `data/findings-merged.jsonl` — 이전 발견사항
- `data/confidence-tracker.json` — 확신도 낮은 항목 우선 조사
- `data/next-round-direction.md` — 이전 라운드가 지시한 방향

### Step 1: 🔍 DISCOVER (병렬 Sub-Agent 5개)

**5개 sub-agent를 병렬로 스폰해서 동시에 리서치해라.**
각 에이전트는 독립적으로 웹 검색을 수행하고, 자기 파일에만 결과를 쓴다.
파일 겹침 없음 — 안전하게 병렬 실행 가능.

#### Sub-Agent 1: 커뮤니티 조사 에이전트
```
조기축구/풋살 커뮤니티에서 사용자 불만과 니즈를 수집해.

검색 대상:
- 디시인사이드 조기축구 갤러리
- 에펨코리아 국내축구  
- 네이버 카페 (조기축구, 풋살)
- 네이버 블로그/지식인

검색 키워드 (라운드별로 변형):
- "조기축구 불편", "풋살 힘든점", "조기축구회 운영 스트레스"
- "축구팀 인원 안모임", "경기장 예약 힘들어"
- "조기축구 카톡 읽씹", "밴드 축구팀 불만"

결과를 data/findings-community.jsonl에 JSONL로 기록.
각 항목 형식:
{"round":N,"source":"출처명","source_type":"community","category":"카테고리","subcategory":"서브","finding":"내용","sentiment":"negative","confidence":1-10,"raw_snippet":"원문일부","timestamp":"ISO8601"}

이미 발견된 것과 중복이면 기록하지 마. 새로운 것만.
```

#### Sub-Agent 2: 경쟁 서비스 리뷰 에이전트  
```
기존 서비스의 플레이스토어/앱스토어 리뷰와 블로그 리뷰를 수집해.

조사 대상:
- 플랩풋볼(PLAB) 리뷰
- 풋살매치 리뷰
- 풋볼넷 리뷰
- 하이플레이 리뷰
- 네이버 밴드 (축구팀 운영 관련 불만)

검색 키워드:
- "플랩풋볼 리뷰 별로", "풋살매치 단점", "플랩 별점 1점"
- "축구 매칭 앱 비교", "풋살 앱 추천 2025 2026"

결과를 data/findings-competition.jsonl에 JSONL로 기록.
형식 동일. source_type은 "app_review" 또는 "service_review".

추가로 data/competition.json에 서비스별 구조화 데이터 업데이트:
{"서비스명":{"features":[],"pricing":"","coverage":"","rating":N,"complaints":[],"praises":[],"solves":[],"doesnt_solve":[]}}
```

#### Sub-Agent 3: 해외 벤치마킹 에이전트
```
해외에서 조기축구/아마추어 스포츠 팀 관리를 어떻게 하는지 조사해.

검색 대상:
- Spond (노르웨이, 팀 관리)
- TeamSnap (미국, 팀 관리)  
- Footy Addicts (영국, 풋볼 매칭)
- Playfinder (영국, 경기장 예약)
- Meetup (스포츠 그룹)

검색 키워드:
- "amateur football team management app"
- "Spond vs TeamSnap review"
- "recreational soccer app 2025 2026"
- "best app for organizing football matches"

결과를 data/findings-overseas.jsonl에 JSONL로 기록.
source_type은 "overseas_benchmark".

특히 한국에 없는 기능/접근법을 발견하면 confidence를 높게 줘.
```

#### Sub-Agent 4: 재정/팀운영 심화 에이전트
```
조기축구팀의 회비 관리, 팀 운영, 출석 관리 관련 불만을 깊이 조사해.

검색 키워드:
- "조기축구 회비 관리 방법", "축구팀 회비 정산"
- "조기축구 팀장 스트레스", "동호회 운영 힘든점"
- "축구팀 출석 확인", "조기축구 인원 모집"
- "밴드 동호회 회비", "엑셀 회비 관리"

이 에이전트는 특히 "현재 어떻게 우회하고 있는지" (워크어라운드)를 찾아야 해.
예: 엑셀로 회비 관리, 카톡 투표로 출석 확인 등

결과를 data/findings-management.jsonl에 JSONL로 기록.
source_type은 "deep_research".
```

#### Sub-Agent 5: 용병/매칭/경기 에이전트
```
용병(게스트) 구하기, 실력별 매칭, 경기 관련 불만을 조사해.

검색 키워드:
- "조기축구 용병 구하기", "풋살 용병 실력"
- "조기축구 실력 차이", "초보 축구 시작"
- "조기축구 매칭", "팀 대 팀 경기 잡기"
- "조기축구 심판", "조기축구 부상"

결과를 data/findings-matching.jsonl에 JSONL로 기록.
source_type은 "deep_research".
```

**중요: 5개 sub-agent를 반드시 병렬로 실행해라. 순차 실행 금지.**

### Step 2: 📊 MERGE (메인 에이전트)

병렬 에이전트들의 결과를 합친다:

```bash
cat data/findings-community.jsonl data/findings-competition.jsonl data/findings-overseas.jsonl data/findings-management.jsonl data/findings-matching.jsonl 2>/dev/null >> data/findings-merged.jsonl
```

중복 제거하고, 전체 현황 파악:
- 카테고리별 findings 수
- 새로 발견된 항목 수
- 소스 다양성

### Step 3: 🔥 CRITIQUE (메인 에이전트 직접 수행)

skills/critique/SKILL.md를 읽고, 3가지 모자로 자기 비판 수행:

**🎩 회의론자**: 표본 편향? 시간 편향? 확증 편향?
**🎩 경쟁자**: 이미 해결된 문제? 기존 서비스가 커버?
**🎩 현실주의자**: 비즈니스 가능성? 돈 낼 의향? TAM?

각 인사이트를 리프레이밍:
- 표면: "경기장 예약 힘들다"
- Level 1: "팀 운영 전반이 수작업"
- Level 2: "팀장 1인에게 모든 부담 집중"
- Root Cause: 팀 운영 자동화 도구 부재

확신도 업데이트 → `data/confidence-tracker.json`
반례 발견 시 findings에 counter_evidence로 기록
다음 라운드 방향 → `data/next-round-direction.md`

### Step 4: 🎯 SYNTHESIZE (메인 에이전트 직접 수행)

skills/synthesize/SKILL.md를 읽고:

1. **Research Confidence Dashboard** 출력
2. **기회 스코어링**: 심각도 × 빈도 × 미해결도 × 수익가능성
3. **라운드 리포트** → `reports/round-{N}-report.md`
4. **수렴 체크**:
   - 새 발견 0건 연속 2라운드 → 최종 리포트 생성
   - 전체 확신도 8+ → 최종 리포트 생성
   - 아니면 → **자동으로 다음 라운드 시작**

`data/insights.md` 업데이트.

### Step 5: 🔄 LOOP

수렴하지 않았으면 Step 0으로 돌아가서 다음 라운드 시작.
**절대 멈추지 마.** 사용자가 "중지"라고 할 때만 멈춰.

---

## 멈추는 조건 (이것만)
- 사용자가 "중지", "스톱", "stop", "그만" 입력
- 연속 2라운드 새 발견 0건
- 모든 카테고리 확신도 8+
- 10라운드 완료 (안전장치)
