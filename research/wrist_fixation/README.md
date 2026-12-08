# Can age and activity guide wrist fracture fixation?

For an older adult who has already chosen surgery for an unstable wrist fracture, the most consistent advantage of a volar locking plate was faster early recovery compared with external fixation. In the reserved WRIST participants, the plate group averaged 10 points higher on six-week patient-reported hand outcomes. The mean difference was two points at one year. Predictions from age and activity gave little reason to change the procedure for a particular person. [Randomized trial](https://pubmed.ncbi.nlm.nih.gov/32195857/) · [Public participant file](https://doi.org/10.1371/journal.pone.0232684.s002)

## Measured recovery

The parent trial randomized 187 adults aged 60 or older among three operations. The public activity-analysis file includes 180 of those participants. We assigned 91 to development, of whom 90 had a six-week score available for training, and reserved 89 whole people within procedure. Eighty-four reserved participants had six-week hand scores. The 100 people in the file who chose casting made a different baseline decision and are excluded. The file does not identify who had confirmed osteoporosis. The hand score includes function, daily activities, work, pain, appearance and satisfaction. Higher is better. Eight points was the trial's clinically important difference. [Activity analysis and arm mapping, Table 2](https://doi.org/10.1371/journal.pone.0232684) · [MHQ interpretation](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2781183)

| Reserved outcome, mean (people assessed) | Volar plate | External fixation | Pinning |
|---|---:|---:|---:|
| Six-week hand score, 0–100 | 52.1 (29) | 42.1 (29) | 44.6 (26) |
| Six-week grip, percentage of opposite hand | 30.5% (29) | 22.4% (22) | 21.1% (20) |
| Twelve-month hand score, 0–100 | 85.1 (26) | 83.0 (24) | 83.8 (20) |

![Individual hand scores and mean by randomized procedure](hand_recovery.png)

Each dot represents one person's observed score at that visit. Bars mark means. The reserved six-week plate difference was +10.0 points versus external fixation (95% bootstrap interval −0.2 to +20.2) and +7.5 versus pinning (−3.0 to +17.6). At one year these differences were +2.1 (−5.8 to +10.2) and +1.3 (−7.9 to +11.3). The intervals leave uncertainty about the size of any persistent benefit. [Observed outcomes](outcomes.csv) · [Contrasts](plate_contrasts.csv)

Including development participants, six-week scores were available for 60/65 assigned plates, 60/64 assigned external fixation and 54/58 assigned pinning. If every missing plate score were zero and every missing comparator score 100, the average plate advantage would still be 10.7 points over external fixation and 2.0 over pinning in these randomized people. The opposite extreme gives 24.7 and 16.6 points. These bounds address missing records in this trial. The bootstrap intervals above describe sampling variability. [Missing-outcome bounds](missing_bounds.csv)

## Did the predictions improve the choice?

We froze three forecasts per reserved person before scoring their assigned procedure. Choosing the procedure with the highest mean six-week development score selected a plate for everyone. ParticleGAN selected a plate for 82 and pinning for seven. All seven were in the higher pre-injury activity group. Their predicted gains from switching ranged from 0.6 to 4.1 points. Four actually received a plate, two external fixation and one pinning. The trial therefore supplies just one direct observation of pinning among the seven for whom the model selected it. [Frozen predictions](patient_forecasts.csv) · [Choices](choices.csv) · [Switch analysis](switches.csv)

Mean absolute six-week prediction error was 16.99 points for ParticleGAN, 17.06 for each procedure's development mean and 17.10 for procedure-specific linear regression. With regression adjustment, the estimated gain over the fixed plate choice was −0.7 points (95% interval −3.6 to +1.8). Without adjustment the estimate was −6.6 (−15.4 to +0.8). Both use the randomized assignments of the 84 observed people. Bootstrap intervals condition on the trained rules and the released cohort. The ensemble missed both frozen requirements for advancing a treatment rule. [Errors and learning curves](errors.csv) · [Policy estimates](policy_values.csv) · [Decision](decision.csv)

After scoring, we bounded what the seven switches could accomplish using only the observed assignments and the 0–100 score. The other 82 would receive the same procedure either way, so their individual differences are zero. Even giving every unobserved score the most favorable possible value, the average gain across these 89 people could reach only **4.6 points**. The least favorable average is −5.6. This finite-cohort result leaves open whether some of the seven would personally benefit. [Calculation](switches.py) · [Bounds](switch_bounds.csv)

## What changes for treatment research

When early use of the hand matters and surgery has been chosen, the trial supports discussing plate fixation versus an external fixator. In a separate 140-person low-energy fracture trial, quality of life favored plating during the first six weeks and the difference waned by three months. In WRIST, moderate complications were more frequent with external fixation than with plating (adjusted rate ratio 2.52, 95% CI 1.25–5.09). The public forecasting file lacks individual complications. Anatomy, patient priorities and surgical suitability remain part of the choice. Age and activity alone do not justify assigning these patients to pinning. The comparisons address recovery after a fracture and do not measure prevention of future fragility fractures. [Independent randomized trial](https://pubmed.ncbi.nlm.nih.gov/26709818/) · [WRIST complications](https://pubmed.ncbi.nlm.nih.gov/30657531/)

## Reproduction

The protocol preceded access to reserved individual outcomes. The parent trial results were already public. This is an internal patient holdout from a secondary-analysis dataset. The source reader verifies the publisher's CSV digest and the training code verifies the current PyPI wheel, installed package sources and exact reference ALZ formulation. Twelve procedure-specific fits use ParticleGAN 0.16.2 Unified v17, two settings, two seeds and 3,000 updates. The two settings produced identical checkpoint draws at a matching seed, leaving two distinct seed trajectories per procedure. All 12 fits reproduced every saved array using a second download. Reloading each archive reproduced its original draws. Fresh noise changed one of the 89 ensemble choices. [Frozen protocol](PROTOCOL.md) · [Forecast commit](https://github.com/difflabai/osteoporosis-perturb-gan/commit/d3026bd) · [Formulation](../replication_priorities/inputs/formulation.json) · [All model readouts](model_readouts.csv)

Use Python 3.11, the [shared training dependencies](../replication_priorities/risk_readout/requirements.txt), pandas and matplotlib. From this directory run the following commands. The default mode compares against the committed results.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wrist_cache=/tmp/wrist-fixation
python -B fit.py "$wrist_cache" --jobs 4
python -B forecast.py "$wrist_cache"
python -B evaluate.py "$wrist_cache"
python -B switches.py "$wrist_cache"
python -B figure.py "$wrist_cache"
```
