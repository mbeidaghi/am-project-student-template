# Student Hosted Oracle Quickstart

This document is intended for the **student-facing bundle** only.

## What You Receive

You should receive:

- the main BO project notebook
- the Ax project notebook
- the `notebooks/helpers/` folder
- the custom-code example
- your issued course credentials

You should **not** receive the private backend, model artifacts, or server logs.

## What You Need From The Instructor

Before you can query the oracle, your instructor must provide:

- the hosted API base URL, currently `https://oracle.beidaghi.com`
- your issued `TEAM_ID`
- your issued `API_KEY`

Example identity pairs might look like:

- `student-01-test`
- `student-01-project`

Each of these identities now has a budget of `150`.

## Notebook Setup

Open either:

- `notebooks/02_project_bo_workbench.ipynb`
- `notebooks/03_project_ax_workbench.ipynb`

and edit the configuration cell:

- `TEAM_ID`
- `API_KEY`
- `API_BASE_URL`

Each successful oracle query consumes real course budget for that issued identity.

## Recommended Project Workflow

Use this sequence:

1. begin with your `-test` identity in the simple project notebook
2. confirm your connection and saved local state workflow
3. continue in the simple notebook or move to the Ax notebook if you want a stronger optimizer
4. use warm-starting if you want to carry test-stage observations into the project-stage run
5. switch to your `-project` identity only when you are ready for your real project runs
6. keep notes on why you changed your BO settings between runs
7. export your final selected design when you finish

Typical identity progression:

- testing and orientation:
  - `student-01-test`
- real project work:
  - `student-01-project`

## Local Setup Commands

From the student bundle folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install numpy pandas matplotlib scikit-learn httpx jupyter ax-platform
jupyter lab notebooks/02_project_bo_workbench.ipynb
```

For the Ax notebook:

```bash
jupyter lab notebooks/03_project_ax_workbench.ipynb
```

Students should then:

1. open `notebooks/02_project_bo_workbench.ipynb`
2. set `TEAM_ID` to the issued test or project identity
3. set `API_KEY` to the matching issued secret
4. leave `API_BASE_URL` as `https://oracle.beidaghi.com` unless instructed otherwise
5. run the notebook from the top and resume from saved state when returning

## Resume Behavior

The simple project notebook saves local run state under:

- `notebooks/runs/<RUN_LABEL>/`

The Ax notebook saves under:

- `notebooks/ax_runs/<RUN_LABEL>/<RUN_NAME>/`

Resume from saved local state instead of restarting from scratch when possible.

## Final Deliverable Guidance

By the end of the project, students should be able to identify:

- the BO settings they chose
- the final selected geometry
- the saved query history supporting that decision
- the exported final design file from the notebook workflow

Students should keep the saved notebook run folder because it provides a local record of their BO process.

## Using Your Own Code

If you want to query the oracle from your own Python script or notebook:

- read `docs/student_guides/custom_code_oracle_guide.md`
- inspect `examples/student_query_oracle_example.py`

## Troubleshooting

If the notebook cannot reach the oracle:

- confirm `API_BASE_URL` is `https://oracle.beidaghi.com`
- confirm `TEAM_ID` and `API_KEY` match the same issued identity
- confirm internet access is available
- check whether your budget may be exhausted

If you stop partway through:

- reopen the notebook
- keep the same `TEAM_ID` and `RUN_LABEL`
- resume from the saved local run folder instead of starting over

## Do Not Do These

- Do not share your issued API key
- Do not use another student's identity
- Do not assume test and project credentials have the same budget
