# Project Notebook Guide

This guide is the complete step-by-step handbook for the simple project notebook:

- `notebooks/02_project_bo_workbench.ipynb`

Use this notebook when you want a more transparent and educational Bayesian optimization workflow. It is the best place to start, even if you later move to the Ax notebook.

## What This Notebook Does

This notebook lets you:

- connect to the hosted oracle with your issued credentials
- run Bayesian optimization over the approved geometry variables
- compare BO against a random-search baseline
- save your run locally so you can resume it later
- switch from your `-test` key to your `-project` key
- export your final design
- estimate mass and optionally export an STL

This notebook **does use real budget** whenever it successfully queries the oracle.

## What Your Instructor Must Give You

Before starting, you need all of these:

- the student bundle folder
- your test `TEAM_ID`
- your test `API_KEY`
- your project `TEAM_ID`
- your project `API_KEY`
- the hosted API URL:
  - `https://oracle.beidaghi.com`

You will usually receive IDs like:

- `student-07-test`
- `student-07-project`

## Budget Rules

- each successful oracle query consumes budget
- your test budget is separate from your project budget
- your test budget is `150`
- your project budget is `150`
- always start with the `-test` identity
- only switch to `-project` after your notebook workflow is working

## Folder Structure You Will Use

Inside the bundle, the important items are:

- `notebooks/02_project_bo_workbench.ipynb`
- `notebooks/helpers/`
- `docs/`

The notebook will later create local run folders such as:

- `notebooks/runs/student-07-test/`
- `notebooks/runs/student-07-project/`

## Step 1: Open A Terminal In The Bundle Folder

### Mac

Open the Terminal app, then run:

```bash
cd "/path/to/student_distribution"
pwd
ls
```

Replace `"/path/to/student_distribution"` with the actual folder on your machine.

### Windows PowerShell

Open PowerShell, then run:

```powershell
cd "C:\path\to\student_distribution"
Get-Location
dir
```

Replace `"C:\path\to\student_distribution"` with your real path.

## Step 2: Create A Virtual Environment

You only need to do this once per student bundle folder.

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

After activation, your terminal prompt should usually show something like:

```text
(.venv)
```

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Step 4: Install Required Packages

Run these commands while the environment is active.

### Mac

```bash
python -m pip install --upgrade pip
python -m pip install numpy pandas matplotlib scikit-learn httpx jupyter gcs-shape
```

### Windows PowerShell

```powershell
py -m pip install --upgrade pip
py -m pip install numpy pandas matplotlib scikit-learn httpx jupyter gcs-shape
```

Package purpose:

- `numpy`, `pandas`: data handling
- `matplotlib`: plots
- `scikit-learn`: BO surrogate models
- `httpx`: oracle requests
- `jupyter`: notebook runner
- `gcs-shape`: STL export

## Step 5: Start Jupyter

### Mac

```bash
jupyter lab notebooks/02_project_bo_workbench.ipynb
```

If `jupyter` is not recognized:

```bash
python -m jupyter lab notebooks/02_project_bo_workbench.ipynb
```

### Windows PowerShell

```powershell
jupyter lab notebooks/02_project_bo_workbench.ipynb
```

If `jupyter` is not recognized:

```powershell
py -m jupyter lab notebooks/02_project_bo_workbench.ipynb
```

## Step 6: Understand The Notebook Structure

The simple project notebook has these main sections:

1. imports and helper setup
2. team credential and local run configuration
3. BO configuration
4. design-space review
5. initial candidate generation
6. oracle querying
7. BO iteration
8. convergence visualization
9. final design selection
10. final-design export
11. optional STL export

## Step 7: Edit The Credential And Run Configuration Cell

Find the first code cell labeled `# EDIT HERE`.

For your first run, use your **test** credentials.

Example:

```python
TEAM_ID = "student-07-test"
API_KEY = "replace-with-your-issued-test-key"
API_BASE_URL = "https://oracle.beidaghi.com"
RANDOM_SEED = 42
RUN_LABEL = TEAM_ID
WARM_START_FROM_RUN_LABEL = None
```

What each setting means:

