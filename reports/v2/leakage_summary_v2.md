# Similarity audit of the v2 tasks against HumanEval and MBPP

CodeAssay v2 tasks: 201. Reference corpus: 1138 tasks (HumanEval and MBPP).
Metric: maximum normalized character-level SequenceMatcher ratio against any reference task.
Candidate-overlap threshold: 0.70.

## Input digests (SHA-256)
- `HumanEval.jsonl`: `1d49078ba3e2b196b9344535bef34a43021f038fad9561d6ee7c53450609a6a2`
- `mbpp.jsonl`: `ccf64ceae9c5403bf50a044cb6d505bfd2a2963ee58338ba268fd65beab92a9f`

### Descriptions (title + description)
max 0.107 | mean 0.055 | median 0.053
- above 0.80: 0 tasks
- above 0.70: 0 tasks
- above 0.60: 0 tasks
- above 0.50: 0 tasks
- highest: task286 0.1069 (HumanEval/73), task305 0.1014 (HumanEval/29), task248 0.0878 (HumanEval/111), task278 0.0878 (HumanEval/22), task348 0.0853 (HumanEval/120)

### Reference solutions
max 0.088 | mean 0.053 | median 0.052
- above 0.80: 0 tasks
- above 0.70: 0 tasks
- above 0.60: 0 tasks
- above 0.50: 0 tasks
- highest: task286 0.0884 (mbpp/351), task278 0.0865 (mbpp/121), task285 0.0849 (mbpp/717), task299 0.0831 (mbpp/316), task276 0.0824 (mbpp/122)
