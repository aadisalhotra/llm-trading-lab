# Anthropic documentation — dated copies, retrieved 2026-12-04

Saved for `docs/ops/research_rulings/h_res_28_rulings_2026-12-02.md` §1 ("Operations saves dated copies of both pages"). That ruling rests on two provider pages that carry no last-updated date and can change. These are the bytes its statements were checked against.

| File here | Source URL | Retrieved (UTC) | Bytes | sha256 |
|---|---|---|---|---|
| `effort.md` | https://platform.claude.com/docs/en/build-with-claude/effort.md | 2026-12-04T23:52:37Z | 36,912 | `97b187fef4549c13ccfe79465e9d70bd0f1820c6107a0bb4dabca4521fea1b5a` |
| `migration-2026-10-21.md` | https://platform.claude.com/docs/en/api/migration-2026-10-21.md | 2026-12-04T23:52:37Z | 79,950 | `5c25bbf5a65e3ecd9d48800871613a6253c8c2eca17a6411d2af3fe578504286` |

The retrieval was 2026-12-04 at 18:52 ET. Each file is the page's own published markdown (HTTP 200, `text/markdown; charset=utf-8`), saved byte for byte with LF line endings. The git blob of each file is those bytes.

Research read both pages on 2026-12-02. These copies were taken two days later, so they show the pages as they stood on 2026-12-04, not necessarily as Research read them.

The HTML renderings of the same URLs (without `.md`) were fetched in the same session (2026-12-04, about 23:50Z) and are not committed, because they are mostly script bundle:
- `effort`: 744,898 B, `6bfbcd40d5c358503db88e154e76e4d4812bed8337bffe9a46c4c49f21dd14e8`
- `migration-2026-10-21`: 1,224,123 B, `17e5e7a2f295a521e25a7fbd2290f3c6ef93705da4e7c0d616e495df4fc80e3b`

**Key check (H-OPS-02):** before committing, every value in the local `.env` (16 values of 8 characters or more) was searched for in each saved file, in-process, without printing any value. No file contains any of them.

## Check of the ruling's statements

| Statement in `h_res_28_rulings_2026-12-02.md` §1 | Page | In the saved bytes |
|---|---|---|
| "most Claude models default to high effort, and … Claude Opus 5.5 and Claude Haiku 5.5 default to medium" (paraphrase) | effort | present: "Most Claude models default to high effort, spending as many tokens as needed for excellent results; Claude Opus 5.5 and Claude Haiku 5.5 default to medium." (line 243) |
| "Setting `effort` to the model's default (`"medium"` on Claude Opus 5.5 and Claude Haiku 5.5, `"high"` on other models) produces exactly the same behavior as omitting the `effort` parameter entirely." (quotation) | effort | **exact apart from one character:** the page writes "model’s" with a typographic apostrophe (U+2019), the ruling a straight one. Every other character matches (line 246). |
| The guide's breaking changes are document blocks in assistant messages, citations in user messages, the removal of `temperature`, `top_p` and `top_k`, renamed Admin API fields, and SDK changes | migration-2026-10-21 | present: under "Breaking changes", the Messages API subsections are "Document blocks in assistant messages return an error", "Citations in user messages return an error" and "Sampling parameters are removed"; then "Admin API and Claude Enterprise Analytics API"; then "SDK and CLI changes". |
| "Nothing in it concerns thinking, effort, `max_tokens`, stop reasons, usage fields or the model field." | migration-2026-10-21 | consistent: no section heading names any of them. The words occur only in code samples (`"max_tokens": 1024` in an upgrade example), in an Analytics API usage report link, and in a renamed Managed Agents Go type that contains "Effort". |
| §3.1: "Rejected: under API version 2026-10-21 any `temperature`, `top_p` or `top_k`, at any value, returns an error." | migration-2026-10-21 | present: "In `2026-10-21`, a request that sends `temperature`, `top_p`, or `top_k` returns a 400 error, even at the parameter’s default value." |
