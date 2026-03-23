# 리서치 진행 상황 대시보드

현재 리서치 상태를 대시보드로 보여줘.

## 실행

```bash
echo "========================================="
echo "⚽ 조기축구 시장 리서치 — 상태 대시보드"
echo "========================================="
echo ""
echo "📍 현재 라운드: $(cat data/.round-counter 2>/dev/null || echo '아직 시작 안 함')"
echo "📊 총 Findings: $(wc -l < data/findings-merged.jsonl 2>/dev/null || echo 0)건"
echo ""
echo "--- 에이전트별 Findings ---"
for f in data/findings-*.jsonl; do
  [ -f "$f" ] && echo "  $(basename $f .jsonl): $(wc -l < $f | tr -d ' ')건"
done
echo ""
echo "--- 리포트 ---"
ls -la reports/*.md 2>/dev/null || echo "  아직 리포트 없음"
```

그 다음:
1. `data/confidence-tracker.json` 읽어서 카테고리별 확신도 표시
2. `data/insights.md` 읽어서 현재 Top 인사이트 3개 표시
3. `data/next-round-direction.md` 읽어서 다음 방향 표시

Research Confidence Dashboard 형식으로 출력:
```
+====================================================================+
|              RESEARCH CONFIDENCE DASHBOARD                          |
+====================================================================+
| 카테고리          | Findings | 확신도 | 소스수 | 상태              |
|-------------------|----------|--------|--------|-------------------|
| 🏟️ 경기장/시설    |    ??    |  ?/10  |   ?    | ??                |
| 👥 팀 관리        |    ??    |  ?/10  |   ?    | ??                |
| ...               |          |        |        |                   |
+====================================================================+
```
