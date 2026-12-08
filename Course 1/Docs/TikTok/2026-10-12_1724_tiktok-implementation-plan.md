# Implementation Plan — Claims and Opinions Classification (TikTok)

| Field | Value |
| --- | --- |
| Date | Monday, October 12, 2026 |
| Time | 17:24 (UTC-3) |
| Project | Claims classification — Google Advanced Data Analytics, TikTok scenario |
| Current milestone | Course 1: understand the data required before analysis |
| Agreed tool | Python (pandas + Jupyter) |
| Nature of the data | Pedagogical dataset. It does not represent TikTok’s actual data. |
| Characters | Fictitious. No name corresponds to a real person. |

---

## 1. Purpose of this plan

This document organizes the full content-classification project and sets up the Course 1 work: build the dataframe, review column types, gather descriptive statistics, organize the data for exploratory analysis, and report progress to the team.

The predictive model is the end result of the program. This stage leaves the data understood, documented, and ready for analysis. Model training comes in a later milestone.

## 2. Problem and expected outcome

TikTok users can report videos and comments that contain claims. Those reports create a volume that moderators cannot review in time.

The data team must build a model that determines whether a video contains a **claim** or an **opinion**. A reliable model reduces the backlog and prioritizes review.

Business outcome:

- Classify user interactions as claim or opinion with reliability.
- Prioritize reports for moderation.
- Give leadership a model, its assumptions, and the main talking points for the presentation.

Course 1 outcome:

- Claims dataframe ready.
- Data type of each column summarized.
- Descriptive statistics calculated.
- Data organized for EDA.
- Course 1 PACE document complete.
- Executive summary with findings and progress.

## 3. Role

The role is a data analyst newly added to the TikTok data team. The work combines technical preparation of the dataset with communication adapted to each audience.

- With the data team: concise, specific messages.
- With operations, finance, and project management: business language, focused on impact, timelines, and visuals.

## 4. Team and how to communicate

### Data team

| Person | Role | What they need from this work |
| --- | --- | --- |
| Willow Jaffey | Data Science Lead | Model goal, model type to evaluate later, talking points for leadership, hypothesis-testing method, assumption checks |
| Rosie Mae Bradshaw | Data Science Manager | Progress on the first assignment, use of Python, alignment with the project proposal |
| Orion Rainier | Data Scientist | Understanding of the dataset, missing data, which variables are useful for EDA, preparation for statistical tests |

### Cross-functional team

| Person | Role | What they need from this work |
| --- | --- | --- |
| Mary Joanna Rodgers | Project Management Officer | Deliverables, milestones, and visuals for executives |
| Margery Adebowale | Finance Lead, Americas | Operational impact in non-technical language when the project requires it |
| Maika Abadi | Operations Lead | How classification helps moderation and prioritization |

## 5. Meeting notes turned into work

Source: email from Rosie Mae Bradshaw, “Your first task: Review meeting notes”.

| Who | Need | When it is addressed | Deliverable |
| --- | --- | --- | --- |
| Mary Joanna Rodgers | Global document of deliverables and milestones | Course 1, PACE framework | This plan + PACE Strategy Document |
| Mary Joanna Rodgers | Visuals for executives | Course 1: summary; EDA courses: charts | Executive summary; later, claim vs. opinion charts |
| Orion Rainier | Understand the data | Course 1 | Dataframe, column dictionary, dtypes |
| Orion Rainier | Inspect missing data | Course 1 | Null count and null pattern by column |
| Orion Rainier | Decide which information is most useful (EDA) | Course 1 organizes; Course 3 goes deeper | Prioritized list of variables for EDA |
| Orion Rainier | Statistical testing | Course 4 | Hypothesis plan; tests are not run now |
| Willow Jaffey | Reliable machine learning model | Courses 5–7 | Outside Course 1 scope |
| Willow Jaffey | Choose the regression model type | Course 5 | Logistic regression as the binary-classification candidate; the choice follows the evidence |
| Willow Jaffey | Talking points for leadership | Course 1 starts them; the capstone closes them | Preliminary executive summary |
| Willow Jaffey | Best hypothesis-testing method | Course 4 | Criterion based on variable type and assumptions |
| Rosie Mae Bradshaw | Use Python | Course 1 | Preparation notebook |
| Rosie Mae Bradshaw | Check assumptions of any regression | Course 5 | Assumption checklist, once a model exists |

Rosie recorded this concern: any regression model developed for this project must have its assumptions checked. That is an acceptance criterion for the modeling stages, and it is not a task for this week.