- `TEAM_ID`
  - your active oracle identity
- `API_KEY`
  - the secret key paired with that identity
- `API_BASE_URL`
  - the hosted oracle URL
- `RANDOM_SEED`
  - fixed seed for repeatable notebook behavior
- `RUN_LABEL`
  - local folder label where this run is stored
- `WARM_START_FROM_RUN_LABEL`
  - name of an earlier saved run folder to reuse locally

Recommended default:

- keep `RUN_LABEL = TEAM_ID`
- keep `WARM_START_FROM_RUN_LABEL = None` on your very first test run

## Step 8: Edit The BO Settings Cell

Find the second code cell labeled `# EDIT HERE`.

This cell controls the BO behavior.

Typical fields include:

- `N_INITIAL_POINTS`
- `N_BO_ITERATIONS`
- `SURROGATE_CHOICE`
- `ACQUISITION_CHOICE`
- `EXPLORATION_PARAMETER`
- `CANDIDATE_POOL_SIZE`
- `RUN_RANDOM_BASELINE`

What these mean:

- `N_INITIAL_POINTS`
  - number of initial points before the BO loop starts
- `N_BO_ITERATIONS`
  - target total number of BO rounds
- `SURROGATE_CHOICE`
  - model used to guide BO
- `ACQUISITION_CHOICE`
  - rule used to choose the next candidate
- `EXPLORATION_PARAMETER`
  - controls how exploratory the acquisition is
- `CANDIDATE_POOL_SIZE`
  - number of candidate points sampled for ranking
- `RUN_RANDOM_BASELINE`
  - whether to compare BO against random search

Supported surrogate choices:

- `gaussian_process`
- `random_forest`
- `extra_trees`

Supported acquisition choices:

- `ucb`
- `ei`
- `pi`

Recommended first test settings:

```python
N_INITIAL_POINTS = 3
N_BO_ITERATIONS = 1
SURROGATE_CHOICE = "extra_trees"
ACQUISITION_CHOICE = "ucb"
EXPLORATION_PARAMETER = 4.0
CANDIDATE_POOL_SIZE = 250
RUN_RANDOM_BASELINE = False
```

## Step 9: Run The Notebook From The Top

Run the cells in order from top to bottom.

During your first test run, confirm that:

1. the imports succeed
2. the design-space table appears
3. initial candidates are generated
4. oracle requests succeed
5. the BO observation table grows
6. the remaining budget appears
7. the convergence plot appears
8. the final design is saved

## Step 10: Check The Local Saved Files

The notebook saves your work in:

- `notebooks/runs/<RUN_LABEL>/`

Example:

- `notebooks/runs/student-07-test/`

Important files:

- `bo_config.json`
- `initial_candidates.csv`
- `bo_observations.csv`
- `run_summary.json`
- `final_design.csv`
- `final_design.json`
- `final_design.gcs_parameters.json`
- `final_design.stl` if you exported STL

## Step 11: Understand How Manual BO Iteration Works

This notebook is resume-safe. That means:

- it reads your saved BO history
- it checks how many BO rounds are already complete
- it only runs the additional rounds needed to reach `N_BO_ITERATIONS`

This is the safest way to add one BO step at a time:

1. first run with:
   - `N_BO_ITERATIONS = 1`
2. inspect the results
3. change:
   - `N_BO_ITERATIONS = 2`
4. rerun the BO loop section
5. inspect again
6. continue by increasing `N_BO_ITERATIONS` by `1` when you want one more BO round

Important:

- `N_BO_ITERATIONS` means the target total number of BO rounds
- it does **not** mean “run this many more rounds every time”

## Step 12: Resume A Paused Run Safely

If you stop working and come back later:

1. reopen the notebook
2. keep the same `TEAM_ID`
3. keep the same `RUN_LABEL`
4. rerun the setup and state-loading cells
5. confirm the notebook loads your saved files
6. continue from there

Do not create a new `RUN_LABEL` unless you intentionally want a new local run.

## Step 13: Move From Test To Project

Only switch to your project key after the test run works correctly.

Change:

