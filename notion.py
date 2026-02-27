import requests
from datetime import datetime
from config import NOTION_API_KEY, NOTION_DATABASE_ID, NOTION_VERSION, KST


def _notion_headers(with_content_type=False):
    """Notion API 공통 헤더를 반환한다."""
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": NOTION_VERSION,
    }
    if with_content_type:
        headers["Content-Type"] = "application/json"
    return headers


def _parse_schedule(page):
    """Notion 페이지를 일정 dict로 변환한다."""
    props = page["properties"]

    title = ""
    title_prop = props.get("이름", {}).get("title", [])
    if title_prop:
        title = title_prop[0]["plain_text"]

    status = props.get("상태", {}).get("status", {}).get("name", "미정")

    date_prop = props.get("날짜", {}).get("date", {})
    date_start = date_prop.get("start", "") if date_prop else ""
    date_end = date_prop.get("end", "") if date_prop else ""

    page_content = fetch_page_content(page["id"])

    return {
        "page_id": page["id"],
        "title": title,
        "status": status,
        "date_start": date_start,
        "date_end": date_end,
        "content": page_content,
    }


# ─── 조회 ────────────────────────────────────────────────

def fetch_today_schedule():
    """Notion DB에서 오늘 날짜의 일정을 조회한다."""
    today = datetime.now(KST).strftime("%Y-%m-%d")
    print(f"📅 오늘 날짜: {today}")
    return _query_by_date(today)


def query_schedule_by_date(date_str):
    """특정 날짜의 일정을 조회한다."""
    print(f"📅 조회 날짜: {date_str}")
    return _query_by_date(date_str)


def _query_by_date(date_str):
    """날짜 기준으로 Notion DB를 쿼리한다."""
    url = f"https://api.notion.com/v1/databases/{NOTION_DATABASE_ID}/query"
    payload = {
        "filter": {
            "property": "날짜",
            "date": {"equals": date_str}
        }
    }

    response = requests.post(url, headers=_notion_headers(with_content_type=True), json=payload)
    response.raise_for_status()
    results = response.json().get("results", [])

    schedules = [_parse_schedule(page) for page in results]
    print(f"✅ {len(schedules)}개의 일정을 가져왔습니다.")
    return date_str, schedules


def search_schedule(keyword):
    """제목에 키워드가 포함된 일정을 검색한다."""
    url = f"https://api.notion.com/v1/databases/{NOTION_DATABASE_ID}/query"
    payload = {
        "filter": {
            "property": "이름",
            "title": {"contains": keyword}
        }
    }

    response = requests.post(url, headers=_notion_headers(with_content_type=True), json=payload)
    response.raise_for_status()
    results = response.json().get("results", [])

    schedules = [_parse_schedule(page) for page in results]
    print(f"🔍 '{keyword}' 검색 결과: {len(schedules)}개")
    return schedules


def fetch_page_content(page_id):
    """페이지의 블록(본문) 내용을 텍스트로 추출한다."""
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"

    response = requests.get(url, headers=_notion_headers())
    if response.status_code != 200:
        return ""

    blocks = response.json().get("results", [])
    lines = []
    for block in blocks:
        block_type = block.get("type", "")
        block_data = block.get(block_type, {})
        rich_text = block_data.get("rich_text", [])
        text = "".join([rt.get("plain_text", "") for rt in rich_text])

        if block_type == "bulleted_list_item":
            lines.append(f"  • {text}")
        elif block_type == "numbered_list_item":
            lines.append(f"  - {text}")
        elif text:
            lines.append(text)

    return "\n".join(lines)


# ─── 쓰기 ────────────────────────────────────────────────

def update_task_status(page_id, new_status):
    """일정의 상태를 변경한다."""
    url = f"https://api.notion.com/v1/pages/{page_id}"
    payload = {
        "properties": {
            "상태": {
                "status": {"name": new_status}
            }
        }
    }

    response = requests.patch(url, headers=_notion_headers(with_content_type=True), json=payload)
    response.raise_for_status()
    print(f"✏️ 상태 변경 완료: {new_status}")
    return response.json()


def add_schedule(title, date_str, status="시작 전"):
    """새 일정을 추가한다."""
    url = "https://api.notion.com/v1/pages"
    payload = {
        "parent": {"database_id": NOTION_DATABASE_ID},
        "properties": {
            "이름": {"title": [{"text": {"content": title}}]},
            "날짜": {"date": {"start": date_str}},
            "상태": {"status": {"name": status}},
        }
    }

    response = requests.post(url, headers=_notion_headers(with_content_type=True), json=payload)
    response.raise_for_status()
    print(f"➕ 일정 추가 완료: {title}")
    return response.json()