## 6. PACE framework for the full project

The team proposal classifies tasks with the PACE workflow: Plan, Analyze, Construct, Execute.

### Plan

Questions the Course 1 PACE document must answer:

- Is the problem binary classification (claim vs. opinion) in order to prioritize moderation?
- Who uses the result, and which decision changes?
- Which data are required: claim status, text, verification, account status, and engagement metrics?
- What sits outside Course 1? Model training, the final algorithm choice, and the leadership presentation.
- What is the risk if labels are incomplete, or if engagement metrics are missing on the same set of rows?

Plan actions:

1. Read the project proposal (the “TikTok project proposal” template, or the downloaded attachment if there is no Google account).
2. Complete the Course 1 PACE Strategy Document with questions, details, and actions for each stage.
3. Confirm the scope of the first assignment with Rosie before widening the analysis.

### Analyze

Analyze actions in Course 1:

1. Load the pedagogical dataset into a dataframe.
2. Review dimensions, column names, and `dtypes`.
3. Calculate descriptive statistics.
4. Measure missing values and duplicates.
5. Separate variables for later EDA: target, text, author attributes, and video metrics.
6. Record findings that change the plan (concentrated nulls, unexpected types, columns that add nothing).

Later Analyze work (do not run it yet):

- Course 3: distributions, claim vs. opinion relationships, visuals for executives.
- Course 4: hypothesis tests and the method that fits the variable type.
- Course 5: assumptions of the chosen regression model.

### Construct

This waits until EDA and statistical tests are done:

- Define the target variable `claim_status`.
- Handle nulls with an explicit, documented, justifiable rule.
- Compare a regression model (logistic classification) with tree-based models if later courses require it.
- Validate on a data split that is not used to fit the model.
- Check assumptions before presenting coefficients or variable importance.

### Execute

- Summarize findings for two audiences: the data team and leadership.
- Prepare the talking points Willow needs for the presentation.
- Deliver visuals Mary can use with executives.
- Leave the notebook reproducible: same paths, same steps, conclusions next to the code.

## 7. Course 1 deliverables

These are the five end-of-course assignments, in the order they are completed:

1. **Course 1 PACE Strategy Document**, with questions, details, and actions for each stage.
2. **Answers** to the questions in the project notebook.
3. **Coding prep** in the notebook: imports, data load, and first inspections.
4. **Dtype summary** for each column.
5. **Executive summary** with the findings that matter to the team.

Tasks required before the analysis process, as assigned:

1. Build a dataframe for the TikTok dataset.
2. Examine the data type of each column.
3. Gather descriptive statistics.

## 8. Course 1 implementation

### 8.1 Environment

Create a project working folder, separate from other datasets in the workspace (for example the NYC Taxi CSVs, which are not part of this scenario).

Proposed structure:

```text
TikTok-claims/
  data/                  # tiktok_dataset.csv (pedagogical)
  notebooks/
    course1_claims_prep.ipynb
  docs/
    pace-course1.md
    executive-summary-course1.md
  requirements.txt       # pandas, numpy, jupyter
```

Minimum packages for this stage: `pandas`, `numpy`, `jupyter`. Install modeling libraries when the Construct stage begins.

Check: the notebook opens, `pandas` imports, and the path to the CSV resolves on the local machine.

### 8.2 Inputs

- Project proposal (Coursera template or downloaded attachment).
- Pedagogical claims dataset. The brief states that it was created for teaching.
- Meeting notes already captured in section 5.
- Course 1 PACE Strategy Document template.

If the CSV is not yet in this workspace, the first coding step is to place it in `data/` and record the file name, row count, and column count in the notebook. Keep the real course file. Do not replace it with invented data.

### 8.3 Build the dataframe

Steps in the notebook:

1. Import `pandas` and `numpy`.
2. Load the CSV with `pd.read_csv`, and let pandas infer types on the first read.
3. Store the object as `df` (or the name the course notebook requires).
4. Show `df.head()`, `df.shape`, and `df.columns`.
5. Confirm that each row is one piece of content to classify and that a claim / opinion status column exists.

Done when: the dataframe loads without error, the dimensions are written down, and the first rows read completely.

### 8.4 Examine the type of each column

For each column, record:

| Summary field | What to note |
| --- | --- |
| Name | Exactly as it appears in the file |
| pandas `dtype` | Result of `df.dtypes` |
| Tentative role | Identifier, target, text, categorical attribute, or numeric metric |
| Useful for EDA now? | Yes, later, or identifier only |
| Observation | Nulls, unusual cardinality, a type worth converting |

