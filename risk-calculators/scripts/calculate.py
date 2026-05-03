#!/usr/bin/env python3
"""
Clinical risk calculator script.
Usage: python3 calculate.py <calculator> '<json_variables>'

Calculators: chadsvasc, hasbled, heart

Examples:
  python3 calculate.py chadsvasc '{"chf": true, "hypertension": true, "age": 72, "diabetes": true, "stroke_tia": true, "vascular_disease": false, "sex": "female"}'
  python3 calculate.py hasbled '{"hypertension_uncontrolled": true, "abnormal_renal": false, "abnormal_liver": false, "stroke_history": false, "bleeding_history": false, "labile_inr": false, "age": 68, "drugs": true, "alcohol": true}'
  python3 calculate.py heart '{"history": 2, "ecg": 2, "age": 58, "risk_factors": 2, "troponin": 1}'
"""

import sys
import json


def calc_chadsvasc(v: dict) -> dict:
    age = v["age"]
    sex = v["sex"].lower()

    criteria = []

    def add(name, present, points):
        criteria.append({"criterion": name, "present": present, "points": points if present else 0})

    add("Congestive heart failure (or LVEF ≤40%)", v["chf"], 1)
    add("Hypertension", v["hypertension"], 1)

    age_75 = age >= 75
    add("Age ≥ 75 years", age_75, 2)

    add("Diabetes mellitus", v["diabetes"], 1)
    add("Stroke / TIA / thromboembolism history", v["stroke_tia"], 2)
    add("Vascular disease (prior MI, PAD, or aortic plaque)", v["vascular_disease"], 1)

    age_65_74 = 65 <= age <= 74
    add("Age 65–74 years", age_65_74, 1)

    female = sex == "female"
    add("Sex category: female", female, 1)

    score = sum(c["points"] for c in criteria)

    # Risk table
    risk_table = {0: "0%", 1: "~1.3%", 2: "~2.2%", 3: "~3.2%", 4: "~4.0%",
                  5: "~6.7%", 6: "~9.8%", 7: "~9.6%", 8: "~12.5%", 9: "~15.2%"}
    annual_stroke_risk = risk_table.get(score, ">15%")

    # Risk category
    if sex == "male":
        if score == 0:
            risk_category = "Low"
            recommendation = "No antithrombotic therapy recommended."
        elif score == 1:
            risk_category = "Low-Moderate"
            recommendation = "Oral anticoagulation may be considered."
        else:
            risk_category = "High"
            recommendation = "Oral anticoagulation strongly recommended. Prefer a DOAC over warfarin for non-valvular AFib."
    else:  # female
        if score <= 1:
            risk_category = "Low"
            recommendation = "No antithrombotic therapy recommended. Female sex alone does not indicate anticoagulation."
        elif score == 2:
            risk_category = "High"
            recommendation = "Oral anticoagulation recommended. Prefer a DOAC over warfarin for non-valvular AFib."
        else:
            risk_category = "High"
            recommendation = "Oral anticoagulation strongly recommended. Prefer a DOAC over warfarin for non-valvular AFib."

    return {
        "calculator": "CHA₂DS₂-VASc Score",
        "score": score,
        "max_score": 9,
        "criteria": criteria,
        "risk_category": risk_category,
        "annual_stroke_risk": annual_stroke_risk,
        "recommendation": recommendation,
    }


def calc_hasbled(v: dict) -> dict:
    age = v["age"]

    criteria = []

    def add(name, present, points=1):
        criteria.append({"criterion": name, "present": present, "points": points if present else 0})

    add("H — Hypertension (uncontrolled SBP >160 mmHg)", v["hypertension_uncontrolled"])
    add("A — Abnormal renal function (dialysis, transplant, or Cr >2.26 mg/dL)", v["abnormal_renal"])
    add("A — Abnormal liver function (cirrhosis, or bilirubin/AST/ALT >2-3× normal)", v["abnormal_liver"])
    add("S — Stroke history", v["stroke_history"])
    add("B — Bleeding history or predisposition", v["bleeding_history"])
    add("L — Labile INR (TTR <60% or unstable)", v["labile_inr"])
    add("E — Elderly (age >65)", age > 65)
    add("D — Drugs (antiplatelet agents or NSAIDs)", v["drugs"])
    add("D — Alcohol (≥8 drinks/week)", v["alcohol"])

    score = sum(c["points"] for c in criteria)

    # Risk table
    risk_table = {
        0: ("Low", "~1.13 bleeds per 100 patient-years"),
        1: ("Low", "~1.02 bleeds per 100 patient-years"),
        2: ("Moderate", "~1.88 bleeds per 100 patient-years"),
        3: ("High", "~3.74 bleeds per 100 patient-years"),
        4: ("High", "~8.70 bleeds per 100 patient-years"),
    }
    risk_category, bleeding_rate = risk_table.get(score, ("Very High", ">12.50 bleeds per 100 patient-years"))

    if score >= 3:
        recommendation = (
            "High bleeding risk. Address modifiable risk factors before or concurrent with anticoagulation: "
            "control BP, discontinue antiplatelet/NSAIDs if possible, reduce alcohol, stabilize INR. "
            "High HAS-BLED does NOT contraindicate anticoagulation — weigh against CHA₂DS₂-VASc stroke risk."
        )
    else:
        recommendation = (
            "Bleeding risk acceptable. Anticoagulation is appropriate if otherwise indicated. "
            "Continue to monitor and address any modifiable risk factors."
        )

    return {
        "calculator": "HAS-BLED Score",
        "score": score,
        "max_score": 9,
        "criteria": criteria,
        "risk_category": risk_category,
        "bleeding_rate": bleeding_rate,
        "recommendation": recommendation,
    }


