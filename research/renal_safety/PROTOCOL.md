# Can renal-stage models forecast low calcium after starting denosumab?

The practical decision is whether a service can use risk estimates from another centre to plan calcium surveillance for first-dose osteoporosis treatment, especially in dialysis. Compare the clinical basis for anticipating fractures, severe hypocalcemia and cardiovascular events in these patients. All completed reports are public. Initial source review included headline risks and Japanese and Taiwanese outcome counts before this protocol. The comparisons are retrospective. No external outcomes may enter their respective training sets.

## Four-week test

Train on Hsu's Taiwanese cohort with first-dose testing, using counts by filtration ≥30, filtration <30 without dialysis, and dialysis. The three mutually exclusive nadir categories in mg/dL are ≥8.5, 7.0 to <8.5 and <7.0. Retain the authors' total, duration and calcium correction. Test on the independently published Japanese cohort of Kunizawa at four weeks with the same cutoffs, pooling Japanese filtration categories to match Taiwan. Dialysis modalities, baseline risk, blood sampling and supplements may differ.

Fit the two exact ALZ Unified v17 configurations, both seeds and 3,000 updates. Encode ordered states as −1, 0 and +1, decode 4,096 draws per condition by the nearest state with boundaries −0.5 and +0.5, and average seed probabilities within configuration. Archive generator, critic, prior, draws and readouts at 750, 1,500 and 3,000 updates. Compare with raw proportions in the source stratum, Jeffreys-smoothed multinomial proportions (one-half count per class), and the unstratified source proportions. The primary must lower participant-weighted three-class Brier error (sum across categories) by at least 0.005 against every comparator, and have no greater absolute dialysis risk error for either threshold than the raw comparator. Report each stratum and participant-level paired score uncertainty conditional on target stratum sizes. Retain zero-cell uncertainty.

## Different severity definitions and future evaluation

Fit a separate model on Kunizawa counts by the same three renal groups, with nadir categories ≥8.0, 7.0 to <8.0, and <7.0 mg/dL. Test the <8.0 risk on Block's independent 16-week single-dose cohort by renal group. Compare with raw, smoothed and unstratified Japanese estimates and report the effect of different observation periods and preventive care. Keep the US dialysis study's <7.5-or-emergent-care endpoint distinct, including time horizon and baseline calcium subgroups.

Freeze first-dose dialysis forecasts for the Canadian PREFERRED-1 pathway if no compatible randomized results are publicly available. The registry specifies CTCAE grades 2–4, weekly follow-up through week 7 and repeated administration. Future scoring requires an exposed first-dose denominator, albumin-corrected nadirs or aligned grade counts during seven weeks, and compatible thresholds. Record small conversion differences at 2.00 and 1.75 mmol/L. Do not score symptoms, fractures, pooled injections or whole-trial event counts against a biochemical first-dose forecast.

## Clinical interpretation

Quantify what the Japanese first-detection figure can support about events after the first week. Compare its bars with the reported total and bound any unaccounted cases. Check US monitoring requirements against the current prescribing information. Summarize the Taiwanese care change as a nonrandomized comparison. Keep the randomized trial's fracture and BMD outcomes separate from observational fracture estimates, and report severe, symptomatic and emergency outcomes on their stated scales. Clinical utility would require prospectively measured safety and fracture outcomes in patients with advanced CKD.
