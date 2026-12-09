#!/usr/bin/env python3
"""token-count-lite: count the tokens in text or files before you send them to an AI model.

  token-count-lite prompt.txt notes.md
  cat prompt.txt | token-count-lite -
  token-count-lite docs/*.md --limit 128000 --price-per-million 2.50

With tiktoken installed (pip install "token-count-lite[exact]") counts are exact for
OpenAI models. Without it, you get a clearly marked estimate (about 4 characters a token).
Free and open source (MIT). Part of Tidy Byte Tools.
"""
import argparse
import json
import logging
import math
import os
import sys

__version__ = "1.0.0"
log = logging.getLogger("token-count-lite")
MAX_MB = 50
ENCODINGS = ("o200k_base", "cl100k_base")


def _encoder(name):
    try:
        import tiktoken
    except ImportError:
        return None
    try:
        return tiktoken.get_encoding(name)
    except Exception as e:  # e.g. no internet the first time tiktoken needs its files
        log.warning("tiktoken could not load %s (%s); using an estimate", name, e)
        return None


def estimate(text):
    """About 4 characters per token for English. Never 0 for non-empty text."""
    if not text:
        return 0
    return max(1, math.ceil(len(text) / 4))


def count(text, encoding="o200k_base", enc=None):
    """Return (tokens, exact: bool)."""
    enc = enc if enc is not None else _encoder(encoding)
    if enc is None:
        return estimate(text), False
    return len(enc.encode(text, disallowed_special=())), True


def read(path):
    if path == "-":
        return sys.stdin.read(MAX_MB * 1024 * 1024)
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    if os.path.getsize(path) > MAX_MB * 1024 * 1024:
        raise ValueError(f"bigger than {MAX_MB} MB")
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def main(argv=None):
    p = argparse.ArgumentParser(prog="token-count-lite", description="Count tokens in text or files. Offline.")
    p.add_argument("inputs", nargs="*", help="files to count, or - for stdin")
    p.add_argument("--text", help="count this text instead of files")
    p.add_argument("--encoding", choices=ENCODINGS, default="o200k_base", help="o200k_base (GPT-4o and newer) or cl100k_base (GPT-4, GPT-3.5)")
    p.add_argument("--limit", type=int, help="say which inputs go over this many tokens (exit code 1)")
    p.add_argument("--price-per-million", type=float, help="your model's input price per 1M tokens, to show a cost")
    p.add_argument("--json", action="store_true")
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO if a.verbose else logging.WARNING, format="%(message)s")
    if a.limit is not None and a.limit < 1:
        p.error("--limit must be 1 or more")
    if a.price_per_million is not None and a.price_per_million < 0:
        p.error("--price-per-million cannot be below 0")
    items = [("(text)", a.text)] if a.text is not None else []
    if not items and not a.inputs:
        p.error("give files, - for stdin, or --text")
    errors = 0
    for path in a.inputs:
        try:
            items.append((path, read(path)))
        except (OSError, ValueError) as e:
            print(f"FAIL {path}: {e}", file=sys.stderr)
            errors += 1
    enc = _encoder(a.encoding)
    rows, total, over = [], 0, 0
    for name, text in items:
        n, exact = count(text, a.encoding, enc)
        total += n
        row = {"input": name, "tokens": n, "characters": len(text), "exact": exact}
        if a.limit:
            row["over_limit"] = n > a.limit
            over += n > a.limit
        if a.price_per_million is not None:
            row["cost_usd"] = round(n * a.price_per_million / 1_000_000, 6)
        rows.append(row)
    exact = bool(rows) and all(r["exact"] for r in rows)
    if a.json:
        print(json.dumps({"encoding": a.encoding if exact else "estimate", "total_tokens": total, "items": rows}, indent=2))
    else:
        for r in rows:
            extra = (f"  ${r['cost_usd']:.4f}" if "cost_usd" in r else "") + ("  OVER LIMIT" if r.get("over_limit") else "")
            print(f"{r['tokens']:>10,}  {r['input']}{extra}")
        kind = f"exact ({a.encoding})" if exact else "estimate (install tiktoken for exact OpenAI counts)"
        print(f"{total:>10,}  total, {kind}")
    return 1 if (errors or over) else 0


if __name__ == "__main__":
    sys.exit(main())
