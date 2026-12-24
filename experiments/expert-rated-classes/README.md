---
title: "The first outside judge: does a count of broken rules pick the class that experts found hard to maintain?"
date: 2026-12-24
status: met the bar set before the run; the rules' advantage over plain judgment is not shown
---

**Question.** The rules and the measure come from the same place, so agreement between them proves nothing. Does the number of broken rules agree with
people who have never heard of aims?

**The judge.** [A Software Maintainability Dataset](https://figshare.com/articles/dataset/A_Software_Maintainability_Dataset/12801215) (Schnappinger, Fietzke and
Pretschner, ICSME 2020): 304 Java classes of five open projects, each rated by at least three professionals for how maintainable it is.

**Length alone looks like a good measure:** over all 304 classes it follows the experts' rating with a rank correlation of 0.71; between classes of similar length
it hardly does (0.06 to 0.26 in the bands up to 800 lines). So the test uses 24 pairs of similar length (100 to 500 lines), one hard to maintain and one easy.

**Setup.** Fixed before the run (`plan.md`): high 3, medium 2, low 1, added up; at least 17 pairs of 24. Six agents of a cheaper model with
`rules-code-smells.md` and `rules-clean-code.md`, six with only a request to review. None was told of ratings or pairs; the transcripts show that none opened another folder.

| | pairs won (a tie is half) | area under the curve, all 48 |
|---|---|---|
| length | 10 of 24 | 0.49 |
| **score by the rules** | **22 of 24** | 0.82 |
| score without the rules | 21 of 24 | 0.77 |
| overall impression, after checking the rules | 22 of 24 | 0.87 |
| overall impression, without the rules | 20 of 24 | 0.82 |

- **The score is a real measure of something outside aims**, within its reach.
- **The rules do not clearly measure better than the model's own judgment.** The two scores disagree on five pairs, three to two. What the
  rules add is that every point names a rule and a place, which can be checked and disputed.
- **Some rules did not tell the two groups apart here:** `C13`, `C27` and `C29` were found about as often in the easy classes. That is no reason to
  drop them after 48 classes, and changing weights on these results would spoil the test.

**Limits.** Class by class, Java, older code; the experts saw one class at a time, so **objects, levels, links and architecture are not tested**. One run per
arm. The pairs are the clear cases; most classes lie between. The projects are public and the model may know them. Three files were judged to be generated and got
no findings, one of them hard by the experts. The score adds up over a file, so a longer file gets more: compare similar sizes, or versions of the same thing.

**To repeat:** download the archive, take the classes in `pairs.csv`, give them to agents under neutral names with the task files, and add up. For a change to the
rules, draw new pairs: these have been seen.