def calc_heart(v: dict) -> dict:
    age = v["age"]

    history_labels = {0: "Slightly suspicious", 1: "Moderately suspicious", 2: "Highly suspicious"}
    ecg_labels = {0: "Normal", 1: "Non-specific repolarization disturbance", 2: "Significant ST deviation"}
    rf_labels = {0: "No known risk factors", 1: "1–2 risk factors", 2: "≥3 risk factors or known atherosclerotic disease"}
    troponin_labels = {0: "≤ normal limit", 1: "1–3× normal limit", 2: ">3× normal limit"}

    history_score = int(v["history"])
    ecg_score = int(v["ecg"])
    rf_score = int(v["risk_factors"])
    troponin_score = int(v["troponin"])

    if age < 45:
        age_score = 0
        age_label = f"Age {age} (<45)"
    elif age <= 65:
        age_score = 1
        age_label = f"Age {age} (45–65)"
    else:
        age_score = 2
        age_label = f"Age {age} (>65)"

    criteria = [
        {"criterion": "H — History",        "value": history_labels.get(history_score, str(history_score)), "points": history_score},
        {"criterion": "E — ECG",            "value": ecg_labels.get(ecg_score, str(ecg_score)),             "points": ecg_score},
        {"criterion": "A — Age",            "value": age_label,                                              "points": age_score},
        {"criterion": "R — Risk factors",   "value": rf_labels.get(rf_score, str(rf_score)),                "points": rf_score},
        {"criterion": "T — Troponin",       "value": troponin_labels.get(troponin_score, str(troponin_score)), "points": troponin_score},
    ]

    score = history_score + ecg_score + age_score + rf_score + troponin_score

    if score <= 3:
        risk_category = "Low"
        mace_risk = "~1.7%"
        recommendation = "Low MACE risk. Consider early discharge with outpatient follow-up."
    elif score <= 6:
        risk_category = "Moderate"
        mace_risk = "~12%"
        recommendation = "Moderate MACE risk. Admit for observation and further workup (stress testing or coronary angiography)."
    else:
        risk_category = "High"
        mace_risk = "~65%"
        recommendation = "High MACE risk. Early invasive strategy indicated. Admit and obtain urgent cardiology consultation for coronary angiography."

    return {
        "calculator": "HEART Score",
        "score": score,
        "max_score": 10,
        "criteria": criteria,
        "risk_category": risk_category,
        "mace_risk_6_weeks": mace_risk,
        "recommendation": recommendation,
    }


CALCULATORS = {
    "chadsvasc": calc_chadsvasc,
    "hasbled": calc_hasbled,
    "heart": calc_heart,
}

REQUIRED_FIELDS = {
    "chadsvasc": ["chf", "hypertension", "age", "diabetes", "stroke_tia", "vascular_disease", "sex"],
    "hasbled": ["hypertension_uncontrolled", "abnormal_renal", "abnormal_liver", "stroke_history",
                "bleeding_history", "labile_inr", "age", "drugs", "alcohol"],
    "heart": ["history", "ecg", "age", "risk_factors", "troponin"],
}


def main():
    if len(sys.argv) != 3:
        print(json.dumps({"error": f"Usage: calculate.py <calculator> '<json_variables>'\nAvailable: {', '.join(CALCULATORS)}"}))
        sys.exit(1)

    calculator = sys.argv[1].lower().replace("-", "").replace("_", "").replace("2", "2")
    # Normalize aliases
    aliases = {"chadsvasc": "chadsvasc", "cha2ds2vasc": "chadsvasc", "hasbled": "hasbled", "heart": "heart"}
    calculator = aliases.get(calculator, calculator)

    if calculator not in CALCULATORS:
        print(json.dumps({"error": f"Unknown calculator '{sys.argv[1]}'. Available: {', '.join(CALCULATORS)}"}))
        sys.exit(1)

    try:
        variables = json.loads(sys.argv[2])
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON: {e}"}))
        sys.exit(1)

    missing = [f for f in REQUIRED_FIELDS[calculator] if f not in variables]
    if missing:
        print(json.dumps({"error": f"Missing required fields: {', '.join(missing)}"}))
        sys.exit(1)

    result = CALCULATORS[calculator](variables)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
