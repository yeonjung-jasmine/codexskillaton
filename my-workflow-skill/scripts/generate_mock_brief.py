#!/usr/bin/env python3
"""Create a deterministic preview-based briefing from safe mock email data."""

import argparse
import json
from pathlib import Path


def item_from_preview(preview: dict, kind: str) -> dict:
    title = preview["title"]
    snippet = preview["snippet"]
    focus = "제품·UX 관점" if kind == "pmInsights" else "시장·기술 변화 관점"
    return {
        "title": title,
        "summaryLines": [f"메일 미리보기는 다음 신호를 제시한다: {snippet}"],
        "recommendationReason": f"{focus}에서 검토할 질문을 만들 수 있어 추천한다.",
        "actionItem": "이번 주 관련 사용자 흐름 한 곳을 확인하고, 검증할 질문 한 개를 기록한다.",
        "sourceUrl": preview["sourceUrl"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json")
    parser.add_argument("output_json")
    parser.add_argument("--run-type", choices=("daily", "backfill"), default="daily")
    parser.add_argument("--report-date", required=True)
    args = parser.parse_args()

    previews = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    if not isinstance(previews, list):
        raise SystemExit("input_json must contain a list")
    limit = 1 if args.run_type == "daily" else 3
    pm_previews = previews[:limit]
    trend_previews = previews[limit : limit * 2]
    record = {
        "schemaVersion": 1,
        "reportDate": args.report_date,
        "runType": args.run_type,
        "sourceBasis": "email_preview",
        "pmInsights": [item_from_preview(item, "pmInsights") for item in pm_previews],
        "trendTopics": [item_from_preview(item, "trendTopics") for item in trend_previews],
    }
    Path(args.output_json).write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
