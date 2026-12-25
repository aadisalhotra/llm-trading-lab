# Bundled NLTK data

`sentiment/vader_lexicon.zip`: the VADER sentiment lexicon that scores every headline in the prompt.
It is committed so that no tick and no test downloads it (H-OPS-242). On 2026-12-24 GitHub answered
the download with HTTP 503 and a whole test run failed; in production the same failure would have
shown models a neutral +0.00 for real headlines.

| | |
|---|---|
| Source | https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/sentiment/vader_lexicon.zip (NLTK's own download, package `vader_lexicon`) |
| Fetched | 2026-12-24, 10:25 AM ET |
| Size | 90,486 bytes |
| sha256 | `8adba4294eef3964d820bf655e37e61bdc3a341994356af59b74fb3b4a36ce5c`, the value NLTK's index publishes |
| Lexicon file inside | `vader_lexicon/vader_lexicon.txt`, 434,147 bytes, sha256 `0aabac74cd95def2dbedc04ce55e39698d91113ffadb6d86b87dd337c4d2184d` |
| Authors | C.J. Hutto and Eric Gilbert, https://github.com/cjhutto/vaderSentiment |
| License | MIT, `LICENSE_vaderSentiment.txt` (from that repository) |

The trading and Tests workflows set `NLTK_DATA: third_party/nltk_data`, relative to the repo root.
If the file can't be loaded, `src/data/sentiment.py` still tries the download, and sends a CRITICAL
alert if that fails too.

Changing this file changes the scores models see. `tests/test_vader_lexicon.py` pins its hash.
