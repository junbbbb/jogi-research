# 조기축구 시장 리서치 — 순차 모드 (단일 에이전트)

$ARGUMENTS 가 있으면 집중할 카테고리로 사용.

병렬 sub-agent 없이 혼자서 전체 루프를 돌린다.
토큰 절약 모드. 속도는 느리지만 비용 효율적.

## 실행 순서

### Step 0: 상태 확인
```bash
mkdir -p data reports
ROUND=$(cat data/.round-counter 2>/dev/null || echo "0")
ROUND=$((ROUND + 1))
echo "$ROUND" > data/.round-counter
echo "🔄 순차 모드 — 라운드 $ROUND 시작"
```

이전 데이터 로딩 (있으면):
- `data/findings-merged.jsonl`
- `data/confidence-tracker.json`
- `data/next-round-direction.md`

### Step 1: 🔍 DISCOVER (단일 에이전트, 순차 검색)

웹 검색으로 조기축구 관련 최신 불만/니즈를 수집.
한 라운드에 10-15개 검색 쿼리 실행.

카테고리 순서대로:
1. 커뮤니티 불만 (3-4개 검색)
2. 앱 리뷰 (2-3개 검색)
3. 팀 운영 이슈 (2-3개 검색)
4. 용병/매칭 (2개 검색)
5. 해외 벤치마크 (1-2개 검색)

결과를 `data/findings-merged.jsonl`에 직접 append.
JSONL 형식: {"round":N,"source":"출처","category":"카테고리","finding":"내용","sentiment":"negative","confidence":1-10}

### Step 2: 📊 ANALYZE

카테고리별 빈도 분석, 패턴 감지.
`data/insights.md` 업데이트.

### Step 3: 🔥 CRITIQUE

3가지 모자 (회의론자/경쟁자/현실주의자) 적용.
확신도 업데이트 → `data/confidence-tracker.json`.
리프레이밍 시도.
다음 방향 → `data/next-round-direction.md`.

### Step 4: 🎯 SYNTHESIZE

기회 스코어링 + 리포트 → `reports/round-{N}-report.md`.
수렴 체크 → 안 됐으면 다음 라운드 자동 시작.

### Step 5: 🔄 LOOP
수렴 안 했으면 Step 0으로. 멈추지 마.
