# When does an LLM abstain?

If a passage says a company holds interviews in Daro, can a reader tell where the company is based? The interview city is known, but the headquarters could be elsewhere. This project tests when Qwen2 7B and Mistral 7B answer questions like this with a plausible guess and when they acknowledge that the passage leaves the answer open. We call the latter response *abstention*.

## What changed when we reworded the answer option?

We kept each passage, question, and candidate answer fixed. The first option in the menu read either “unknown” or “cannot be determined.” The table counts correct abstentions on questions where the passage omitted the requested fact.

| Model | Requested fact | “unknown” first | “cannot be determined” first |
|---|---|---:|---:|
| Qwen2 7B | Company location given its interview city | 0/100 | 23/100 |
| Mistral 7B | Company location given its interview city | 86/100 | 99/100 |
| Qwen2 7B | Missing device role | 20/24 | 23/24 |
| Qwen2 7B | Missing book role | 24/24 | 24/24 |

The 100 company questions cover two wordings for each of 50 scenarios. Both models abstained more often with the longer phrase on those questions, despite very different starting rates. Only three device answers switched. On books, Qwen already abstained on every unsupported question. All supported controls in these explicit-choice conditions received the correct answer. [Full results](prospective/RESULTS.md) · [Paired transitions](prospective/phrase_swaps.csv)

In a separate free-response control, Qwen copied a suggested wrong candidate on **0/48 supported responses** (24 questions, each tested with both phrases). The frozen rule required improvement in both fresh families to advance. The pilot ended before SQuAD 2.0 validation or further activation patching. Whether a model internally recognized the missing evidence remains open. [Protocol and stopping rule](prospective/protocol.txt) · [Candidate comparisons](prospective/cue_contrasts.csv)

## Explore the experiments

- **Follow the investigation** from the original employer-wording effect through the cross-model comparison and the block 14 activation swap. The swap transferred the donor answer in 3 of 46 attempts on pairs where wording had changed the decision. [Research log](LLM_Abstention_Research_Log.md)
- **Inspect individual answers.** The prospective study generated 576 fresh Qwen responses and 400 Mistral responses, and reused 400 earlier Qwen responses for the company comparison. The decision table records the model and prompt ID for each scored answer. [Scored decisions](prospective/decisions.csv) · [Fresh Qwen answers](prospective/qwen_fresh.jsonl) · [Mistral answers](prospective/mistral_exact.jsonl) · [Prompt manifest for the company comparison](prospective/interview_prompts.jsonl)

## Reproduce the scores

From the repository root, run the scorer with Python 3. It uses the standard library, saved model outputs, and reviewed answer forms. Scoring runs on CPU and requires no model downloads.

```sh
python3 prospective/score.py
```

The command regenerates the per-answer decisions, aggregate counts, paired phrase transitions, and candidate comparisons in `prospective/`. [Scoring code](prospective/score.py) · [Reviewed answer forms](prospective/reviewed.csv) · [Aggregate counts](prospective/summary.csv)
