import time
import traceback
from datetime import datetime, timedelta

from config import TELEGRAM_CHAT_ID, KST
from telegram import get_updates, send_reply
from claude_api import chat_with_tools
from tools import TOOL_DEFINITIONS, execute_tool


class ConversationManager:
    """간단한 인메모리 대화 기록 관리."""

    def __init__(self, max_history=20):
        self.histories = {}
        self.max_history = max_history

    def get_history(self, chat_id):
        return self.histories.get(chat_id, [])

    def add_user_message(self, chat_id, text):
        if chat_id not in self.histories:
            self.histories[chat_id] = []
        self.histories[chat_id].append({"role": "user", "content": text})
        self._trim(chat_id)

    def add_assistant_message(self, chat_id, content):
        if chat_id not in self.histories:
            self.histories[chat_id] = []
        self.histories[chat_id].append({"role": "assistant", "content": content})
        self._trim(chat_id)

    def add_tool_result(self, chat_id, tool_use_id, result):
        if chat_id not in self.histories:
            self.histories[chat_id] = []
        self.histories[chat_id].append({
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use_id,
                    "content": result,
                }
            ],
        })

    def clear(self, chat_id):
        self.histories.pop(chat_id, None)

    def _trim(self, chat_id):
        history = self.histories[chat_id]
        if len(history) > self.max_history:
            self.histories[chat_id] = history[-self.max_history:]


def process_message(conversation_mgr, chat_id, user_text):
    """사용자 메시지를 처리하고 최종 텍스트 응답을 반환한다."""
    now = datetime.now(KST)
    today_str = now.strftime("%Y-%m-%d")
    tomorrow_str = (now + timedelta(days=1)).strftime("%Y-%m-%d")
    context_prefix = f"[현재 시각: {now.strftime('%Y-%m-%d %H:%M')} KST, 오늘: {today_str}, 내일: {tomorrow_str}]\n"

    conversation_mgr.add_user_message(chat_id, context_prefix + user_text)
    messages = conversation_mgr.get_history(chat_id)

    max_iterations = 10
    for _ in range(max_iterations):
        response = chat_with_tools(messages, TOOL_DEFINITIONS)
        stop_reason = response.get("stop_reason")
        content_blocks = response.get("content", [])

        conversation_mgr.add_assistant_message(chat_id, content_blocks)

        if stop_reason == "end_turn":
            text_parts = [b["text"] for b in content_blocks if b["type"] == "text"]
            return "\n".join(text_parts) if text_parts else "(응답 없음)"

        elif stop_reason == "tool_use":
            for block in content_blocks:
                if block["type"] == "tool_use":
                    tool_name = block["name"]
                    tool_input = block["input"]
                    tool_use_id = block["id"]

                    print(f"  [도구 실행] {tool_name}({tool_input})")
                    result = execute_tool(tool_name, tool_input)
                    print(f"  [도구 결과] {result[:200]}")

                    conversation_mgr.add_tool_result(chat_id, tool_use_id, result)

            messages = conversation_mgr.get_history(chat_id)
        else:
            return f"(예상치 못한 응답: stop_reason={stop_reason})"

    return "(최대 도구 호출 횟수를 초과했습니다)"


def polling_loop():
    """텔레그램 메시지를 수신하고 응답하는 메인 루프."""
    print("=" * 50)
    print("💬 대화 모드 시작 (Ctrl+C로 종료)")
    print(f"   허용된 chat_id: {TELEGRAM_CHAT_ID}")
    print("=" * 50)

    conversation_mgr = ConversationManager(max_history=20)
    offset = None

    while True:
        try:
            updates = get_updates(offset=offset)

            for update in updates:
                offset = update["update_id"] + 1

                message = update.get("message")
                if not message:
                    continue

                chat_id = str(message["chat"]["id"])
                text = message.get("text", "")

                if chat_id != TELEGRAM_CHAT_ID:
                    print(f"  [무시] 허용되지 않은 chat_id: {chat_id}")
                    continue

                if not text:
                    continue

                print(f"\n📩 수신: {text}")

                if text.strip() == "/clear":
                    conversation_mgr.clear(chat_id)
                    send_reply(chat_id, "대화 기록이 초기화되었습니다.")
                    continue

                if text.strip() == "/help":
                    help_msg = (
                        "💡 사용법\n\n"
                        "자연어로 일정 관련 요청을 보내세요:\n"
                        '  - "오늘 일정 보여줘"\n'
                        '  - "내일 일정 알려줘"\n'
                        '  - "테니스 완료 처리해줘"\n'
                        '  - "내일 팀 회의 추가해줘"\n'
                        '  - "회의 검색해줘"\n\n'
                        "특수 명령:\n"
                        "  /clear - 대화 기록 초기화\n"
                        "  /help - 도움말"
                    )
                    send_reply(chat_id, help_msg)
                    continue

                try:
                    response_text = process_message(conversation_mgr, chat_id, text)
                    send_reply(chat_id, response_text)
                    print("📨 응답 전송 완료")
                except Exception as e:
                    error_msg = f"처리 중 오류가 발생했습니다: {str(e)}"
                    send_reply(chat_id, error_msg)
                    print(f"  [오류] {traceback.format_exc()}")

        except KeyboardInterrupt:
            print("\n\n👋 대화 모드를 종료합니다.")
            break
        except Exception as e:
            print(f"  [폴링 오류] {e}")
            time.sleep(5)
