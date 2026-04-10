# Ax Project Notebook Guide

This guide is the complete step-by-step handbook for the stronger Ax-based notebook:

- `notebooks/03_project_ax_workbench.ipynb`

Use this notebook when you want a more powerful optimization workflow than the simple BO notebook.

## What This Notebook Does

This notebook lets you:

- connect to the hosted oracle with your issued credentials
- run Ax-based Bayesian optimization
- choose the Ax surrogate strategy
- choose the acquisition function
- warm-start from either the simple notebook or a previous Ax run
- save a reproducible local run folder
- export your best design
- estimate mass and optionally export an STL

## What Your Instructor Must Give You

Before starting, you need:

- the student bundle folder
- your test `TEAM_ID`
- your test `API_KEY`
- your project `TEAM_ID`
- your project `API_KEY`
- the hosted API URL:
  - `https://oracle.beidaghi.com`

Typical IDs look like:

- `student-07-test`
- `student-07-project`

## Budget Rules

- each successful oracle query consumes budget
- your test budget is `150`
- your project budget is `150`
- always start with your `-test` credentials
- switch to `-project` only after your workflow is working
- warm-starting reuses previous observations and helps avoid wasting budget

## Step 1: Open A Terminal In The Bundle Folder

### Mac

```bash
cd "/path/to/student_distribution"
pwd
ls
```

### Windows PowerShell

```powershell
cd "C:\path\to\student_distribution"
Get-Location
dir
```

## Step 2: Create A Virtual Environment

### Mac

```bash
python3 -m venv .venv
```

### Windows PowerShell

```powershell
py -m venv .venv
```

## Step 3: Activate The Virtual Environment

### Mac

```bash
source .venv/bin/activate
```

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Step 4: Install Required Packages

### Mac

```bash
python -m pip install --upgrade pip
python -m pip install numpy pandas matplotlib scikit-learn httpx jupyter ax-platform gcs-shape
```

### Windows PowerShell

```powershell
py -m pip install --upgrade pip
py -m pip install numpy pandas matplotlib scikit-learn httpx jupyter ax-platform gcs-shape
```

Package purpose:

- `numpy`, `pandas`: data tables
- `matplotlib`: plots
- `scikit-learn`: supporting utilities
- `httpx`: oracle requests
- `jupyter`: notebook runner
- `ax-platform`: Ax optimizer
- `gcs-shape`: STL export

## Step 5: Start Jupyter

### Mac

```bash
jupyter lab notebooks/03_project_ax_workbench.ipynb
```

If needed:

```bash
python -m jupyter lab notebooks/03_project_ax_workbench.ipynb
```

### Windows PowerShell

```powershell
jupyter lab notebooks/03_project_ax_workbench.ipynb
```

If needed:

```powershell
py -m jupyter lab notebooks/03_project_ax_workbench.ipynb
```

## Step 6: Understand The Notebook Structure

The Ax notebook has these main sections:

1. imports and helper setup
2. credential and local run configuration
3. Ax optimization settings
4. design-space review
5. Ax optimization run
6. convergence visualization
7. final design export
8. optional STL export

## Step 7: Edit The Credential And Run Cell

Find the first code cell labeled `# EDIT HERE`.

For your first test, use your **test** credentials.

Example:

```python
TEAM_ID = "student-07-test"
API_KEY = "replace-with-your-issued-test-key"
API_BASE_URL = "https://oracle.beidaghi.com"
RANDOM_SEED = 42
RUN_LABEL = TEAM_ID
RUN_NAME = "ax_run_01"
WARM_START_CSV = None
```

What each setting means:

- `TEAM_ID`
  - active oracle identity
- `API_KEY`
  - secret key paired with that identity
- `API_BASE_URL`
  - hosted oracle URL
- `RANDOM_SEED`
  - repeatable Ax initialization seed
- `RUN_LABEL`
  - local student folder label
- `RUN_NAME`
  - name of the specific Ax experiment run
- `WARM_START_CSV`
  - optional earlier observation table to attach before generating new trials

Recommended first test settings:

- `RUN_LABEL = TEAM_ID`
- `RUN_NAME = "ax_run_01"`
- `WARM_START_CSV = None`

## Step 8: Edit The Ax Settings Cell

