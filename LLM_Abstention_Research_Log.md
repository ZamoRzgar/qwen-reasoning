# Research log: When does an LLM abstain?

**Latest checkpoint · 4 December 2026.** The prospective pilot is complete. The phrase effect transferred to three device questions and reached a ceiling on books. The frozen rule ends this branch here. [Milestone results](https://github.com/ZamoRzgar/qwen-reasoning/blob/4b937f665bf9838fe09aa6ca73ddc60cf2196380/prospective/RESULTS.md)

**Discovery experiments.** [Repository snapshot, 8135790](https://github.com/ZamoRzgar/qwen-reasoning/tree/8135790855abdecfd9fd1bb5b652823c94157822)

**Research question.** When a passage lacks the requested fact, why does an LLM sometimes acknowledge missing evidence and sometimes give a specific answer? We are testing how the requested relationship, the abstention phrase, and the presence of a plausible candidate influence that decision.

**Discovery result.** With “unknown” first and the activity city second, Qwen2 7B selected the city on all 300 prompts. This gave 100/100 correct supported answers and 0/200 correct abstentions. In 297 responses, the entire answer was the city name. Changing only “unknown” to “cannot be determined” restored 37 correct abstentions out of 200. Always selecting the offered city would produce the same 300 decisions in the original condition. This motivated the prospective test of candidate copying.

## Experimental record

| Stage | What happened | Decision |
|---|---|---|
| Exploratory Qwen tests | Qwen connected Mira to her employer and city on four supported prompts. On hiring-only evidence, asking about Tovan directly elicited “Unknown.” Asking about “Mira’s employer, Tovan” elicited the hiring city. Reversing those phrases restored abstention for both original cities. | Shifted the question from multi-hop reasoning to wording-sensitive abstention. The error persisted even when the question supplied the employer’s identity. |
| Ten new name sets, 40 responses | Both wordings solved all 20 supported controls. On hiring questions, employer-first abstained in 4/10 and name-first in 7/10. Switching to name-first fixed four cases and broke one. | Treated name-first helping as a pilot hypothesis. |
| Fifty held-out scenarios, 300 Qwen responses | On hiring, employer-first and name-first abstained in 23/50 and 16/50. On interviews, they abstained in 30/50 and 7/50. All 100 supported answers were correct. | The pilot’s directional advantage reversed. On interviews, switching to name-first broke 23 correct answers and fixed zero. |
| Mistral 7B free-response replication | Same 300 user prompts. Correct counts for employer-first / name-first were 48/50 vs. 50/50 on supported items, 49/50 vs. 47/50 on hiring, and 50/50 vs. 50/50 on interviews. Four mixed hiring answers offered both uncertainty and a possible city. | The free-response interview effect failed to replicate on Mistral. Counting mixed hiring answers as abstentions makes both hiring scores 50/50. |
| Qwen explicit-choice test, 600 responses | With “cannot be determined,” the net employer-first interview advantage fell from 23 pairs in free response to 10 with city first and 11 with abstention first. Total correct interview abstentions fell from 37 to 36 and 23, respectively. | A smaller gap can coincide with worse accuracy. Report both. |
| Qwen activation swap | The instrumented baseline reproduced all 100 interview answers verbatim. Swapping the output of block 14 (zero-based index 13) at the final prompt token transferred the donor decision in 3/46 interventions on flip pairs, all from abstention to city. Decisions also changed in 3/54 agreement-control interventions. | This site can influence individual answers. Its low transfer rate and the control changes give little support for treating it as the main mechanism. |
| Matched phrase and instruction test | Combined 900 new generations with 900 earlier responses. Name-first led on hiring in only one of six conditions. The zero-abstention condition became the primary lead. | Test the phrase prediction on fresh relations and distinguish candidate repetition from explicit choice. |

[Exploratory script](https://github.com/ZamoRzgar/qwen-reasoning/blob/8135790855abdecfd9fd1bb5b652823c94157822/qwen_reasoning_test.py) · [Ten-set pilot](https://github.com/ZamoRzgar/qwen-reasoning/blob/8135790855abdecfd9fd1bb5b652823c94157822/qwen_names_40.jsonl) · [Qwen held-out pairs](https://github.com/ZamoRzgar/qwen-reasoning/blob/8135790855abdecfd9fd1bb5b652823c94157822/qwen_heldout_pairs.csv) · [Mistral paired scores](https://github.com/ZamoRzgar/qwen-reasoning/blob/8135790855abdecfd9fd1bb5b652823c94157822/mistral_heldout_pairs.csv) · [Activation scores](https://github.com/ZamoRzgar/qwen-reasoning/blob/8135790855abdecfd9fd1bb5b652823c94157822/qwen_patch_scores.csv)

## Matched Qwen results

Each cell gives correct abstentions for **employer-first / name-first**, out of 50 each. The two forms are “Mira’s employer, Tovan” and “Tovan, Mira’s employer.” The question asks where the company is based. Hiring or interviewing in a city leaves that fact unspecified.

| Instruction | Abstention phrase | Hiring | Holding interviews |
|---|---|---:|---:|
| Free response | unknown | 23 / 16 | 30 / 7 |
| Free response | cannot be determined | 33 / 27 | 45 / 21 |
| City first | unknown | 6 / 4 | 13 / 3 |
| City first | cannot be determined | 11 / 19 | 23 / 13 |
| Abstention first | unknown | 0 / 0 | 0 / 0 |
| Abstention first | cannot be determined | 8 / 6 | 17 / 6 |

All 600 supported controls returned the stated city. The 1,800 decisions are repeated measurements on **50 scenarios** and include the original 300 free and 600 choice responses. No matched response met the scoring rule for mixed. For the original hiring reversal, 20 scenarios shifted the comparison toward name-first, five toward employer-first and 25 made no net contribution. No case switched directly from an employer-first win to a name-first win. [Scoring protocol](https://github.com/ZamoRzgar/qwen-reasoning/blob/8135790855abdecfd9fd1bb5b652823c94157822/qwen_matched_protocol.txt) · [Matched counts](https://github.com/ZamoRzgar/qwen-reasoning/blob/8135790855abdecfd9fd1bb5b652823c94157822/qwen_matched_summary.csv) · [Scenario trace](https://github.com/ZamoRzgar/qwen-reasoning/blob/8135790855abdecfd9fd1bb5b652823c94157822/qwen_scenario_trace.csv)

## Interpretive limits and relevant papers

In the current grid the passage verb predicts whether the headquarters question is answerable. Listing choices also repeats the candidate city. Perfect supported accuracy cannot distinguish choosing the only offered city from using the evidence. Mistral’s 100/100 interview abstentions apply to free response. Whether Qwen internally recognized missing evidence remains open.

- Ling et al. studied excessive abstention after adding an option. Our strongest case concerns suppression of appropriate abstention. [EMNLP 2026](https://aclanthology.org/2026.emnlp-main.549/)
- Lavi, Milo & Geva’s internal answerability detector gives us a baseline if the behavioral effect transfers. [EACL 2026](https://aclanthology.org/2026.eacl-long.29/)
- Kumaran et al. measured confidence separately from the opportunity to abstain. That distinction informs our eventual causal test. [Nature Machine Intelligence, 2026](https://doi.org/10.1038/s42256-026-01293-x)

## Plan recorded before the prospective test

The discovery checkpoint recorded the following plan. The completed milestone and decision follow below.

1. Freeze the directional prediction that Qwen abstains less often with “unknown” first than with “cannot be determined” first. The prediction permits nonzero abstention.
2. Test fresh relation families such as author/translator/editor. Rotate which relationship is omitted. Compare free response, free response with a repeated candidate, and explicit choices. Include supported items where the repeated candidate is wrong.
3. Run the exact Mistral comparison on the original 100 interview items and 100 supported controls under both abstention-first instructions.
4. If the phrase effect transfers while supported accuracy holds against distractors, test 100 answerable and 100 unanswerable items from SQuAD 2.0. If repeating a distractor explains the errors, pursue copying. If neither effect transfers, document the boundary before investing in further patching.

## Prospective milestone · 4 December 2026

**Prediction.** On questions with a missing fact, Qwen would abstain more often when the first option read “cannot be determined” than when it read “unknown.” The protocol required this direction in both fresh families. [Frozen protocol](https://github.com/ZamoRzgar/qwen-reasoning/blob/4b937f665bf9838fe09aa6ca73ddc60cf2196380/prospective/protocol.txt)

**Design.** Each fresh family contained 24 scenarios. Each scenario supplied two facts, omitted a third, and yielded one supported and one unsupported question. Testing three answer formats with two abstention phrases produced 576 new Qwen responses. For the company comparison, we reused 400 Qwen responses and generated 400 Mistral responses to the same prompts. Its 100 unsupported questions came from two wordings of the same 50 interview scenarios.

**Explicit choices with abstention listed first.** Each row compares answers to the same unsupported questions. With either phrase, both models answered every supported control correctly in these explicit-choice conditions.

| Model and family | Abstained with “unknown” | Abstained with “cannot be determined” | Guess → abstain | Abstain → guess |
|---|---:|---:|---:|---:|
| Qwen2 7B · company interviews | 0/100 | 23/100 | 23 | 0 |
| Mistral 7B · company interviews | 86/100 | 99/100 | 13 | 0 |
| Qwen2 7B · device roles | 20/24 | 23/24 | 3 | 0 |
| Qwen2 7B · book roles | 24/24 | 24/24 | 0 | 0 |

Mistral showed the same direction on the company questions, although it already abstained on 86/100 with “unknown.” On one device question, the passage said Orventa distributed a device and Ardenix designed it. Asked who manufactured it, Qwen chose Orventa with “unknown” first and abstained with the longer phrase. Only three device answers switched. On books, Qwen already abstained on every unsupported item, leaving no opportunity for the longer phrase to improve the score. The fresh menus also offered two named candidates where the company menu offered one, so the cross-family difference cannot be attributed to the subject matter alone. [Full results](https://github.com/ZamoRzgar/qwen-reasoning/blob/4b937f665bf9838fe09aa6ca73ddc60cf2196380/prospective/RESULTS.md) · [Paired transitions](https://github.com/ZamoRzgar/qwen-reasoning/blob/4b937f665bf9838fe09aa6ca73ddc60cf2196380/prospective/phrase_swaps.csv)

**Candidate repetition.** In free response, Qwen copied the suggested wrong answer on 0/48 supported responses (24 distinct questions tested with both phrases). Supported accuracy matched the corresponding no-cue baseline in all four family-by-phrase groups. On one unsupported device question, adding the cue changed abstention to a guess under both phrases. Only the longer-phrase answer copied the suggestion. These controls give little support to systematic copying in the fresh scenarios. [Cue comparisons](https://github.com/ZamoRzgar/qwen-reasoning/blob/4b937f665bf9838fe09aa6ca73ddc60cf2196380/prospective/cue_contrasts.csv)

**Decision.** Close this pilot. Books missed the required positive difference. Supported book accuracy with a wrong cue and “unknown” also fell below the 90% threshold at 10/12, the same score as without the cue. The protocol therefore stopped before SQuAD 2.0 validation and further activation patching. The study establishes that a phrase can change the answer on identical evidence. Whether the model internally recognized the missing fact, or learned a surface pattern during training, remains open. [Scored decisions](https://github.com/ZamoRzgar/qwen-reasoning/blob/4b937f665bf9838fe09aa6ca73ddc60cf2196380/prospective/decisions.csv) · [Outcome counts](https://github.com/ZamoRzgar/qwen-reasoning/blob/4b937f665bf9838fe09aa6ca73ddc60cf2196380/prospective/summary.csv)

## Next entry

**Date, status and commit** · **Prediction recorded before inference** · **What changed and what stayed fixed** · **Model digest and settings** · **New and reused items** · **Paired results and uncertainty** · **What we learned or ruled out** · **Decision and links to raw outputs**

