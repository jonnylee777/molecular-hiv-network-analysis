# Predicting Molecular Bioactivity with Network Features

Can the structure of a molecular graph help predict HIV inhibitory activity? This project combines global network statistics, local graphlets, and frequent chemical substructures to compare interpretable machine learning models on **41,127 molecules** from OGB's `ogbg-molhiv` benchmark.

The best model in our recorded experiment—a random forest combining all three representations—achieved **0.7675 test ROC-AUC** and **0.3441 average precision** on the scaffold split.

[Explore the classification notebook](src/classification_final.ipynb) · [Read the report](output/pdf/molecular-network-analysis.pdf) · [Browse result tables](results/README.md)

![Test average precision for logistic regression and random forest across seven molecular feature sets. The combined representation performs best.](report/4106_Final_Report/jon_test_ap.png)

*Recorded test results. The dashed line marks the test-set positive prevalence, 0.0316. Average precision measures how well a model ranks the relatively rare active molecules; it is not classification accuracy.*

## Project and contributions

This is Jon Lee's portfolio copy of a group project for the Network Analysis course at Washington University in St. Louis. The original work and commit history are credited to **Max Watchmaker, Ben Broker, and Jon Lee**.

**My contribution — Jon Lee:** integrated the feature datasets with molecule-ID and label checks; implemented logistic regression and random forest experiments; tuned hyperparameters using the validation split; evaluated test performance and paired bootstrap uncertainty; and analyzed individual and grouped permutation importance.

| Contributor | Main responsibilities |
| --- | --- |
| Max Watchmaker | Dataset preparation, basic network features, exploratory analysis, molecular visualizations |
| Ben Broker | Graphlet and orbit counts, frequent subgraph mining with gSpan, enrichment analysis |
| Jon Lee | Feature integration, classification, tuning, evaluation, uncertainty, feature importance |

The portfolio cleanup adds portable paths, bundled feature inputs, setup instructions, reusable feature functions, and validation checks. Reported scores and saved notebook outputs come from the original experiment; the full model search was not rerun as part of that cleanup.

## Approach

Molecules are undirected graphs: atoms are nodes and bonds are edges. We compare seven feature sets, from molecular size alone to the full combined representation.

| Representation | Features | What it captures |
| --- | ---: | --- |
| Basic network features | 14 | Size, degree distribution, density, clustering, cycles, connectivity, shortest paths |
| Graphlets | 8 | Counts of connected, induced three- and four-node patterns |
| Frequent labeled subgraphs | 1,584 | Presence of recurring 3–7-node structures with atom and bond labels |
| All features | 1,606 | Global topology, local structure, and chemical labels together |

We preserve the official OGB scaffold split, fit scaling on training data, and select hyperparameters by validation ROC-AUC. Logistic regression provides a linear baseline; random forest captures nonlinear relationships. Evaluation includes test ROC-AUC, average precision, 1,000 paired stratified bootstrap resamples, and permutation importance on the validation set.

## Recorded results

These values are rounded to four decimal places and match the [saved classification results](results/recorded_model_results.csv). LR = logistic regression; RF = random forest.

| Feature set | LR ROC-AUC | RF ROC-AUC | LR average precision | RF average precision |
| --- | ---: | ---: | ---: | ---: |
| Nodes only | 0.7180 | 0.7243 | 0.1114 | 0.1247 |
| Nodes and edges | 0.7175 | 0.7282 | 0.1123 | 0.1293 |
| Basic | **0.7396** | 0.7213 | 0.1956 | 0.2067 |
| Graphlets | 0.7267 | 0.7124 | 0.1385 | 0.1513 |
| gSpan | 0.7315 | 0.7302 | 0.1966 | 0.1515 |
| Basic + Graphlets | 0.7312 | 0.7166 | 0.2080 | 0.2035 |
| All features | 0.7345 | **0.7675** | **0.2636** | **0.3441** |

The main finding is that the representations complement one another. For random forest, adding gSpan features to basic features plus graphlets increased test average precision by **0.1406**, with a paired bootstrap 95% interval of **[0.0648, 0.2005]**. The corresponding ROC-AUC difference had an interval containing zero, so evidence for improvement is stronger for average precision. Graphlets alone did not outperform basic network features.

## Run the project

### 1. Set up Python

