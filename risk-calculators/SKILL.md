---
name: risk-calculators
description: "Use this skill when a clinician wants to quantify a specific patient's risk using a validated clinical scoring tool — whether or not they name the calculator. Trigger in three situations: (1) a named score is requested (Wells, CHA₂DS₂-VASc, HAS-BLED, HEART Score, TIMI, GRACE, PERC, etc.); (2) a user presents patient-specific clinical details and is seeking risk stratification to guide a decision — e.g., stroke or bleeding risk in AFib, PE pre-test probability, chest pain admission decision, MACE risk; (3) a user asks 'should I anticoagulate?' or 'should I admit?' or 'what's the risk?' with enough patient data to run a score. Do NOT trigger for: general anticoagulation indications without a specific patient, guideline summaries, INR or medication management, drug comparisons, patient education, or clinical ethics discussions."
---

# Risk Calculators

This skill guides you through computing validated clinical risk scores accurately and presenting results in a clear, clinically useful format.

## Workflow

### Step 1: Identify the calculator

- If the user names a calculator explicitly, confirm before running: "I'll use the **[Calculator Name]** — does that sound right?"
- If the context implies a calculator (e.g., "stroke risk in my AFib patient"), identify the best fit and confirm: "Based on your description, the **CHA₂DS₂-VASc Score** seems most appropriate. Shall I proceed?"
- If genuinely unclear, ask: "Which risk score would you like to calculate?"

### Step 2: Request all variables at once

Read the calculator definition from the relevant reference file, then ask for all required inputs in a single message. Present them as a numbered list so the user can respond point by point.

**Important:** Never infer biological sex from pronouns or names. For calculators that include sex as a scored variable (e.g., CHA₂DS₂-VASc), always ask explicitly — biological sex at birth is what the scoring criteria refer to, and it may differ from the pronouns used.

Example:
> To calculate the HAS-BLED score, I need the following:
> 1. Hypertension (uncontrolled SBP >160 mmHg)? Yes/No
> 2. Abnormal renal function (dialysis, transplant, or creatinine >2.26 mg/dL)? Yes/No
> ...

### Step 3: Handle missing or unclear data

- If any input is ambiguous, ask for clarification before computing.
- If the user confirms that required data is unavailable, do NOT compute the score. Respond:
  > "I'm unable to calculate the [Score] without [missing variable(s)]. Please provide this information when available."

### Step 4: Compute the score using the calculator script

**Always use the script** — do not do arithmetic yourself. Run:

```bash
python3 <skill_dir>/scripts/calculate.py <calculator> '<json_variables>'
```

Where `<calculator>` is one of: `chadsvasc`, `hasbled`, `heart`

The JSON variables for each calculator:

**chadsvasc:** `{"chf": bool, "hypertension": bool, "age": int, "diabetes": bool, "stroke_tia": bool, "vascular_disease": bool, "sex": "male"|"female"}`

**hasbled:** `{"hypertension_uncontrolled": bool, "abnormal_renal": bool, "abnormal_liver": bool, "stroke_history": bool, "bleeding_history": bool, "labile_inr": bool, "age": int, "drugs": bool, "alcohol": bool}`

**heart:** `{"history": 0|1|2, "ecg": 0|1|2, "age": int, "risk_factors": 0|1|2, "troponin": 0|1|2}`

The script returns JSON with the score, risk category, criteria breakdown, and recommendation. Use that output to populate the markdown card below.

## Output Format

Always use this exact structure:

```
## [Calculator Name]

| Criterion | Present | Points |
|-----------|---------|--------|
| [criterion] | Yes/No | +X |
| ...        | ...     | ...  |

**Total Score: X / [max]**
**Risk Category: [Low / Moderate / High / Very High]**
**[Risk Metric, e.g., Annual Stroke Risk]: ~X%**

**Clinical Interpretation:**
[1–2 sentences explaining what this score means for this specific patient.]

**Recommendation:**
[Concise, evidence-based clinical recommendation.]
```

## Reference Files

Load the appropriate reference file based on the calculator:

| Domain | Calculators | File |
|--------|-------------|------|
| Cardiology | CHA₂DS₂-VASc, HAS-BLED, HEART Score | `references/cardiology.md` |
