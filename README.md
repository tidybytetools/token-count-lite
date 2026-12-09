<p>
  <a href="https://github.com/tidybytetools">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/tidybytetools/base64-lite/main/assets/tidybytetools-lockup-dark.png">
      <img alt="Tidy Byte Tools" src="https://raw.githubusercontent.com/tidybytetools/base64-lite/main/assets/tidybytetools-lockup-light.png" height="44">
    </picture>
  </a>
</p>

# token-count-lite

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/tidybytetools/token-count-lite/blob/main/LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Tests](https://github.com/tidybytetools/token-count-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/tidybytetools/token-count-lite/actions/workflows/tests.yml)

Free tool that counts the tokens in your text or files before you send them to an AI model. Exact for OpenAI models when tiktoken is installed, and a clearly marked estimate when it is not.

Need it at scale in the cloud? The pay-per-use [Count LLM Tokens & Estimate Cost](https://apify.com/tidybytetools/llm-token-counter?utm_source=github&utm_medium=readme&utm_campaign=token-count-lite) on Apify costs $0.0005 per unique text, blank lines and repeats free. It counts for GPT, Claude and Gemini side by side with a built-in price list, and runs big batches from the API or MCP.

Plain code, not AI, so the same input always gives the same output. Runs on your own computer. Your files are never changed. MIT license. Python 3.9 and newer, on Windows, Mac and Linux.

Also searched as: ES: contador de tokens / PT: contador de tokens / DE: Token-Zähler / FR: compteur de tokens / JA: トークン数カウント

## Install

```
pip install git+https://github.com/tidybytetools/token-count-lite
```

Or use pipx, which keeps it in its own space: `pipx install git+https://github.com/tidybytetools/token-count-lite`

For exact OpenAI counts, add tiktoken:

```
pip install "token-count-lite[exact] @ git+https://github.com/tidybytetools/token-count-lite"
```

## Example

A real run on the sample file in this repo:

```
$ token-count-lite samples/prompt.txt --price-per-million 2.50
        26  samples/prompt.txt  $0.0001
        26  total, estimate (install tiktoken for exact OpenAI counts)
```

## Use it

```
token-count-lite prompt.txt notes.md
cat prompt.txt | token-count-lite -
token-count-lite docs/*.md --limit 128000 --price-per-million 2.50 --json
```

Run `token-count-lite --help` to see every option.

## Good to know

- It never changes your input. It writes a new file, and it will not replace a file that is already there unless you add `--overwrite`.
- New files are written to a temporary name first and then moved into place, so a crash never leaves a half-written file.
- Exit codes: `0` all good, `1` some items failed or need a look, `2` bad input or options. Handy in scripts and CI.
- Add `-v` to see what it is doing.

## Honest limits (this is the free version)

- Exact counts for OpenAI encodings only. Other models get an estimate.
- No built-in price list. You type your model's price.
- Text files only. No PDF or Word.

Need more? The [Count LLM Tokens & Estimate Cost](https://apify.com/tidybytetools/llm-token-counter?utm_source=github&utm_medium=readme&utm_campaign=token-count-lite) actor on Apify counts for GPT, Claude and Gemini side by side with a built-in price list, and runs big batches from the API or MCP.

## Tests

```
python -m unittest discover -s tests -v
```

## Links

- [Apify cloud version](https://apify.com/tidybytetools/llm-token-counter?utm_source=github&utm_medium=readme&utm_campaign=token-count-lite)
- [Tidy Byte Tools](https://tidybytetools.com/?utm_source=github&utm_medium=readme&utm_campaign=token-count-lite): more free and paid developer tools

Made by Tidy Byte Tools. If this helped, a star helps others find it.
