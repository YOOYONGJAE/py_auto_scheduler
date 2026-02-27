"""
📋 오늘의 일정 텔레그램 봇
Notion DB <-> Claude API <-> Telegram Bot

사용법:
  python main.py push   -- 오늘 일정을 1회 전송 (기존 기능)
  python main.py chat   -- 대화 모드 시작 (텔레그램 폴링)
"""

import argparse

from notion import fetch_today_schedule
from claude_api import format_with_claude
from telegram import send_telegram
from conversation import polling_loop


def push_mode():
    """기존 1회 전송 모드."""
    print("=" * 50)
    print("🚀 오늘의 일정 봇 시작 (Push 모드)")
    print("=" * 50)

    today, schedules = fetch_today_schedule()

    print("🤖 Claude로 메시지 정리 중...")
    message = format_with_claude(today, schedules)
    print(f"\n--- 생성된 메시지 ---\n{message}\n---\n")

    send_telegram(message)
    print("✅ 모든 작업 완료!")


def main():
    parser = argparse.ArgumentParser(description="Notion 일정 텔레그램 봇")
    parser.add_argument(
        "mode",
        choices=["push", "chat"],
        nargs="?",
        default="push",
        help="push: 오늘 일정 1회 전송, chat: 대화 모드",
    )
    args = parser.parse_args()

    if args.mode == "push":
        push_mode()
    elif args.mode == "chat":
        polling_loop()


if __name__ == "__main__":
    main()
