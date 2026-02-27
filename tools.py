import json
from notion import (
    fetch_today_schedule, query_schedule_by_date,
    search_schedule, update_task_status, add_schedule,
)

TOOL_DEFINITIONS = [
    {
        "name": "get_today_schedule",
        "description": "오늘의 일정을 Notion 데이터베이스에서 조회합니다.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "get_schedule_by_date",
        "description": "특정 날짜의 일정을 Notion 데이터베이스에서 조회합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "조회할 날짜 (YYYY-MM-DD 형식)",
                },
            },
            "required": ["date"],
        },
    },
    {
        "name": "search_schedule",
        "description": "키워드로 일정을 검색합니다. 일정 제목에 키워드가 포함된 일정을 반환합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "검색할 키워드",
                },
            },
            "required": ["keyword"],
        },
    },
    {
        "name": "update_task_status",
        "description": "일정의 상태를 변경합니다. 먼저 검색으로 page_id를 확인한 후 사용하세요.",
        "input_schema": {
            "type": "object",
            "properties": {
                "page_id": {
                    "type": "string",
                    "description": "Notion 페이지 ID",
                },
                "new_status": {
                    "type": "string",
                    "description": "변경할 상태",
                    "enum": ["시작 전", "진행 중", "완료"],
                },
            },
            "required": ["page_id", "new_status"],
        },
    },
    {
        "name": "add_schedule",
        "description": "새로운 일정을 Notion 데이터베이스에 추가합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "일정 제목",
                },
                "date": {
                    "type": "string",
                    "description": "일정 날짜 (YYYY-MM-DD 형식)",
                },
                "status": {
                    "type": "string",
                    "description": "초기 상태 (기본값: 시작 전)",
                    "enum": ["시작 전", "진행 중", "완료"],
                },
            },
            "required": ["title", "date"],
        },
    },
]


def execute_tool(tool_name, tool_input):
    """Claude가 요청한 도구를 실행하고 결과를 JSON 문자열로 반환한다."""
    try:
        if tool_name == "get_today_schedule":
            today, schedules = fetch_today_schedule()
            return json.dumps({"date": today, "schedules": schedules}, ensure_ascii=False)

        elif tool_name == "get_schedule_by_date":
            date_str, schedules = query_schedule_by_date(tool_input["date"])
            return json.dumps({"date": date_str, "schedules": schedules}, ensure_ascii=False)

        elif tool_name == "search_schedule":
            results = search_schedule(tool_input["keyword"])
            return json.dumps({"results": results}, ensure_ascii=False)

        elif tool_name == "update_task_status":
            update_task_status(tool_input["page_id"], tool_input["new_status"])
            return json.dumps({"success": True, "page_id": tool_input["page_id"]}, ensure_ascii=False)

        elif tool_name == "add_schedule":
            status = tool_input.get("status", "시작 전")
            add_schedule(tool_input["title"], tool_input["date"], status)
            return json.dumps({"success": True, "title": tool_input["title"]}, ensure_ascii=False)

        else:
            return json.dumps({"error": f"Unknown tool: {tool_name}"})

    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
