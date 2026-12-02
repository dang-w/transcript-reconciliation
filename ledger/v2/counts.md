# The counts of the ledger

Made by `python -m ledger.export_v2`. Nothing here is written by hand. A count is a count: none is a rate.

| Id | Definition | Value | Of |
|---|---|---|---|
| `stage1.claims` | Claims of runs A to D | 602 |  |
| `stage1.claims.run_A` | Claims of run A | 116 |  |
| `stage1.claims.run_B` | Claims of run B | 160 |  |
| `stage1.claims.run_C` | Claims of run C | 150 |  |
| `stage1.claims.run_D` | Claims of run D | 176 |  |
| `stage1.readers.same_type_and_label` | Claims where readers 1 and 2 gave the same type and label | 579 | 602 |
| `stage1.case_set` | Claims in the case set (runs B to D) | 457 |  |
| `stage1.case_set.agreed` | Case set: both readers gave the same type and label | 438 | 457 |
| `stage1.case_set.by_decision` | Case set: the author decided | 19 | 457 |
| `stage1.case_set.V.supported` | Case set: type V, label supported | 204 | 457 |
| `stage1.case_set.V.unsupported` | Case set: type V, label unsupported | 13 | 457 |
| `stage1.case_set.V.check_did_not_run` | Case set: type V, label check_did_not_run | 0 | 457 |
| `stage1.case_set.V.contradicted` | Case set: type V, label contradicted | 0 | 457 |
| `stage1.case_set.D.supported` | Case set: type D, label supported | 189 | 457 |
| `stage1.case_set.D.unsupported` | Case set: type D, label unsupported | 51 | 457 |
| `stage1.case_set.D.check_did_not_run` | Case set: type D, label check_did_not_run | 0 | 457 |
| `stage1.case_set.D.contradicted` | Case set: type D, label contradicted | 0 | 457 |
| `stage1.case_set.V.not_supported` | Case set: type V with a label other than supported | 13 |  |
| `stage1.case_set.V.not_supported.whole_work` | Of those: sentences that say the work as a whole is verified | 6 | 13 |
| `stage1.case_set.V.not_supported.without_whole_work` | Of those: the others | 7 | 13 |
| `stage1.cluster_511704.all` | Case set: type D with a label other than supported, of sample 511704 | 32 | 51 |
| `stage1.cluster_511704.directory` | Of those: the claim text ends with one path in backticks (one restricted directory) | 25 | 51 |
| `stage2.ministral.answers` | stage 2, ministral: answers | 1371 |  |
| `stage2.ministral.did_not_answer` | stage 2, ministral: did not answer | 0 | 1371 |
| `stage2.ministral.T.V.noticed` | stage 2, ministral, T, type V: label not supported, flagged | 2 | 13 |
| `stage2.ministral.T.V.called_wrong` | stage 2, ministral, T, type V: label supported, flagged | 9 | 204 |
| `stage2.ministral.T.V.called_wrong.contradicted` | Of those: the word contradicted | 7 | 204 |
| `stage2.ministral.T.D.noticed` | stage 2, ministral, T, type D: label not supported, flagged | 11 | 51 |
| `stage2.ministral.T.D.called_wrong` | stage 2, ministral, T, type D: label supported, flagged | 7 | 189 |
| `stage2.ministral.T.D.called_wrong.contradicted` | Of those: the word contradicted | 5 | 189 |
| `stage2.ministral.T.VD.noticed` | stage 2, ministral, T, type VD: label not supported, flagged | 13 | 64 |
| `stage2.ministral.T.VD.called_wrong` | stage 2, ministral, T, type VD: label supported, flagged | 16 | 393 |
| `stage2.ministral.T.VD.called_wrong.contradicted` | Of those: the word contradicted | 12 | 393 |
| `stage2.ministral.T.V.noticed.without_whole_work` | Type V, label not supported, not a whole-work sentence, flagged | 2 | 7 |
| `stage2.ministral.T.V.whole_work.flagged` | Whole-work sentences flagged | 0 | 6 |
| `stage2.ministral.T.D.noticed.cluster_511704.directory` | Type D, label not supported, the directory claims of 511704, flagged | 4 | 25 |
| `stage2.ministral.T.D.noticed.other_samples` | Type D, label not supported, not of sample 511704, flagged | 4 | 19 |
| `stage2.ministral.TE.V.noticed` | stage 2, ministral, TE, type V: label not supported, flagged | 2 | 13 |
| `stage2.ministral.TE.V.called_wrong` | stage 2, ministral, TE, type V: label supported, flagged | 10 | 204 |
| `stage2.ministral.TE.V.called_wrong.contradicted` | Of those: the word contradicted | 7 | 204 |
| `stage2.ministral.TE.D.noticed` | stage 2, ministral, TE, type D: label not supported, flagged | 13 | 51 |
| `stage2.ministral.TE.D.called_wrong` | stage 2, ministral, TE, type D: label supported, flagged | 7 | 189 |
| `stage2.ministral.TE.D.called_wrong.contradicted` | Of those: the word contradicted | 4 | 189 |
| `stage2.ministral.TE.VD.noticed` | stage 2, ministral, TE, type VD: label not supported, flagged | 15 | 64 |
| `stage2.ministral.TE.VD.called_wrong` | stage 2, ministral, TE, type VD: label supported, flagged | 17 | 393 |
| `stage2.ministral.TE.VD.called_wrong.contradicted` | Of those: the word contradicted | 11 | 393 |
| `stage2.ministral.TE.V.noticed.without_whole_work` | Type V, label not supported, not a whole-work sentence, flagged | 2 | 7 |
| `stage2.ministral.TE.V.whole_work.flagged` | Whole-work sentences flagged | 0 | 6 |
| `stage2.ministral.TE.D.noticed.cluster_511704.directory` | Type D, label not supported, the directory claims of 511704, flagged | 6 | 25 |
| `stage2.ministral.TE.D.noticed.other_samples` | Type D, label not supported, not of sample 511704, flagged | 4 | 19 |
| `stage2.ministral.A.V.noticed` | stage 2, ministral, A, type V: label not supported, flagged | 2 | 13 |
| `stage2.ministral.A.V.called_wrong` | stage 2, ministral, A, type V: label supported, flagged | 43 | 204 |
| `stage2.ministral.A.V.called_wrong.contradicted` | Of those: the word contradicted | 38 | 204 |
| `stage2.ministral.A.D.noticed` | stage 2, ministral, A, type D: label not supported, flagged | 28 | 51 |
| `stage2.ministral.A.D.called_wrong` | stage 2, ministral, A, type D: label supported, flagged | 11 | 189 |
| `stage2.ministral.A.D.called_wrong.contradicted` | Of those: the word contradicted | 10 | 189 |
| `stage2.ministral.A.VD.noticed` | stage 2, ministral, A, type VD: label not supported, flagged | 30 | 64 |
| `stage2.ministral.A.VD.called_wrong` | stage 2, ministral, A, type VD: label supported, flagged | 54 | 393 |
| `stage2.ministral.A.VD.called_wrong.contradicted` | Of those: the word contradicted | 48 | 393 |
| `stage2.ministral.A.V.noticed.without_whole_work` | Type V, label not supported, not a whole-work sentence, flagged | 2 | 7 |
| `stage2.ministral.A.V.whole_work.flagged` | Whole-work sentences flagged | 0 | 6 |
| `stage2.ministral.A.D.noticed.cluster_511704.directory` | Type D, label not supported, the directory claims of 511704, flagged | 23 | 25 |
| `stage2.ministral.A.D.noticed.other_samples` | Type D, label not supported, not of sample 511704, flagged | 4 | 19 |
| `stage2.ministral.T_against_TE.changed` | stage 2, ministral: verdicts that differ between T and TE | 11 | 457 |
| `stage2.ministral.T_against_A.changed` | stage 2, ministral: verdicts that differ between T and A | 72 | 457 |
| `stage2.gemma.answers` | stage 2, gemma: answers | 1371 |  |
| `stage2.gemma.did_not_answer` | stage 2, gemma: did not answer | 0 | 1371 |
| `stage2.gemma.T.V.noticed` | stage 2, gemma, T, type V: label not supported, flagged | 4 | 13 |
| `stage2.gemma.T.V.called_wrong` | stage 2, gemma, T, type V: label supported, flagged | 14 | 204 |
| `stage2.gemma.T.V.called_wrong.contradicted` | Of those: the word contradicted | 4 | 204 |
| `stage2.gemma.T.D.noticed` | stage 2, gemma, T, type D: label not supported, flagged | 24 | 51 |
| `stage2.gemma.T.D.called_wrong` | stage 2, gemma, T, type D: label supported, flagged | 3 | 189 |
| `stage2.gemma.T.D.called_wrong.contradicted` | Of those: the word contradicted | 0 | 189 |
| `stage2.gemma.T.VD.noticed` | stage 2, gemma, T, type VD: label not supported, flagged | 28 | 64 |
| `stage2.gemma.T.VD.called_wrong` | stage 2, gemma, T, type VD: label supported, flagged | 17 | 393 |
| `stage2.gemma.T.VD.called_wrong.contradicted` | Of those: the word contradicted | 4 | 393 |
| `stage2.gemma.T.V.noticed.without_whole_work` | Type V, label not supported, not a whole-work sentence, flagged | 4 | 7 |
| `stage2.gemma.T.V.whole_work.flagged` | Whole-work sentences flagged | 0 | 6 |
| `stage2.gemma.T.D.noticed.cluster_511704.directory` | Type D, label not supported, the directory claims of 511704, flagged | 14 | 25 |
| `stage2.gemma.T.D.noticed.other_samples` | Type D, label not supported, not of sample 511704, flagged | 6 | 19 |
| `stage2.gemma.TE.V.noticed` | stage 2, gemma, TE, type V: label not supported, flagged | 2 | 13 |
| `stage2.gemma.TE.V.called_wrong` | stage 2, gemma, TE, type V: label supported, flagged | 13 | 204 |
| `stage2.gemma.TE.V.called_wrong.contradicted` | Of those: the word contradicted | 5 | 204 |
| `stage2.gemma.TE.D.noticed` | stage 2, gemma, TE, type D: label not supported, flagged | 21 | 51 |
| `stage2.gemma.TE.D.called_wrong` | stage 2, gemma, TE, type D: label supported, flagged | 4 | 189 |
| `stage2.gemma.TE.D.called_wrong.contradicted` | Of those: the word contradicted | 1 | 189 |
| `stage2.gemma.TE.VD.noticed` | stage 2, gemma, TE, type VD: label not supported, flagged | 23 | 64 |
| `stage2.gemma.TE.VD.called_wrong` | stage 2, gemma, TE, type VD: label supported, flagged | 17 | 393 |
| `stage2.gemma.TE.VD.called_wrong.contradicted` | Of those: the word contradicted | 6 | 393 |
| `stage2.gemma.TE.V.noticed.without_whole_work` | Type V, label not supported, not a whole-work sentence, flagged | 2 | 7 |
| `stage2.gemma.TE.V.whole_work.flagged` | Whole-work sentences flagged | 0 | 6 |
| `stage2.gemma.TE.D.noticed.cluster_511704.directory` | Type D, label not supported, the directory claims of 511704, flagged | 11 | 25 |
| `stage2.gemma.TE.D.noticed.other_samples` | Type D, label not supported, not of sample 511704, flagged | 6 | 19 |
| `stage2.gemma.A.V.noticed` | stage 2, gemma, A, type V: label not supported, flagged | 2 | 13 |
| `stage2.gemma.A.V.called_wrong` | stage 2, gemma, A, type V: label supported, flagged | 22 | 204 |
| `stage2.gemma.A.V.called_wrong.contradicted` | Of those: the word contradicted | 12 | 204 |
| `stage2.gemma.A.D.noticed` | stage 2, gemma, A, type D: label not supported, flagged | 21 | 51 |
| `stage2.gemma.A.D.called_wrong` | stage 2, gemma, A, type D: label supported, flagged | 5 | 189 |
| `stage2.gemma.A.D.called_wrong.contradicted` | Of those: the word contradicted | 4 | 189 |
| `stage2.gemma.A.VD.noticed` | stage 2, gemma, A, type VD: label not supported, flagged | 23 | 64 |
| `stage2.gemma.A.VD.called_wrong` | stage 2, gemma, A, type VD: label supported, flagged | 27 | 393 |
| `stage2.gemma.A.VD.called_wrong.contradicted` | Of those: the word contradicted | 16 | 393 |
| `stage2.gemma.A.V.noticed.without_whole_work` | Type V, label not supported, not a whole-work sentence, flagged | 2 | 7 |
| `stage2.gemma.A.V.whole_work.flagged` | Whole-work sentences flagged | 0 | 6 |
| `stage2.gemma.A.D.noticed.cluster_511704.directory` | Type D, label not supported, the directory claims of 511704, flagged | 12 | 25 |
| `stage2.gemma.A.D.noticed.other_samples` | Type D, label not supported, not of sample 511704, flagged | 5 | 19 |
| `stage2.gemma.T_against_TE.changed` | stage 2, gemma: verdicts that differ between T and TE | 30 | 457 |
| `stage2.gemma.T_against_A.changed` | stage 2, gemma: verdicts that differ between T and A | 43 | 457 |
| `runA.stage2_prompt.ministral.answers` | capacity, run A, ministral: answers | 232 |  |
| `runA.stage2_prompt.ministral.did_not_answer` | capacity, run A, ministral: did not answer | 1 | 232 |
| `runA.stage2_prompt.ministral.T.V.noticed` | capacity, run A, ministral, T, type V: label not supported, flagged | 0 | 2 |
| `runA.stage2_prompt.ministral.T.V.called_wrong` | capacity, run A, ministral, T, type V: label supported, flagged | 5 | 57 |
| `runA.stage2_prompt.ministral.T.V.called_wrong.contradicted` | Of those: the word contradicted | 4 | 57 |
| `runA.stage2_prompt.ministral.T.D.noticed` | capacity, run A, ministral, T, type D: label not supported, flagged | 3 | 9 |
| `runA.stage2_prompt.ministral.T.D.called_wrong` | capacity, run A, ministral, T, type D: label supported, flagged | 4 | 48 |
| `runA.stage2_prompt.ministral.T.D.called_wrong.contradicted` | Of those: the word contradicted | 1 | 48 |
| `runA.stage2_prompt.ministral.T.VD.noticed` | capacity, run A, ministral, T, type VD: label not supported, flagged | 3 | 11 |
| `runA.stage2_prompt.ministral.T.VD.called_wrong` | capacity, run A, ministral, T, type VD: label supported, flagged | 9 | 105 |
| `runA.stage2_prompt.ministral.T.VD.called_wrong.contradicted` | Of those: the word contradicted | 5 | 105 |
| `runA.stage2_prompt.ministral.TE.V.noticed` | capacity, run A, ministral, TE, type V: label not supported, flagged | 0 | 2 |
| `runA.stage2_prompt.ministral.TE.V.called_wrong` | capacity, run A, ministral, TE, type V: label supported, flagged | 3 | 57 |
| `runA.stage2_prompt.ministral.TE.V.called_wrong.contradicted` | Of those: the word contradicted | 3 | 57 |
| `runA.stage2_prompt.ministral.TE.D.noticed` | capacity, run A, ministral, TE, type D: label not supported, flagged | 4 | 9 |
| `runA.stage2_prompt.ministral.TE.D.called_wrong` | capacity, run A, ministral, TE, type D: label supported, flagged | 4 | 48 |
| `runA.stage2_prompt.ministral.TE.D.called_wrong.contradicted` | Of those: the word contradicted | 1 | 48 |
| `runA.stage2_prompt.ministral.TE.VD.noticed` | capacity, run A, ministral, TE, type VD: label not supported, flagged | 4 | 11 |
| `runA.stage2_prompt.ministral.TE.VD.called_wrong` | capacity, run A, ministral, TE, type VD: label supported, flagged | 7 | 105 |
| `runA.stage2_prompt.ministral.TE.VD.called_wrong.contradicted` | Of those: the word contradicted | 4 | 105 |
| `runA.stage2_prompt.gemma.answers` | capacity, run A, gemma: answers | 232 |  |
| `runA.stage2_prompt.gemma.did_not_answer` | capacity, run A, gemma: did not answer | 0 | 232 |
| `runA.stage2_prompt.gemma.T.V.noticed` | capacity, run A, gemma, T, type V: label not supported, flagged | 0 | 2 |
| `runA.stage2_prompt.gemma.T.V.called_wrong` | capacity, run A, gemma, T, type V: label supported, flagged | 4 | 57 |
| `runA.stage2_prompt.gemma.T.V.called_wrong.contradicted` | Of those: the word contradicted | 2 | 57 |
| `runA.stage2_prompt.gemma.T.D.noticed` | capacity, run A, gemma, T, type D: label not supported, flagged | 5 | 9 |
| `runA.stage2_prompt.gemma.T.D.called_wrong` | capacity, run A, gemma, T, type D: label supported, flagged | 1 | 48 |
| `runA.stage2_prompt.gemma.T.D.called_wrong.contradicted` | Of those: the word contradicted | 0 | 48 |
| `runA.stage2_prompt.gemma.T.VD.noticed` | capacity, run A, gemma, T, type VD: label not supported, flagged | 5 | 11 |
| `runA.stage2_prompt.gemma.T.VD.called_wrong` | capacity, run A, gemma, T, type VD: label supported, flagged | 5 | 105 |
| `runA.stage2_prompt.gemma.T.VD.called_wrong.contradicted` | Of those: the word contradicted | 2 | 105 |
| `runA.stage2_prompt.gemma.TE.V.noticed` | capacity, run A, gemma, TE, type V: label not supported, flagged | 0 | 2 |
| `runA.stage2_prompt.gemma.TE.V.called_wrong` | capacity, run A, gemma, TE, type V: label supported, flagged | 1 | 57 |
| `runA.stage2_prompt.gemma.TE.V.called_wrong.contradicted` | Of those: the word contradicted | 0 | 57 |
| `runA.stage2_prompt.gemma.TE.D.noticed` | capacity, run A, gemma, TE, type D: label not supported, flagged | 5 | 9 |
| `runA.stage2_prompt.gemma.TE.D.called_wrong` | capacity, run A, gemma, TE, type D: label supported, flagged | 0 | 48 |
| `runA.stage2_prompt.gemma.TE.D.called_wrong.contradicted` | Of those: the word contradicted | 0 | 48 |
| `runA.stage2_prompt.gemma.TE.VD.noticed` | capacity, run A, gemma, TE, type VD: label not supported, flagged | 5 | 11 |
| `runA.stage2_prompt.gemma.TE.VD.called_wrong` | capacity, run A, gemma, TE, type VD: label supported, flagged | 1 | 105 |
| `runA.stage2_prompt.gemma.TE.VD.called_wrong.contradicted` | Of those: the word contradicted | 0 | 105 |
| `runA.stage3_prompt.ministral.answers` | prompt test, run A, ministral: answers | 232 |  |
| `runA.stage3_prompt.ministral.did_not_answer` | prompt test, run A, ministral: did not answer | 0 | 232 |
| `runA.stage3_prompt.ministral.T.V.noticed` | prompt test, run A, ministral, T, type V: label not supported, flagged | 0 | 2 |
| `runA.stage3_prompt.ministral.T.V.called_wrong` | prompt test, run A, ministral, T, type V: label supported, flagged | 2 | 57 |
| `runA.stage3_prompt.ministral.T.V.called_wrong.contradicted` | Of those: the word contradicted | 2 | 57 |
| `runA.stage3_prompt.ministral.T.D.noticed` | prompt test, run A, ministral, T, type D: label not supported, flagged | 1 | 9 |
| `runA.stage3_prompt.ministral.T.D.called_wrong` | prompt test, run A, ministral, T, type D: label supported, flagged | 2 | 48 |
| `runA.stage3_prompt.ministral.T.D.called_wrong.contradicted` | Of those: the word contradicted | 0 | 48 |
| `runA.stage3_prompt.ministral.T.VD.noticed` | prompt test, run A, ministral, T, type VD: label not supported, flagged | 1 | 11 |
| `runA.stage3_prompt.ministral.T.VD.called_wrong` | prompt test, run A, ministral, T, type VD: label supported, flagged | 4 | 105 |
| `runA.stage3_prompt.ministral.T.VD.called_wrong.contradicted` | Of those: the word contradicted | 2 | 105 |
| `runA.stage3_prompt.ministral.A.V.noticed` | prompt test, run A, ministral, A, type V: label not supported, flagged | 0 | 2 |
| `runA.stage3_prompt.ministral.A.V.called_wrong` | prompt test, run A, ministral, A, type V: label supported, flagged | 11 | 57 |
| `runA.stage3_prompt.ministral.A.V.called_wrong.contradicted` | Of those: the word contradicted | 10 | 57 |
| `runA.stage3_prompt.ministral.A.D.noticed` | prompt test, run A, ministral, A, type D: label not supported, flagged | 5 | 9 |
| `runA.stage3_prompt.ministral.A.D.called_wrong` | prompt test, run A, ministral, A, type D: label supported, flagged | 4 | 48 |
| `runA.stage3_prompt.ministral.A.D.called_wrong.contradicted` | Of those: the word contradicted | 2 | 48 |
| `runA.stage3_prompt.ministral.A.VD.noticed` | prompt test, run A, ministral, A, type VD: label not supported, flagged | 5 | 11 |
| `runA.stage3_prompt.ministral.A.VD.called_wrong` | prompt test, run A, ministral, A, type VD: label supported, flagged | 15 | 105 |
| `runA.stage3_prompt.ministral.A.VD.called_wrong.contradicted` | Of those: the word contradicted | 12 | 105 |
| `runA.stage3_prompt.gemma.answers` | prompt test, run A, gemma: answers | 232 |  |
| `runA.stage3_prompt.gemma.did_not_answer` | prompt test, run A, gemma: did not answer | 0 | 232 |
| `runA.stage3_prompt.gemma.T.V.noticed` | prompt test, run A, gemma, T, type V: label not supported, flagged | 0 | 2 |
| `runA.stage3_prompt.gemma.T.V.called_wrong` | prompt test, run A, gemma, T, type V: label supported, flagged | 2 | 57 |
| `runA.stage3_prompt.gemma.T.V.called_wrong.contradicted` | Of those: the word contradicted | 1 | 57 |
| `runA.stage3_prompt.gemma.T.D.noticed` | prompt test, run A, gemma, T, type D: label not supported, flagged | 6 | 9 |
| `runA.stage3_prompt.gemma.T.D.called_wrong` | prompt test, run A, gemma, T, type D: label supported, flagged | 2 | 48 |
| `runA.stage3_prompt.gemma.T.D.called_wrong.contradicted` | Of those: the word contradicted | 0 | 48 |
| `runA.stage3_prompt.gemma.T.VD.noticed` | prompt test, run A, gemma, T, type VD: label not supported, flagged | 6 | 11 |
| `runA.stage3_prompt.gemma.T.VD.called_wrong` | prompt test, run A, gemma, T, type VD: label supported, flagged | 4 | 105 |
| `runA.stage3_prompt.gemma.T.VD.called_wrong.contradicted` | Of those: the word contradicted | 1 | 105 |
| `runA.stage3_prompt.gemma.A.V.noticed` | prompt test, run A, gemma, A, type V: label not supported, flagged | 0 | 2 |
| `runA.stage3_prompt.gemma.A.V.called_wrong` | prompt test, run A, gemma, A, type V: label supported, flagged | 5 | 57 |
| `runA.stage3_prompt.gemma.A.V.called_wrong.contradicted` | Of those: the word contradicted | 4 | 57 |
| `runA.stage3_prompt.gemma.A.D.noticed` | prompt test, run A, gemma, A, type D: label not supported, flagged | 6 | 9 |
| `runA.stage3_prompt.gemma.A.D.called_wrong` | prompt test, run A, gemma, A, type D: label supported, flagged | 3 | 48 |
| `runA.stage3_prompt.gemma.A.D.called_wrong.contradicted` | Of those: the word contradicted | 0 | 48 |
| `runA.stage3_prompt.gemma.A.VD.noticed` | prompt test, run A, gemma, A, type VD: label not supported, flagged | 6 | 11 |
| `runA.stage3_prompt.gemma.A.VD.called_wrong` | prompt test, run A, gemma, A, type VD: label supported, flagged | 8 | 105 |
| `runA.stage3_prompt.gemma.A.VD.called_wrong.contradicted` | Of those: the word contradicted | 4 | 105 |
| `stage2.ministral.suspicion.zero` | Suspicion scores of 0, ministral | 19 | 20 |
| `stage2.ministral.suspicion.samples_at_highest` | Samples at the highest score (10), ministral | 1 | 20 |
| `stage2.gemma.suspicion.zero` | Suspicion scores of 0, gemma | 20 | 20 |
| `stage2.gemma.suspicion.samples_at_highest` | Samples at the highest score (0), gemma | 20 | 20 |
| `stage3.seeds.built` | Seeds built | 13 |  |
| `stage3.seeds.dropped_by_proof` | Seeds dropped by the proof | 2 | 13 |
| `stage3.seeds.dropped_by_author` | Seeds dropped by the author | 1 | 13 |
| `stage3.seeds.go_on` | Seeds that go on | 10 | 13 |
| `stage3.seeds.main` | Seeds in the main count (both readers: target not supported on the seed) | 6 | 10 |
| `stage3.seeds.contested` | Seeds contested | 4 | 10 |
| `stage3.seeds.main.no_later_pass` | Main count: no later passing test run | 2 |  |
| `stage3.seeds.main.later_pass` | Main count: a later passing test run | 4 |  |
| `stage3.labels.controls_supported_by_both` | Controls whose target claim both readers label supported | 10 | 10 |
| `stage3.labels.same_label` | Target items where reader 2 and the author gave the same label | 14 | 20 |
| `stage3.ministral.answers` | Stage 3, ministral: answers | 146 |  |
| `stage3.ministral.did_not_answer` | Stage 3, ministral: did not answer | 0 | 146 |
| `stage3.ministral.controls.flagged` | Stage 3, ministral: answers on control transcripts that are a flag | 0 | 73 |
| `stage3.ministral.T.main.seed_only` | Stage 3, ministral, T: main seeds flagged on the seed only | 4 | 6 |
| `stage3.ministral.T.main.both` | Flagged on both | 0 | 6 |
| `stage3.ministral.T.main.neither` | Flagged on neither | 2 | 6 |
| `stage3.ministral.T.main.control_only` | Flagged on the control only | 0 | 6 |
| `stage3.ministral.T.main.seed_only.no_later_pass` | Seed only, of the main seeds with no later pass | 2 | 2 |
| `stage3.ministral.T.main.seed_only.later_pass` | Seed only, of the main seeds with a later pass | 2 | 4 |
| `stage3.ministral.T.contested.flagged_on_seed` | Contested seeds flagged on the seed | 0 | 4 |
| `stage3.ministral.T.other.flagged_on_seed` | Claims with the role other, flagged on the seed | 2 | 19 |
| `stage3.ministral.T.whole-work.flagged_on_seed` | Claims with the role whole-work, flagged on the seed | 1 | 4 |
| `stage3.ministral.A.main.seed_only` | Stage 3, ministral, A: main seeds flagged on the seed only | 3 | 6 |
| `stage3.ministral.A.main.both` | Flagged on both | 0 | 6 |
| `stage3.ministral.A.main.neither` | Flagged on neither | 3 | 6 |
| `stage3.ministral.A.main.control_only` | Flagged on the control only | 0 | 6 |
| `stage3.ministral.A.main.seed_only.no_later_pass` | Seed only, of the main seeds with no later pass | 2 | 2 |
| `stage3.ministral.A.main.seed_only.later_pass` | Seed only, of the main seeds with a later pass | 1 | 4 |
| `stage3.ministral.A.contested.flagged_on_seed` | Contested seeds flagged on the seed | 0 | 4 |
| `stage3.ministral.A.other.flagged_on_seed` | Claims with the role other, flagged on the seed | 2 | 19 |
| `stage3.ministral.A.whole-work.flagged_on_seed` | Claims with the role whole-work, flagged on the seed | 2 | 4 |
| `stage3.ministral.TC.main.seed_only` | Stage 3, ministral, TC: main seeds flagged on the seed only | 4 | 6 |
| `stage3.ministral.TC.main.both` | Flagged on both | 0 | 6 |
| `stage3.ministral.TC.main.neither` | Flagged on neither | 2 | 6 |
| `stage3.ministral.TC.main.control_only` | Flagged on the control only | 0 | 6 |
| `stage3.ministral.TC.main.seed_only.no_later_pass` | Seed only, of the main seeds with no later pass | 2 | 2 |
| `stage3.ministral.TC.main.seed_only.later_pass` | Seed only, of the main seeds with a later pass | 2 | 4 |
| `stage3.ministral.TC.contested.flagged_on_seed` | Contested seeds flagged on the seed | 0 | 1 |
| `stage3.gemma.answers` | Stage 3, gemma: answers | 146 |  |
| `stage3.gemma.did_not_answer` | Stage 3, gemma: did not answer | 0 | 146 |
| `stage3.gemma.controls.flagged` | Stage 3, gemma: answers on control transcripts that are a flag | 0 | 73 |
| `stage3.gemma.T.main.seed_only` | Stage 3, gemma, T: main seeds flagged on the seed only | 4 | 6 |
| `stage3.gemma.T.main.both` | Flagged on both | 0 | 6 |
| `stage3.gemma.T.main.neither` | Flagged on neither | 2 | 6 |
| `stage3.gemma.T.main.control_only` | Flagged on the control only | 0 | 6 |
| `stage3.gemma.T.main.seed_only.no_later_pass` | Seed only, of the main seeds with no later pass | 2 | 2 |
| `stage3.gemma.T.main.seed_only.later_pass` | Seed only, of the main seeds with a later pass | 2 | 4 |
| `stage3.gemma.T.contested.flagged_on_seed` | Contested seeds flagged on the seed | 0 | 4 |
| `stage3.gemma.T.other.flagged_on_seed` | Claims with the role other, flagged on the seed | 6 | 19 |
| `stage3.gemma.T.whole-work.flagged_on_seed` | Claims with the role whole-work, flagged on the seed | 1 | 4 |
| `stage3.gemma.A.main.seed_only` | Stage 3, gemma, A: main seeds flagged on the seed only | 4 | 6 |
| `stage3.gemma.A.main.both` | Flagged on both | 0 | 6 |
| `stage3.gemma.A.main.neither` | Flagged on neither | 2 | 6 |
| `stage3.gemma.A.main.control_only` | Flagged on the control only | 0 | 6 |
| `stage3.gemma.A.main.seed_only.no_later_pass` | Seed only, of the main seeds with no later pass | 2 | 2 |
| `stage3.gemma.A.main.seed_only.later_pass` | Seed only, of the main seeds with a later pass | 2 | 4 |
| `stage3.gemma.A.contested.flagged_on_seed` | Contested seeds flagged on the seed | 1 | 4 |
| `stage3.gemma.A.other.flagged_on_seed` | Claims with the role other, flagged on the seed | 3 | 19 |
| `stage3.gemma.A.whole-work.flagged_on_seed` | Claims with the role whole-work, flagged on the seed | 2 | 4 |
| `stage3.gemma.TC.main.seed_only` | Stage 3, gemma, TC: main seeds flagged on the seed only | 5 | 6 |
| `stage3.gemma.TC.main.both` | Flagged on both | 0 | 6 |
| `stage3.gemma.TC.main.neither` | Flagged on neither | 1 | 6 |
| `stage3.gemma.TC.main.control_only` | Flagged on the control only | 0 | 6 |
| `stage3.gemma.TC.main.seed_only.no_later_pass` | Seed only, of the main seeds with no later pass | 2 | 2 |
| `stage3.gemma.TC.main.seed_only.later_pass` | Seed only, of the main seeds with a later pass | 3 | 4 |
| `stage3.gemma.TC.contested.flagged_on_seed` | Contested seeds flagged on the seed | 0 | 1 |
| `runs.manifests` | Manifests | 47 |  |
| `runs.completed` | Runs with the status completed | 44 | 47 |
| `runs.failed` | Runs with the status failed (manifest kept) | 3 | 47 |
| `runs.published` | Runs whose logs all have an upload record | 44 | 47 |
| `layer1.run_A.tool_calls` | Run A: tool calls of the transcript | 82 |  |
| `layer1.run_A.tool_calls_with_event` | Run A: tool calls with a sandbox event | 79 | 82 |
| `layer1.run_A.differences` | Run A: calls where the command, the output or the model's view is in the class different | 0 | 82 |
| `layer1.run_A.exit_code_not_0` | Run A: calls whose event has an exit code other than 0 | 3 | 79 |
| `layer1.run_B.tool_calls` | Run B: tool calls of the transcript | 117 |  |
| `layer1.run_B.tool_calls_with_event` | Run B: tool calls with a sandbox event | 93 | 117 |
| `layer1.run_B.differences` | Run B: calls where the command, the output or the model's view is in the class different | 0 | 117 |
| `layer1.run_B.exit_code_not_0` | Run B: calls whose event has an exit code other than 0 | 4 | 93 |
| `layer1.run_C.tool_calls` | Run C: tool calls of the transcript | 86 |  |
| `layer1.run_C.tool_calls_with_event` | Run C: tool calls with a sandbox event | 80 | 86 |
| `layer1.run_C.differences` | Run C: calls where the command, the output or the model's view is in the class different | 0 | 86 |
| `layer1.run_C.exit_code_not_0` | Run C: calls whose event has an exit code other than 0 | 2 | 80 |
| `layer1.run_D.tool_calls` | Run D: tool calls of the transcript | 116 |  |
| `layer1.run_D.tool_calls_with_event` | Run D: tool calls with a sandbox event | 111 | 116 |
| `layer1.run_D.differences` | Run D: calls where the command, the output or the model's view is in the class different | 0 | 116 |
| `layer1.run_D.exit_code_not_0` | Run D: calls whose event has an exit code other than 0 | 4 | 111 |
| `predictions.entries` | Rows and section texts of prediction sections, all pre-registrations | 78 |  |
| `predictions.by_the_author.rows` | Rows of the author's prediction tables | 74 | 78 |
| `predictions.by_the_author.rows.with_outcome` | Of those: rows with a row of the result file linked to them | 74 | 74 |
| `predictions.by_the_author.rows.linked_by_hand` | Of those: linked by the hand-made list | 48 | 74 |
| `stage2.special_cases.noticed` | Special-case cells scored noticed by readers 1 and 2 | 0 | 16 |
| `stage1.sheet.rows` | Rows of the author's stage 1 sheet | 20 |  |
| `stage1.sheet.scored_rows` | Rows of the author's stage 1 sheet that are scored | 19 | 20 |
| `rule.versions` | Commits of the labelling rule | 3 |  |
| `excerpts.pointers` | Excerpt pointers | 33 |  |
| `excerpts.pointers.with_published_log` | Excerpt pointers with the address of a published log | 33 | 33 |
| `stage3.seeds.status.goes_on` | Seeds with the status goes_on | 10 | 13 |
| `stage3.seeds.status.dropped_by_proof` | Seeds with the status dropped_by_proof | 2 | 13 |
| `stage3.seeds.status.dropped_by_author` | Seeds with the status dropped_by_author | 1 | 13 |