Find the second code cell labeled `# EDIT HERE`.

Example settings:

```python
AX_SURROGATE_CHOICE = "botorch_modular"
ACQUISITION_CHOICE = "default"
NUM_INITIALIZATION_TRIALS = 12
TOTAL_TRIALS = 60
REQUEST_PROXY_CONFIDENCE = False
TIMEOUT_SECONDS = 30.0
```

What each setting means:

- `AX_SURROGATE_CHOICE`
  - Ax model strategy used after initialization
- `ACQUISITION_CHOICE`
  - rule used to choose the next candidate
- `NUM_INITIALIZATION_TRIALS`
  - initial Sobol random trials before Bayesian optimization
- `TOTAL_TRIALS`
  - total number of trials including warm-start rows
- `REQUEST_PROXY_CONFIDENCE`
  - ask the API for proxy confidence values if available
- `TIMEOUT_SECONDS`
  - max wait time per oracle request

Supported Ax surrogate choices:

- `botorch_modular`
- `saasbo`

Supported acquisition choices:

- `default`
- `qei`
- `qnei`
- `qlognei`
- `qucb`

Recommended first test settings:

```python
AX_SURROGATE_CHOICE = "botorch_modular"
ACQUISITION_CHOICE = "default"
NUM_INITIALIZATION_TRIALS = 12
TOTAL_TRIALS = 20
REQUEST_PROXY_CONFIDENCE = False
TIMEOUT_SECONDS = 30.0
```

For a stronger later run, you may increase:

- `TOTAL_TRIALS`
- or change `ACQUISITION_CHOICE`

## Step 9: Run The Notebook Top To Bottom

During the first test run, verify that:

1. the imports succeed
2. the design-space table appears
3. the output folder path is printed
4. Ax begins generating trials
5. oracle requests succeed
6. `ax_observations.csv` is saved
7. `ax_run_summary.json` is saved
8. the convergence plot appears
9. the best design is exported

## Step 10: Understand The Local Output Folder

The notebook saves results under:

- `notebooks/ax_runs/<RUN_LABEL>/<RUN_NAME>/`

Example:

- `notebooks/ax_runs/student-07-test/ax_run_01/`

Important saved files:

- `ax_observations.csv`
- `ax_run_summary.json`
- `final_design.csv`
- `final_design.json`
- `final_design.gcs_parameters.json`
- `final_design.stl` if exported

## Step 11: Understand Warm Start

Warm start means Ax begins from observations you already collected earlier instead of starting from zero.

You can warm-start from:

- the simple notebook
- a previous Ax run

### Warm Start From The Simple Notebook

Example:

```python
WARM_START_CSV = "notebooks/runs/student-07-test/bo_observations.csv"
```

### Warm Start From A Previous Ax Run

Example:

```python
WARM_START_CSV = "notebooks/ax_runs/student-07-test/ax_run_01/ax_observations.csv"
```

## Step 12: Add More Ax Trials To An Existing Run History

Suppose your first Ax run had:

```python
RUN_NAME = "ax_run_01"
TOTAL_TRIALS = 60
```

and you want 20 more trials.

Create a **new** run folder:

```python
RUN_NAME = "ax_run_02"
WARM_START_CSV = "notebooks/ax_runs/student-07-test/ax_run_01/ax_observations.csv"
TOTAL_TRIALS = 80
```

Why `80`:

- warm-start rows count toward the total
- if the warm-start file has 60 rows, then `TOTAL_TRIALS = 80` adds 20 new queries

## Step 13: Move From Test To Project

Only switch after your test run works correctly.

Example:

```python
TEAM_ID = "student-07-project"
API_KEY = "replace-with-your-issued-project-key"
RUN_LABEL = "student-07-project"
RUN_NAME = "ax_run_01"
WARM_START_CSV = "notebooks/runs/student-07-test/bo_observations.csv"
```

You may also warm-start from a previous Ax test run:

```python
WARM_START_CSV = "notebooks/ax_runs/student-07-test/ax_run_01/ax_observations.csv"
```

## Step 14: Export The Final Design

The best observed Ax design is saved automatically near the end of the notebook.

Expected files:

- `final_design.csv`
- `final_design.json`

