# 리서치 리포트 생성

$ARGUMENTS: "final" → 최종 리포트, 없으면 현재 라운드 리포트

## 실행

1. `data/findings-merged.jsonl` 전체 로딩
2. `data/confidence-tracker.json` 로딩
3. `data/competition.json` 로딩
4. `data/insights.md` 로딩

## 현재 라운드 리포트

`reports/round-{N}-report.md` 생성:

```markdown
# 조기축구 시장 리서치 — 라운드 {N} 리포트
> 생성: {날짜} | Findings: {X}건 | 소스: {Y}개 | 평균 확신도: {Z}/10

## Executive Summary
{3줄 요약 — 이번 라운드의 가장 중요한 발견}

## Top 5 Pain Points (기회 스코어순)
1. **{기회명}** — 스코어: {X} (심각도{A} × 빈도{B} × 미해결{C} × 수익{D})
   ...

## 경쟁 환경
{competition.json 기반 요약}

## Self-Critique 결과
- 반박 성공: {X}건
- 리프레이밍: {Y}건

## 다음 라운드 계획
{next-round-direction.md 기반}
```

## 최종 리포트 ($ARGUMENTS가 "final"일 때)

`reports/final-report.md` 생성:

```markdown
# 조기축구 시장 리서치 — 최종 리포트
> 총 {N}라운드 | {X}건 findings | {Y}개 소스

## 결론: 가장 큰 기회는 "{기회명}"이다

## 근거 (확신도 8+ 항목만)
...

## 실행 제안
- MVP 정의
- 타겟 사용자
- 첫 달 목표

## 피해야 할 함정
...

## 전체 Pain Point 매트릭스
...

## 경쟁 환경 종합
...

## 연구 한계 및 편향
...
```
