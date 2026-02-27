import json
import requests
from config import CLAUDE_API_KEY, CLAUDE_MODEL

SYSTEM_PROMPT = """너는 Notion 일정 관리 비서야. 사용자의 자연어 요청을 이해하고 적절한 도구를 사용해서 Notion 일정을 관리해줘.

규칙:
- 한국어로 대화해
- 일정 조회, 상태 변경, 일정 추가 등을 도구를 사용해서 처리해
- 상태를 변경하려면 먼저 검색으로 해당 일정의 page_id를 확인해
- 오늘 날짜 관련 요청에는 get_today_schedule을 사용해
- 특정 날짜 요청에는 get_schedule_by_date를 사용해
- 응답은 텔레그램에서 읽기 좋게 이모지와 줄바꿈으로 정리해
- 상태 이모지: 시작 전 ⏳, 진행 중 🔄, 완료 ✅"""


def format_with_claude(today, schedules):
    """일정 데이터를 Claude에게 보내서 텔레그램 메시지로 정리한다."""
    if not schedules:
        return f"📋 {today} 오늘의 일정\n\n등록된 일정이 없습니다. 오늘은 자유로운 하루! 🎉"

    schedule_text = json.dumps(schedules, ensure_ascii=False, indent=2)

    prompt = f"""아래는 오늘({today})의 Notion 일정 데이터야.
이걸 텔레그램 채팅방에 올릴 '오늘의 일정' 메시지로 보기 좋게 정리해줘.

규칙:
- 텔레그램 MarkdownV2 형식은 쓰지 말고, 이모지와 줄바꿈으로 깔끔하게 꾸며줘
- 각 일정의 제목, 상태, 주요 내용을 포함해줘
- 상태에 따라 적절한 이모지를 붙여줘 (시작 전 ⏳, 진행 중 🔄, 완료 ✅)
- 마지막에 짧은 응원 한마디를 추가해줘
- 전체 길이는 텔레그램에서 읽기 편한 정도로 유지해줘

일정 데이터:
{schedule_text}"""

    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": CLAUDE_API_KEY,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json",
    }
    payload = {
        "model": CLAUDE_MODEL,
        "max_tokens": 1024,
        "messages": [
            {"role": "user", "content": prompt}
        ],
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    data = response.json()
    return data["content"][0]["text"]


def chat_with_tools(messages, tools):
    """대화 기록과 도구 정의를 Claude에게 보내고 응답을 반환한다."""
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": CLAUDE_API_KEY,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json",
    }
    payload = {
        "model": CLAUDE_MODEL,
        "max_tokens": 4096,
        "system": SYSTEM_PROMPT,
        "tools": tools,
        "messages": messages,
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()
