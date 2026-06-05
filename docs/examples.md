# Examples

Runnable scripts live in [`../examples/`](../examples/). Set credentials first
(`sentraguard login setup_xxx`, or `SENTRAGUARD_API_KEY` + `SENTRAGUARD_BASE_URL`).

| Script | Shows |
|---|---|
| `01_two_line_check.py` | The minimal `import sentraguard; sentraguard.check(...)` path. |
| `02_openai_dropin.py` | One-import OpenAI guardrail. |
| `03_anthropic_dropin.py` | One-import Anthropic guardrail. |
| `04_gemini_dropin.py` | One-import Gemini guardrail. |
| `05_manage_allowlist.py` | List allowlist + read ML settings via dashboard login. |
| `06_async_batch_validate.py` | Concurrent checks with `AsyncSentraGuard`. |
| `07_fail_open_guardrail.py` | Make checks non-fatal with `on_error="allow"`. |

```bash
python examples/01_two_line_check.py
```
