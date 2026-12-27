# How author-keyword reconstruction shapes science maps
## A case study in sign language phonology

Byong-Rae Ryu, Sunghwa Lee, and Se-Eun Jhang · *Linguistic Research*

This repository accompanies a study of 687 publications on sign language phonology. The primary comparison examines how Kullback–Leibler divergence (DKL) and Adaptive Composite Keyword Scoring (CKS) affect science maps at two candidate spans. A separate comparison with ACKS examines whether higher keyword accuracy carries over to network fidelity.

## Public materials

- [Supplementary material](06_LR_Science_Maps_Supplementary_Material.pdf) describes the study design and supplementary results. Section S9 maps analyses to the numerical checks. Sections S10 and S11 discuss query-term exclusions and sensitivity to coding decisions.
- [Replication archive](07_LR_Science_Maps_Replication_code_data.zip) contains analysis scripts, derived network inputs, aggregate annotation tables and checksums. Open `supplement/README.md` inside the archive for the guide to individual analyses.
- [Verification launcher](verify_release.py) checks archive integrity, runs the scripts in a temporary directory and compares recomputed network files with archived results.

**Annotation data are available in aggregate only.** The public files contain no individual author or rater decisions, case-specific model suggestions, pair-level judgments or keys linking decisions to source records.

## Run the checks

Download the repository, extract the repository download if necessary, and open a terminal in the directory containing this README. Keep the replication archive zipped. Use CPython 3.11.9 with assertions enabled.

### Quick check

```sh
python -B verify_release.py
```

This check uses the Python standard library. It verifies the quantitative results, checks the aggregate annotation counts, recomputes agreement, compares the archived mask results and checks Tables S21–S23 from the saved community memberships.

### Full numerical check

In a fresh virtual environment, run the following commands.

```sh
python -m pip install -r requirements.txt
python -B verify_release.py --full --workers 4
```

The full check adds network comparisons across Louvain seeds, lexical deletions, period partitions and lineages, aggregate comparisons, and all 100 overlapping masks. The reference environment uses NetworkX 3.6.1 and NumPy 2.4.6. The script compares **19 regenerated CSV and TSV files** with the public archive. To limit parallel work, set the number of workers to one.

Both modes run offline once their dependencies are available. The launcher returns a nonzero exit status if any check fails. To retain intermediate files, extract the archive separately and follow the individual commands in `supplement/README.md`.

## Scope of the checks

| Analysis | What the public files support |
| --- | --- |
| Reconstruction and mapping | Calculate performance, edge agreement and document participation from derived inputs. |
| Network robustness | Repeat the mask, deletion, seed and period analyses. Check query-term results from saved memberships. |
| Textual support | Recompute the number of additional pairs, including the overlap between the wider-span CKS and ACKS conditions. Check published support counts and percentages for consistency. |
| Rater agreement | Calculate nominal Krippendorff’s alpha and Cohen’s kappa from the aggregate contingency table. |
| Sensitivity to rating choices | Check count ranges and the relationship between the full and reassessed samples in Table S25. |

The primary annotation results cover 374 record–pair combinations. Two additional raters assessed 109 combinations involving 29 distinct pairs. The public files provide the counts in Tables S19, S24 and S25 and a summary of the overlap in Section S8.2. They cannot be used to recode individual combinations or reconstruct pair-level decisions.

The quantitative inputs use local document keys to keep repeated masks consistent. They exclude bibliographic source records, titles and abstracts. Full candidate extraction, scoring model fitting, the reference-corpus comparison and independent checks of the original textual evidence require additional study code or access to the source corpora. No generative model or API is needed for the supplied numerical checks.

Please cite the accompanying article when referring to these materials. For questions about additional study code or reuse of specific materials, contact the corresponding author.