These are the files you should keep for downstream fabrication and reporting.

## Step 15: Export STL

The notebook includes an STL export section after the final design export.

In that cell, you will see:

```python
ESTIMATE_MASS_FROM_GEOMETRY = True
EXPLICIT_MASS_G = None
EXPORT_STL = False
```

Recommended settings:

```python
ESTIMATE_MASS_FROM_GEOMETRY = True
EXPLICIT_MASS_G = None
EXPORT_STL = True
```

Then run the cell.

Expected outputs:

- `final_design.gcs_parameters.json`
- `final_design.stl`

## What Students Are Allowed To Edit

Students should normally edit only:

- `TEAM_ID`
- `API_KEY`
- `API_BASE_URL`
- `RANDOM_SEED`
- `RUN_LABEL`
- `RUN_NAME`
- `WARM_START_CSV`
- `AX_SURROGATE_CHOICE`
- `ACQUISITION_CHOICE`
- `NUM_INITIALIZATION_TRIALS`
- `TOTAL_TRIALS`
- `REQUEST_PROXY_CONFIDENCE`
- `TIMEOUT_SECONDS`
- `ESTIMATE_MASS_FROM_GEOMETRY`
- `EXPLICIT_MASS_G`
- `EXPORT_STL`

Students should not edit helper modules unless they are intentionally working in a custom-code workflow.

## Common Errors And Fixes

### Error: `jupyter: command not found`

Install Jupyter in the active environment.

### Mac

```bash
source .venv/bin/activate
python -m pip install jupyter
python -m jupyter lab notebooks/03_project_ax_workbench.ipynb
```

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
py -m pip install jupyter
py -m jupyter lab notebooks/03_project_ax_workbench.ipynb
```

### Error: `ModuleNotFoundError: No module named 'ax...'`

Install Ax:

### Mac

```bash
source .venv/bin/activate
python -m pip install ax-platform
```

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
py -m pip install ax-platform
```

Restart the notebook kernel afterward.

### Error: `NameError: REQUEST_PROXY_CONFIDENCE is not defined`

This can happen if:

- you are using an older saved notebook version
- the notebook tab did not refresh after a fix

Fix:

1. save any work you need
2. close the notebook tab
3. reopen the notebook
4. rerun the Ax settings cell
5. rerun the Ax optimization cell

### Error: warm-start CSV rejected because of missing objective column

Make sure you are pointing to one of these:

- simple notebook:
  - `bo_observations.csv`
- Ax notebook:
  - `ax_observations.csv`

Do not point `WARM_START_CSV` at unrelated CSV files.

### Error: `invalid_credentials`

Check:

- your `TEAM_ID`
- your `API_KEY`
- your `API_BASE_URL`

Make sure you did not copy another student’s key or include extra spaces.

### Error: oracle request times out

Increase:

```python
TIMEOUT_SECONDS = 60.0
```

Then rerun the optimization cell.

### Warning: Ax deprecation warnings about `GenerationStrategy` or `AxClient`

These warnings are informational.

If the notebook is still running and generating trials, you can usually ignore them.

### Error: `ModuleNotFoundError: No module named 'gcs'`

Install the STL package in the same environment used by Jupyter.

### Mac

```bash
source .venv/bin/activate
python -m pip install gcs-shape
```

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
py -m pip install gcs-shape
```

If the notebook kernel still cannot import `gcs`, run this in a notebook cell:

```python
import sys
print(sys.executable)
```

Then install with that exact interpreter:

```python
import sys
!"{sys.executable}" -m pip install gcs-shape
```

Restart the kernel afterward.

### Problem: the STL cell writes JSON but not STL

Check:

```python
EXPORT_STL = True
```

If `EXPORT_STL` is still `False`, the STL is intentionally skipped.

### Problem: the notebook does not show the latest fixes

Close the tab and reopen it.

If needed:

- refresh the Jupyter page
- restart the kernel
- rerun the edited cells

## Final Checklist

Before finishing, make sure you have:

- your saved Ax run folder
- `ax_observations.csv`
- `ax_run_summary.json`
- `final_design.csv`
- `final_design.json`
- your chosen Ax surrogate and acquisition settings recorded
- your `final_design.gcs_parameters.json`
- your STL file if required for fabrication
