# Final Project

### Authors
Max Watchmaker
Jon Lee
Ben Broker

### Data
We use the ogbg-molhiv dataset from the Open Graph Benchmark
(OGB)

Dataset source: https://ogb.stanford.edu/docs/graphprop/

### Codebase
Our repository has three main Jupyter notebooks:

basic_network_analysis.ipynb: Loads and characterizes the molecular dataset, extracts basic network features, compares active and inactive molecules, and generates network visualizations.

Graphlet Analysis and Feature Extraction.ipynb: Extracts 3-node graphlet counts and 4-node orbit counts, identifies frequent molecular subgraphs using gSpan, and examines subgraph enrichment across activity groups.

The repository also contains exported feature datasets, figures, and the project report.

Third-party software: NetworkX, Open Graph Benchmark, PyTorch Geometric, scikit-learn, orbit-count, and gSpan

External code and documentation used include:OGB dataset loading, Orbit-count implementation, gSpan documentation, gSpan implementation example



### Divison of Work (coding)
Indicate here who contributed to which components of the codebase. 

Max Watchmaker: Dataset preparation, basic network feature extraction,
exploratory analysis, and molecular network visualization.

Ben Broker: Graphlet and orbit counting, frequent subgraph mining
using gSpan, subgraph enrichment analysis, and graphlet
feature dataset construction.

Jon Lee: Feature integration, classification model implementation,
hyperparameter tuning, predictive performance evaluation,
and feature importance analysis.