Supporting commands:

- `df.dtypes`
- `df.info()`
- `df.nunique()` to separate identifiers from categories
- A sample of values for each categorical column (`value_counts`, including nulls)

The dtype summary is a deliverable. It must be readable without opening the notebook: a short table, one sentence per column, and a note when a type does not match the meaning of the variable (for example an identifier read as an integer, or a metric read as text).

Rule for this stage: document the inferred type. Convert types only when the notebook asks for it, or when a type blocks descriptive statistics (dates stored as text, numbers stored as text). Justify every conversion in a cell.

### 8.5 Descriptive statistics

Calculate and keep in the notebook:

- `df.describe()` for numeric columns (count, mean, standard deviation, minimum, quartiles, maximum).
- `df.describe(include="object")` for text and categories (count, unique values, mode, mode frequency).
- Counts of the target variable, if it is already labeled.
- Percent of nulls by column: `df.isna().mean().sort_values(ascending=False)`.
- Duplicate rows: `df.duplicated().sum()`, and, separately, duplicates of the video identifier if one exists.

What to look for, without anticipating figures:

- Engagement metrics on very different scales (views compared with comments). That affects charts and, later, scaling.
- Account-verification categories and author account-status categories.
- Transcription text that is present and usable as a signal, or too heterogeneous for Course 1.
- Rows where claim status and the metrics are missing together. If that pattern appears, report it as a data-quality finding. Leave imputation for a later decision.

### 8.6 Organize the data for EDA

Leave the dataframe in an order that later analysis can follow without rediscovering columns.

Working groups:

1. **Identifiers.** They are not modeled. They keep videos from being duplicated.
2. **Target.** Claim vs. opinion. This is the label the model will predict.
3. **Text.** Transcription or another content field. In Course 1, describe it only (length, nulls, an example). Leave vectorizing for later.
4. **Author or account attributes.** Verification and account status. Candidates for frequency tables.
5. **Video metrics.** Duration, views, likes, shares, downloads, comments. Candidates for comparison between claim and opinion.
6. **Quality.** Columns or rows with nulls, duplicates, or doubtful types. Isolate them in a note. Delete them only after the rule is agreed with Orion.

Concrete actions:

- Order the analysis dataframe columns in that group order.
- Create a data-dictionary table with name, dtype, group, description, and decision (use in EDA / identifier / review).
- Mark the EDA questions the dictionary makes possible. Examples, to confirm once those columns exist:
  - Do videos labeled as claims concentrate more engagement than opinions?
  - Do account status or verification split differently between claims and opinions?
  - Does duration differ between the two classes?
- Keep the reordered dataframe in notebook memory only. Leave the original CSV unchanged.

### 8.7 Findings the summary must be able to support

The Course 1 executive summary reports progress and signals. Model recommendations wait until a model exists. Every sentence must come from a notebook cell.

Summary blocks:

1. **What was done.** Dataframe built, types reviewed, descriptives calculated, data organized for EDA.
2. **What the dataset contains.** Rows, columns, and what each row represents.
3. **Quality.** Where the nulls are, whether duplicates exist, and whether the team must decide something before modeling.
4. **What looks useful.** Variables that already look promising for separating claim and opinion, stated as EDA hypotheses.
5. **What comes next.** EDA, visuals for Mary, a closer look at missing values with Orion, and modeling only after those stages.
6. **Limits of the claim.** Model accuracy, cause and effect, and any presentation of these rows as real TikTok data stay out of this summary.

Format by audience:

- Short version for Rosie, Willow, and Orion: figures, column names, and pending decisions.
- Version for Mary, Margery, and Maika: the backlog problem, what can already be shown, and which milestone comes next. Algorithm names stay out of this version.

### 8.8 Close Course 1

Closing checklist:

- [ ] Project proposal read and reflected in the PACE document.
- [ ] PACE Strategy Document complete across all four stages.
- [ ] Notebook with imports, load, `head`, `shape`, `dtypes`, `info`, `describe`, and nulls.
- [ ] Notebook questions answered next to the code that supports them.
- [ ] Dtype table exported or pasted into the deliverable.
- [ ] Data dictionary with groups for EDA.
- [ ] Executive summary reviewed: one claim, one piece of evidence.
- [ ] Original CSV unchanged.
- [ ] Visible note that the data are pedagogical.

## 9. Roadmap after Course 1

The current assignment ends at section 8. This roadmap gives Mary’s milestones and Willow’s and Orion’s requests a place in the full project.

