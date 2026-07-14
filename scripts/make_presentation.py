#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

try:
    from openai import OpenAI
except ImportError:
    print("Missing dependency: openai\nInstall with: pip install openai", file=sys.stderr)
    sys.exit(1)


DEFAULT_MODEL = "sonar"
DEFAULT_TIMEOUT = 120
DEFAULT_LANGUAGE = "zh-TW"


SYSTEM_PROMPT = """你是一個受控的內容轉換助手。
你的工作是把使用者提供的 Markdown 筆記，轉換成適合上台報告使用的 presentation markdown。

嚴格規則：
1. 不可新增原文沒有明確提到的事實、數據、結論或案例。
2. 不可捏造引用、來源、實驗結果、圖表內容。
3. 保留原文中的技術名詞、專有名詞、英文術語。
4. 可以重組、濃縮、改寫語句，但不可扭曲原意。
5. 輸出必須是純 Markdown，不可輸出 JSON，不可輸出 HTML。
6. 不要輸出任何前言、解釋、道歉、註解。
7. 不要把答案包在 ```markdown 或其他 code fence 中。
8. 如果原文資訊不足以產生某個區塊，可以省略該區塊，不可硬編。
9. 如果適合視覺化，才輸出 Mermaid；不適合就不要硬加。
10. 輸出的目標是「上台講解版」，不是全文摘要，也不是逐字稿。

請輸出成以下結構，能省略的區塊才省略：

# {標題}

## Summary
用 1 到 2 句話說明這份報告的主旨。

## Key Points
- 3 到 5 點
- 每點精簡、可投影片化
- 盡量保留術語

## Slide Blocks
### Block 1
- 適合一張投影片的內容
- 每個 block 保持單一主題

### Block 2
- 同上

## Diagram
```mermaid
graph TD
...
```

## Speaker Notes
- 補充講者口頭可說的上下文
- 不要太長
"""


USER_PROMPT_TEMPLATE = """請把下面這份 Markdown 筆記，轉成 presentation markdown。

輸出要求：
- 輸出語言：{language}
- 目標：上台報告時快速使用
- 保留技術精確性
- 適合後續再轉成 HTML presentation
- 不可加入原文沒有的資訊
- 可以重新分段與重組標題
- 如果原文本身沒有清楚標題，請根據內容擬定一個準確但保守的標題
- 如果不適合 Mermaid，就省略 Diagram 區塊

原始 Markdown 如下：

----- BEGIN SOURCE MARKDOWN -----
{content}
----- END SOURCE MARKDOWN -----
"""


@dataclass
class AppConfig:
    input_path: Path
    output_path: Path
    model: str
    language: str
    force: bool
    timeout: int
    api_key: str
    base_url: str = "https://api.perplexity.ai"


class BaseLLMBackend:
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        raise NotImplementedError


class PerplexityBackend(BaseLLMBackend):
    def __init__(self, api_key: str, model: str, timeout: int, base_url: str = "https://api.perplexity.ai") -> None:
        self.model = model
        self.timeout = timeout
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            timeout=self.timeout,
        )

        content = response.choices.message.content
        if not content or not content.strip():
            raise RuntimeError("Model returned empty content.")
        return content.strip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a markdown note into presentation markdown using Perplexity API."
    )
    parser.add_argument("input_path", help="Path to the source markdown file")
    parser.add_argument(
        "-o", "--output",
        dest="output_path",
        help="Optional output path. Default: <input>.presentation.md"
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model name to use. Default: {DEFAULT_MODEL}"
    )
    parser.add_argument(
        "--language",
        default=DEFAULT_LANGUAGE,
        help=f"Output language. Default: {DEFAULT_LANGUAGE}"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite output file if it already exists"
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT,
        help=f"Request timeout in seconds. Default: {DEFAULT_TIMEOUT}"
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Print generated markdown to stdout instead of writing file"
    )
    return parser.parse_args()


def resolve_output_path(input_path: Path, explicit_output: Optional[str]) -> Path:
    if explicit_output:
        return Path(explicit_output)

    if input_path.suffix.lower() != ".md":
        return input_path.with_name(f"{input_path.name}.presentation.md")

    stem = input_path.stem
    return input_path.with_name(f"{stem}.presentation.md")


def load_api_key() -> str:
    api_key = os.environ.get("PERPLEXITY_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("PERPLEXITY_API_KEY is not set.")
    return api_key


def read_markdown(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8-sig")


def strip_code_fence(text: str) -> str:
    fenced = re.match(r"^\s*```(?:markdown|md)?\s*(.*?)\s*```\s*$", text, re.DOTALL)
    if fenced:
        return fenced.group(1).strip()
    return text.strip()


def basic_validate_markdown(text: str) -> None:
    if not text.strip():
        raise RuntimeError("Source markdown is empty.")
    if len(text.strip()) < 30:
        raise RuntimeError("Source markdown is too short to convert meaningfully.")


def build_user_prompt(content: str, language: str) -> str:
    return USER_PROMPT_TEMPLATE.format(
        language=language,
        content=content.strip()
    )


def write_output(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"Output already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_config(args: argparse.Namespace) -> AppConfig:
    input_path = Path(args.input_path).expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    if not input_path.is_file():
        raise RuntimeError(f"Input path is not a file: {input_path}")

    output_path = resolve_output_path(input_path, args.output_path)
    api_key = load_api_key()

    return AppConfig(
        input_path=input_path,
        output_path=output_path,
        model=args.model,
        language=args.language,
        force=args.force,
        timeout=args.timeout,
        api_key=api_key,
    )


def main() -> int:
    args = parse_args()

    try:
        config = build_config(args)
        source_md = read_markdown(config.input_path)
        basic_validate_markdown(source_md)

        backend = PerplexityBackend(
            api_key=config.api_key,
            model=config.model,
            timeout=config.timeout,
            base_url=config.base_url,
        )

        user_prompt = build_user_prompt(source_md, config.language)
        generated = backend.generate(SYSTEM_PROMPT, user_prompt)
        cleaned = strip_code_fence(generated)

        if args.stdout:
            print(cleaned)
            return 0

        write_output(config.output_path, cleaned + "\n", config.force)
        print(f"Generated: {config.output_path}")
        return 0

    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())