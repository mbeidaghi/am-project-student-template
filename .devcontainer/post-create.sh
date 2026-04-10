#!/usr/bin/env bash
set -euo pipefail

python -m pip install --upgrade pip
python -m pip install numpy pandas matplotlib scikit-learn httpx jupyterlab ax-platform gcs-shape

echo
echo "Codespaces environment is ready."
echo "Open notebooks/02_project_bo_workbench.ipynb or notebooks/03_project_ax_workbench.ipynb."
