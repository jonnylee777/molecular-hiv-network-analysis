# Feature data and recorded results

These files connect the three notebooks without requiring a fresh subgraph-mining run. Molecule IDs refer to the original `ogbg-molhiv` ordering, starting at zero.

| File | Rows | Contents |
| --- | ---: | --- |
| `molhiv_basic_features.csv` | 41,127 | Fourteen network features, `molecule_id`, binary `label`, and scaffold `split` |
| `molhiv_top_features.csv` | 41,115 | Largest-component size, three-node graphlets, and 15 aggregated ORCA node-orbit counts; ID column is `molecule` |
| `molhiv_gspan_combined.csv.gz` | 41,127 | 2,026 binary subgraph-presence indicators plus `mol_id` and `label`; pandas reads gzip directly |
| `recorded_model_results.csv` | 14 | Original train, validation, and test metrics for two models and seven feature sets |
| `recorded_feature_comparisons.csv` | 48 | Paired bootstrap differences between feature sets |
| `recorded_model_comparisons.csv` | 14 | Paired bootstrap random-forest minus logistic-regression differences |
| `recorded_group_importance.csv` | 6 | Original grouped permutation importance on validation data |

The feature tables were produced during the group project. The basic and graphlet tables were retained from the local project; the full gSpan table was relocated from the original classification input and losslessly compressed for this repository. The classification notebook checks IDs, labels, binary indicators, split counts, and orbit relationships before fitting models.

The `recorded_*.csv` files are exports of the original notebook's saved, rounded output tables. They are not new model runs or full-precision predictions. New notebook runs export separate files under `generated/`, which is ignored by Git.

The graphlet table excludes 12 inactive training molecules with largest components of at most four nodes. Classification uses an inner join so every feature set is evaluated on the same population. gSpan candidates were mined on all molecules; training-only support filtering in the classification notebook reduces the candidate set from 2,026 to 1,584.

To regenerate the feature tables, run the basic-analysis and graphlet notebooks in that order. Regeneration overwrites the bundled features; inspect the resulting Git diff before committing a new experiment. Dataset provenance: [Open Graph Benchmark](https://ogb.stanford.edu/docs/graphprop/).