| Milestone | Guiding course | Work | Output of the stage |
| --- | --- | --- | --- |
| 0. Foundations | Course 1 | Dataframe, dtypes, descriptives, PACE, summary | Data understood and organized |
| 1. Working Python | Course 2 | Reproducible cleaning, helper functions, type control | A notebook someone else can rerun |
| 2. EDA | Course 3 | Distributions, claim vs. opinion comparison, executive charts | Useful variables and visuals for Mary |
| 3. Statistics | Course 4 | Hypothesis-testing method that fits the data; test assumptions | Evidence of differences, with a stated limit on interpretation |
| 4. Regression | Course 5 | Classification model (logistic regression as the starting point), review of the assumptions Rosie requested | An interpretable model and its conditions |
| 5. Machine learning | Course 6 | Compare with tree-based models if performance or assumptions call for it; choose a reliable model | Candidate model and classification metrics |
| 6. Delivery to leadership | Course 7 / capstone | Talking points for Willow, model limits, effect on the backlog | Presentation and final summary |

Decisions this plan deliberately leaves open:

- Impute, drop, or isolate rows with missing data: the team decides after seeing the pattern in Course 1.
- Logistic regression compared with another classifier: the comparison starts when Construct starts, after EDA.
- Classification threshold for moderation: an operations decision (Maika), once error metrics exist.

## 10. Acceptance criteria

Course 1 is closed when:

- A data-team colleague can rerun the notebook and get the same `shape` and the same `dtypes`.
- The dtype table covers every column.
- Descriptives include numeric columns, categorical columns, nulls, and duplicates.
- The dictionary separates identifiers, target, text, attributes, and metrics.
- The executive summary states results only for work that has been done. Model results stay out until a model exists.
- The PACE document ties each request from the meeting to a stage and an owner.

The full project is closed when, in addition:

- A model classifies claim vs. opinion, with metrics reported on data not used for training.
- The assumptions of the chosen model are checked and written down.
- Leadership receives talking points, limits, and visuals, in non-technical language.

## 11. Risks and responses

| Risk | Effect | Response in this plan |
| --- | --- | --- |
| Treating the pedagogical CSV as real TikTok data | Misleading conclusions in the portfolio and in communication | Label every deliverable as a teaching scenario |
| Starting to model in Course 1 | Scope is missed, and EDA and assumptions are skipped | Modeling stays in Construct |
| Deleting nulls before recording the pattern | The signal Orion asked to inspect is lost | Count and describe first; clean later, with a written rule |
| One message style for the whole team | Mary and operations cannot use the result | Two versions of the summary: technical and executive |
| Identifiers used as predictors | The later model is invalid | The identifier group stays out of future modeling |
| Metrics on different scales | Charts and coefficients are hard to read | Note it in the descriptives; scale only at the modeling stage |
| Regression assumptions left unchecked | Willow and Rosie cannot defend the model | Assumption checklist is the gate for Course 5 |

## 12. Immediate work sequence

Order of the next blocks of work. Duration follows the course pace; the order stays fixed.

1. Obtain the proposal and the pedagogical CSV.
2. Draft the Course 1 PACE document with the questions in section 6.
3. Create the notebook and build the dataframe.
4. Complete the dtype table and the data dictionary.
5. Calculate descriptives, nulls, and duplicates.
6. Reorder columns by EDA group and list the exploratory questions.
7. Answer the notebook questions using those outputs.
8. Write the executive summary in a technical version and a version for non-technical stakeholders.
9. Send the progress note to Rosie: what is complete, what still must be decided about missing values, and what the next milestone is (EDA).

## 13. Progress message (draft for Rosie)

Subject: Course 1 — claims dataframe ready for EDA

Rosie,

The dataframe for the pedagogical claims dataset is ready, with the type of each column, the descriptives, and a dictionary that separates identifiers, the claim/opinion label, text, account attributes, and video metrics.

Before cleaning, I need to decide with Orion how to treat the missing-data pattern. It is described in the notebook. Rows have not been imputed or dropped.

Next milestone: EDA and the visuals Mary needs for executives. Modeling follows that review and the statistical tests.

Python remains the language for the project, as you requested.

## 14. Log

| Date | Time | Change |
| --- | --- | --- |
| 2026-10-12 | 17:24 (UTC-3) | Implementation plan created from the Course 1 scenario, the meeting notes, and the end-of-course deliverables. |
| 2026-10-12 | 17:26 (UTC-3) | Full document rewritten in English. |