```python
TEAM_ID = "student-07-test"
API_KEY = "your-test-key"
RUN_LABEL = "student-07-test"
WARM_START_FROM_RUN_LABEL = None
```

to:

```python
TEAM_ID = "student-07-project"
API_KEY = "your-project-key"
RUN_LABEL = "student-07-project"
WARM_START_FROM_RUN_LABEL = "student-07-test"
```

This creates a new local project run while reusing your earlier saved test-stage information.

## Step 14: Select The Final Design

Near the end of the notebook, the best observed BO design is shown as the current final candidate.

Review:

- the best objective value
- the geometry values
- your BO settings
- whether recent BO steps are still improving meaningfully

That final design is then exported automatically to:

- `final_design.csv`
- `final_design.json`

## Step 15: Export STL

The notebook includes an optional STL export section after the final design export.

In that cell, you will see:

```python
ESTIMATE_MASS_FROM_GEOMETRY = True
EXPLICIT_MASS_G = None
EXPORT_STL = False
```

What these mean:

- `ESTIMATE_MASS_FROM_GEOMETRY`
  - estimate mass automatically from the design variables
- `EXPLICIT_MASS_G`
  - manual mass override in grams
- `EXPORT_STL`
  - actual STL write switch

Recommended STL settings:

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

Students should normally edit only these notebook settings:

- `TEAM_ID`
- `API_KEY`
- `API_BASE_URL`
- `RANDOM_SEED`
- `RUN_LABEL`
- `WARM_START_FROM_RUN_LABEL`
- `N_INITIAL_POINTS`
- `N_BO_ITERATIONS`
- `SURROGATE_CHOICE`
- `ACQUISITION_CHOICE`
- `EXPLORATION_PARAMETER`
- `CANDIDATE_POOL_SIZE`
- `RUN_RANDOM_BASELINE`
- `ESTIMATE_MASS_FROM_GEOMETRY`
- `EXPLICIT_MASS_G`
- `EXPORT_STL`

Students should **not** edit the helper code unless explicitly doing a custom-code project.

## Common Errors And Fixes

### Error: `jupyter: command not found`

Install Jupyter in the active environment:

### Mac

```bash
source .venv/bin/activate
python -m pip install jupyter
python -m jupyter lab notebooks/02_project_bo_workbench.ipynb
```

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
py -m pip install jupyter
py -m jupyter lab notebooks/02_project_bo_workbench.ipynb
```

### Error: PowerShell refuses to activate `.venv`

Run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Error: `invalid_credentials`

Check:

- your `TEAM_ID`
- your `API_KEY`
- your `API_BASE_URL`

Make sure you copied the exact issued key and did not include extra spaces.

### Error: budget drops unexpectedly

Possible causes:

- you reran a cell that makes new successful oracle queries
- you changed run settings in a way that caused the notebook to continue with more BO rounds

Check:

- `N_BO_ITERATIONS`
- your saved `bo_observations.csv`
- the remaining budget returned by the latest successful call

### Error: warm-start data is not being reused

Check:

- `WARM_START_FROM_RUN_LABEL` points to the correct earlier run
- the earlier run folder really exists under `notebooks/runs/`
- you reran the setup/load-state cells after changing the warm-start setting

### Error: GP warning like:

```text
ConvergenceWarning: ... noise_level is close to the specified lower bound ...
```

This is usually not a failure.

It means the Gaussian Process surrogate thinks the oracle data is nearly noise-free.

If the notebook is still running and generating results, you can usually ignore this warning.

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

Restart the notebook kernel afterward.

### Problem: the STL cell runs but no STL file appears

Check that:

```python
EXPORT_STL = True
```

If it is still `False`, the notebook intentionally skips writing the STL.

### Problem: notebook changes are not showing after a fix

Close the notebook tab and reopen it.

If needed:

- refresh the Jupyter page
- restart the kernel
- rerun the edited cells

## Final Checklist

Before submitting or finishing your work, make sure you have:

- a working saved run folder
- your final design in CSV or JSON form
- your BO settings recorded
- your notes on why you selected that final design
- your `final_design.gcs_parameters.json`
- your STL file if required for fabrication