Use **Python 3.11** and an isolated environment. From the repository root:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ipykernel install --user --name molecular-network-analysis --display-name "Molecular Network Analysis"
```

On Windows, activate with `.venv\Scripts\activate` instead. In VS Code or Jupyter, select the **Molecular Network Analysis** kernel.

### 2. Start with classification

The three required feature tables are included in `results/`, so this notebook does not require downloading OGB or rerunning mining:

```bash
python -m jupyterlab src/classification_final.ipynb
```

Read the saved plots directly on GitHub, or run cells from top to bottom. Full execution includes 224 hyperparameter configurations and 1,000 bootstrap resamples and can take substantial CPU time. Adjust `N_JOBS` if necessary. New tables and figures are written to `results/generated/`, keeping the recorded result tables separate.

### 3. Optional: regenerate molecular features

```bash
python -m pip install -r requirements-extraction.txt
python -m jupyterlab
```

Run these notebooks in order:

| Step | Notebook | Main output |
| --- | --- | --- |
| 1 | [Basic network analysis](src/basic_network_analysis.ipynb) | `results/molhiv_basic_features.csv` |
| 2 | [Graphlets and subgraph mining](src/Graphlet%20Analysis%20and%20Feature%20Extraction.ipynb) | `results/molhiv_top_features.csv`, `results/molhiv_gspan_combined.csv.gz` |
| 3 | [Classification and evaluation](src/classification_final.ipynb) | Tables and plots in `results/generated/` |

The extraction notebooks download the official OGB data into `data/` on first use and may request download confirmation. They overwrite the bundled feature tables when rerun. gSpan mining can be expensive; the raw data and mining intermediates are ignored by Git.

OGB 1.3.6 and gspan-mining 0.2.3 require compatibility handling with newer PyTorch and pandas. The helpers in `src/project_utils.py` scope those adjustments to loading or mining and restore the previous state afterward. Use the official OGB download or a dataset cache you created. `orbit-count` includes native code; a platform without a compatible wheel may need a C++ build toolchain.

### 4. Check the project

```bash
python -m unittest discover -s tests -v
python scripts/check_project.py
```

The checks validate known graph structures, notebook syntax and format, input alignment, scaffold split sizes, orbit relationships, and the classification preparation workflow, then run two small fit/predict checks. They do not repeat the full model search. Exact floating-point scores can vary with package versions and platform; this repository does not claim a fully locked recreation of the original training environment.

To rebuild the report with a LaTeX installation:

```bash
python scripts/build_report.py
```

## Repository guide

```text
src/                      Three analysis notebooks and shared Python helpers
results/                  Bundled features and recorded result tables
report/4106_Final_Report/  LaTeX source and report figures
output/pdf/               Compiled project report
scripts/                  Project checks and report build command
tests/                    Checks for feature definitions and compatibility helpers
```

## Limitations and next steps

- **Rare positives:** only 130 test molecules are active. Average precision is useful here, but estimates remain uncertain.
- **Original mining protocol:** the 2,026 candidate subgraphs were mined on the complete dataset, then filtered to 1,584 using training-only support. Equivalence to a separate training-only mining run depends on identical settings and exhaustive enumeration; it was not independently verified. A stronger follow-up would mine training graphs only and match those patterns on held-out graphs.
- **Small molecules:** the original graphlet pipeline excluded 12 inactive training molecules whose largest component had at most four nodes. All classifiers use the same remaining 41,115 molecules for comparability.
- **Representation choices:** graphlets and gSpan use the largest connected component; most basic descriptors use the whole molecular graph. Neither representation captures complete 3D chemistry.
- **Uncertainty scope:** bootstrap intervals resample test molecules with fixed fitted models. They do not account for scaffold clustering, retraining variability, or multiple comparisons.
- **Generalization:** high-dimensional models retain substantial training–validation gaps. Further work could test additional molecular benchmarks, train-only mining, and graph neural network baselines.

This is an educational benchmark study of molecular activity labels, not evidence of clinical efficacy.

## Data and acknowledgments

The dataset is [OGB's ogbg-molhiv](https://ogb.stanford.edu/docs/graphprop/), derived from MoleculeNet. See the dataset documentation for provenance and terms. Feature tables preserve OGB molecule IDs and official scaffold assignments.

The project uses [NetworkX](https://networkx.org/), [scikit-learn](https://scikit-learn.org/), [PyTorch Geometric](https://pytorch-geometric.readthedocs.io/), [orbit-count / ORCA](https://github.com/BorgwardtLab/orbit-count), and the [gspan-mining implementation](https://github.com/betterenvi/gSpan). Further references are in the report. AI assistance was used for portions of the original compatibility code and visualization suggestions, and for the portfolio cleanup.
