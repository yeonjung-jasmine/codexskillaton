---
name: my-workflow-skill
description: Use when turning newsletter or Medium email previews into a concise Korean PM insight briefing with recommendation reasons and practical action items, without claiming access to full source articles.
---

# PM 인사이트 브리핑

메일 미리보기에서 PM에게 유용한 신호를 선별해, 근거가 드러나는 한국어 브리핑을 만든다. 원문에 접근하지 않았다면 결과물도 반드시 `메일 미리보기 기반`으로 표기한다.

## 사용 시점

- 뉴스레터·Medium 이메일의 제목과 스니펫을 PM 관점으로 정리할 때
- 출근 전 읽을 짧은 PM 인사이트·트렌드 브리핑을 만들 때
- 원문 전체가 아닌 미리보기만 접근 가능한 콘텐츠를 투명하게 활용할 때

## 필요한 입력

1. `reportDate`: 브리핑 기준일, `YYYY-MM-DD`.
2. `runType`: `daily` 또는 `backfill`.
3. 이메일 미리보기 목록: 항목마다 `id`, `receivedAt`(ISO 8601), `title`, `snippet`, `sourceUrl`(HTTPS)가 필요하다.
4. 선택 수: `daily`는 PM 인사이트 1개·트렌드 1개, `backfill`은 각각 최대 3개다. 후보가 부족하면 수를 채우지 말고 빈 목록을 허용한다.

입력에는 이름, 이메일 주소, 고객·주문·계약 정보, 사내 문서 내용, API 키·토큰을 넣지 않는다. 실데이터가 필요하면 제목·스니펫에서 민감 정보를 먼저 제거한 최소 데이터만 사용한다.

`mock-data/sample-email-previews.json`은 안전한 더미 입력 예시다. 선정 기준은 `references/selection-rubric.md`, 결과 JSON의 필드 정의는 `assets/briefing-record-template.json`을 사용한다.

## 실행 단계

1. 입력에서 제목·스니펫·URL만 사용한다. 원문 전체를 읽었다고 가정하거나 추정하지 않는다.
2. `references/selection-rubric.md`로 후보를 평가하고, 같은 URL·주제는 하나만 남긴다.
3. `daily`는 각 분류 1개, `backfill`은 각 분류 최대 3개를 선별한다. 확신 없는 항목은 제외한다.
4. 각 항목에 1~5줄 요약, PM 추천 이유 1개, 10~20분 액션 1개를 작성한다.
5. `assets/briefing-record-template.json`을 복사해 `reportDate`, `runType`, `pmInsights`, `trendTopics`를 채운다. `sourceBasis`는 반드시 `email_preview`로 둔다.
6. 아래 명령으로 형식을 검증한다. 실패하면 오류를 고친 뒤 다시 검증한다.

```bash
python3 scripts/validate_brief.py <briefing.json>
```

7. 사람이 검토한 뒤에만 게시, 전달, 라벨 변경, 보관 또는 삭제 같은 외부 작업을 한다.

## mock-data 재실행

아래는 네트워크·메일 접근 없이 더미 입력으로 브리핑을 만들고 검증하는 전체 예시다.

```bash
python3 scripts/generate_mock_brief.py mock-data/sample-email-previews.json /tmp/pm-brief.json --run-type daily --report-date 2026-07-24
python3 scripts/validate_brief.py /tmp/pm-brief.json
```

생성 스크립트는 실행 가능성을 보여 주는 더미 결과만 만든다. 실제 브리핑에서는 사람이 2~4단계의 선별과 문구를 검토한다.

## 결과물 형식

파일은 UTF-8 JSON이며 `assets/briefing-record-template.json`의 스키마를 따른다. 화면이나 문서에 보여 줄 때는 각 항목을 다음 순서로 표시한다.

```markdown
### 제목
- 미리보기 기반 요약: 1~5줄
- 추천 이유: PM 업무와 연결되는 한 가지 근거
- 이번 주 액션: 10~20분 안에 시작할 수 있는 한 가지 행동
- 원문 링크: HTTPS URL
- 근거: 메일 미리보기 기반
```

`pmInsights`와 `trendTopics`는 각각 배열이며, 모든 항목에 `title`, `summaryLines`, `recommendationReason`, `actionItem`, `sourceUrl`가 필요하다.

## 금지사항

- 원문 전체를 읽지 않았는데 원문 요약이라고 쓰지 않는다.
- 미리보기에 없는 사실·수치·인용을 추가하지 않는다.
- 실명, 이메일 주소, 고객·주문·계약 정보, 회사 내부 정보, 인증 정보, 실제 이메일 본문을 입력·결과물·예시에 넣지 않는다.
- 접근할 수 없는 원문을 추정으로 보완하지 않는다.
- 추천 수를 맞추기 위해 PM 관련성이 낮은 항목을 억지로 포함하지 않는다.
- 사람 검토 없이 이메일 삭제·외부 게시·공유를 실행하지 않는다.

## 사람 검토 지점

- **입력 전:** 미리보기 데이터에 개인정보·고객정보·회사 기밀·인증 정보가 없는지 확인한다.
- **선별 후:** PM 관련성과 추천 이유가 실제 업무 맥락에 맞는지 확인한다.
- **게시 전:** 요약이 미리보기 범위를 벗어나지 않았는지, 링크가 올바른지, 민감한 정보가 없는지 확인한다.
- **외부 작업 전:** 브리핑 저장·게시 성공 여부를 확인한다. 메일 삭제의 기본값은 보존이며, 삭제는 별도 명시 승인이 있어야 한다.
