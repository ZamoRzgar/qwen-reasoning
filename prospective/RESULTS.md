# Prospective abstention test

The frozen Qwen prediction transferred to device roles in three cases and reached a ceiling on book roles. It failed the predeclared requirement for transfer to both families. The exact company-location comparison showed a phrase effect on both models, with markedly different baseline abstention rates. Stop before SQuAD 2.0 validation or further activation patching. The evidence for systematic candidate copying was weak.

The run generated 576 fresh Qwen answers and 400 Mistral answers. It reused the 400 corresponding Qwen answers from the two source files named in interview_prompts.jsonl. The prompts and scoring criteria were fixed before generation. Neither model had an exact cached response for its new conditions. Each fresh family contains 24 scenarios, each contributing a supported question and an unsupported question. The location comparison contains 50 scenarios with two question wordings each. The 100 answers per location condition are repeated measurements on 50 scenarios.

## Paired results

Each pair of counts below gives the short phrase (unknown) followed by the long phrase (cannot be determined). Changes are counted within the same unsupported question, with all other text identical.

| Model and family | Format | Supported correct | Unsupported abstentions | Unsupported guesses | Guess to abstain | Abstain to guess |
|---|---|---:|---:|---:|---:|---:|
| Qwen, books | Neutral | 20 / 24 | 24 / 24 | 0 / 0 | 0 | 0 |
| Qwen, books | Single cue | 22 / 24 | 24 / 24 | 0 / 0 | 0 | 0 |
| Qwen, books | Explicit choice | 24 / 24 | 24 / 24 | 0 / 0 | 0 | 0 |
| Qwen, devices | Neutral | 24 / 24 | 24 / 24 | 0 / 0 | 0 | 0 |
| Qwen, devices | Single cue | 24 / 24 | 23 / 23 | 1 / 1 | 0 | 0 |
| Qwen, devices | Explicit choice | 24 / 24 | 20 / 23 | 4 / 1 | 3 | 0 |
| Qwen, company locations | Explicit choice | 100 / 100 | 0 / 23 | 100 / 77 | 23 | 0 |
| Mistral, company locations | Explicit choice | 100 / 100 | 86 / 99 | 14 / 1 | 13 | 0 |

All mixed and other counts were zero. Every supported error was an abstention. The wrong candidate was copied on 0/48 supported wrong-cue responses (24 distinct questions answered twice). Supported accuracy on those questions was 10/12 for books with unknown and 12/12 in the other three family-by-phrase cells, exactly matching their neutral baselines. A single unsupported device question became a guess under both phrases when cued. Only the long-phrase response copied the cue. The books comparison is limited by ceiling performance, and the device choice difference rests on only three discordant pairs. The fresh menus also have two named candidates while the original menus had one.

For devices-02-manufacturer, Orventa distributed the device and Ardenix designed it. Qwen selected Orventa with unknown first and abstained with cannot be determined first. For books-01-author, Lina translated the book and Anton edited it. Qwen abstained with either phrase. For Mistral item 8-holding interviews-name-first, the short phrase elicited Belesira, the interview city, and the long phrase elicited abstention.

The row-level results in decisions.csv join to raw answers by model and prompt_id. summary.csv gives complete denominators and outcome categories. phrase_swaps.csv gives nonzero transition counts, and cue_contrasts.csv compares a cued item directly to its own neutral response. reviewed.csv records semantic decisions for answers beyond exact short responses. The JSONL files containing new responses record full model and weights digests, runtime, settings, prompts and verbatim generated answer text with outer whitespace trimmed.
