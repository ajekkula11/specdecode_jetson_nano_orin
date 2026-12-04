#!/usr/bin/env python3
"""Download the two fixed prompt sets once (standard library only).

Summarization: 40 articles from the CNN/DailyMail 3.0.0 test split,
cut to about 2000 characters so prompt + 256 output tokens fit in a
1024-token slot.
Chat: 40 Alpaca instructions that need no extra input.

Writes bench/prompts/summarize.jsonl and bench/prompts/chat.jsonl.
Run on the Jetson: python3 bench/fetch_prompts.py
"""
import json
import os
import urllib.parse
import urllib.request

N = 40
MAX_ARTICLE_CHARS = 2000
API = "https://datasets-server.huggingface.co/rows"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts")


def rows(dataset, config, split, offset, length):
    q = urllib.parse.urlencode({
        "dataset": dataset, "config": config, "split": split,
        "offset": offset, "length": length,
    })
    with urllib.request.urlopen(f"{API}?{q}", timeout=60) as r:
        return [x["row"] for x in json.load(r)["rows"]]


def cut(text, limit):
    if len(text) <= limit:
        return text
    text = text[:limit]
    end = text.rfind(". ")
    return text[: end + 1] if end > limit // 2 else text


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    arts = rows("abisee/cnn_dailymail", "3.0.0", "test", 0, N)
    with open(os.path.join(OUT_DIR, "summarize.jsonl"), "w") as f:
        for i, r in enumerate(arts):
            prompt = ("Summarize the following news article in 3 to 5 sentences.\n\n"
                      + cut(r["article"], MAX_ARTICLE_CHARS) + "\n\n/no_think")
            f.write(json.dumps({"id": f"sum{i:02d}", "prompt": prompt}) + "\n")

    chat = []
    offset = 0
    while len(chat) < N:
        for r in rows("tatsu-lab/alpaca", "default", "train", offset, 100):
            if not r["input"].strip() and 40 <= len(r["instruction"]) <= 300:
                chat.append(r["instruction"])
                if len(chat) == N:
                    break
        offset += 100
    with open(os.path.join(OUT_DIR, "chat.jsonl"), "w") as f:
        for i, q in enumerate(chat):
            f.write(json.dumps({"id": f"chat{i:02d}", "prompt": q + " /no_think"}) + "\n")

    print(f"wrote {len(arts)} summarization and {len(chat)} chat prompts to {OUT_DIR}")


if __name__ == "__main__":
    main()
