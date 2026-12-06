"""
Generates a reproducible synthetic symptom-to-condition dataset for HealthTrack AI.
Also exports condition metadata and a master symptom catalog for the API and UI.
"""

import json
import random
from pathlib import Path
import pandas as pd

SEED = 42
SAMPLES_PER_CONDITION = 60

CONDITIONS = {
    "Common Cold": {
        "core": ["runny nose", "sneezing", "sore throat", "nasal congestion"],
        "secondary": ["mild cough", "fatigue", "mild headache", "watery eyes"],
        "description": "A mild viral infection of the upper respiratory tract.",
        "next_step": "Rest, stay hydrated, and use over-the-counter symptom relief. Consult a doctor if symptoms last over 10 days.",
        "urgency": "Low",
    },
    "Seasonal Influenza": {
        "core": ["high fever", "body aches", "chills", "fatigue"],
        "secondary": ["dry cough", "headache", "sore throat", "weakness"],
        "description": "A contagious respiratory illness caused by influenza viruses.",
        "next_step": "Rest, drink plenty of fluids, and contact a healthcare provider early if symptoms are severe.",
        "urgency": "Moderate",
    },
    "Migraine": {
        "core": ["throbbing headache", "sensitivity to light", "nausea"],
        "secondary": ["sensitivity to sound", "blurred vision", "dizziness", "fatigue"],
        "description": "A neurological condition causing intense, often one-sided headaches.",
        "next_step": "Rest in a quiet, dark room and consult a doctor for recurring episodes or preventive options.",
        "urgency": "Moderate",
    },
    "Tension Headache": {
        "core": ["dull headache", "neck stiffness", "scalp tenderness"],
        "secondary": ["shoulder tension", "fatigue", "mild headache", "difficulty concentrating"],
        "description": "The most common headache type, often linked to stress or muscle strain.",
        "next_step": "Try rest, hydration, gentle neck stretches, and stress management.",
        "urgency": "Low",
    },
    "Allergic Rhinitis": {
        "core": ["sneezing", "itchy eyes", "runny nose", "watery eyes"],
        "secondary": ["nasal congestion", "itchy throat", "postnasal drip", "fatigue"],
        "description": "An allergic response to airborne triggers such as pollen or dust mites.",
        "next_step": "Avoid known triggers and consider discussing antihistamines or nasal sprays with a pharmacist or doctor.",
        "urgency": "Low",
    },
    "Acute Sinusitis": {
        "core": ["facial pain", "nasal congestion", "sinus pressure", "thick nasal discharge"],
        "secondary": ["headache", "reduced sense of smell", "postnasal drip", "mild fever"],
        "description": "Inflammation of the sinus cavities, often following a viral cold.",
        "next_step": "Use saline nasal rinses and steam inhalation; see a clinician if facial pain worsens or lasts over 10 days.",
        "urgency": "Low",
    },
    "Strep Throat": {
        "core": ["severe sore throat", "painful swallowing", "fever", "swollen lymph nodes"],
        "secondary": ["headache", "loss of appetite", "fatigue", "nausea"],
        "description": "A bacterial infection of the throat and tonsils.",
        "next_step": "Schedule a prompt medical visit for a rapid strep test, as bacterial infections may require antibiotics.",
        "urgency": "Moderate",
    },
    "Acute Bronchitis": {
        "core": ["persistent cough", "mucus production", "chest discomfort"],
        "secondary": ["fatigue", "mild fever", "shortness of breath", "wheezing"],
        "description": "Inflammation of the bronchial tubes carrying air to the lungs.",
        "next_step": "Rest, hydrate, and avoid smoke. Seek medical care if breathing becomes difficult or fever is high.",
        "urgency": "Moderate",
    },
    "Asthma Flare-Up": {
        "core": ["wheezing", "shortness of breath", "chest tightness", "dry cough"],
        "secondary": ["rapid breathing", "fatigue", "difficulty sleeping"],
        "description": "Narrowing and swelling of the airways that restricts airflow.",
        "next_step": "Follow your asthma action plan and seek prompt medical care if shortness of breath does not improve.",
        "urgency": "Seek Care",
    },
    "Viral Gastroenteritis": {
        "core": ["nausea", "vomiting", "diarrhea", "abdominal cramps"],
        "secondary": ["mild fever", "fatigue", "loss of appetite", "dehydration"],
        "description": "An intestinal infection often referred to as stomach flu.",
        "next_step": "Focus on small, frequent sips of oral rehydration fluids. Seek care if unable to keep fluids down.",
        "urgency": "Moderate",
    },
    "Acid Reflux (GERD)": {
        "core": ["heartburn", "acid regurgitation", "chest burning"],
        "secondary": ["sour taste", "painful swallowing", "dry cough", "bloating"],
        "description": "Stomach acid frequently flowing back into the esophagus.",
        "next_step": "Avoid large late-night meals and trigger foods; consult a doctor if symptoms occur more than twice a week.",
        "urgency": "Low",
    },
    "Urinary Tract Infection": {
        "core": ["burning urination", "frequent urination", "pelvic pain"],
        "secondary": ["cloudy urine", "urgency to urinate", "mild fever", "fatigue"],
        "description": "An infection in any part of the urinary system, most often the bladder.",
        "next_step": "Increase water intake and consult a healthcare provider promptly for a urine test and targeted treatment.",
        "urgency": "Moderate",
    },
    "Iron Deficiency Anemia": {
        "core": ["chronic fatigue", "pale skin", "weakness", "dizziness"],
        "secondary": ["shortness of breath", "cold hands and feet", "headache", "difficulty concentrating"],
        "description": "A condition where low iron levels reduce oxygen delivery in the blood.",
        "next_step": "Request a routine blood test (CBC and ferritin) from your doctor before starting supplements.",
        "urgency": "Moderate",
    },
    "Dehydration": {
        "core": ["excessive thirst", "dry mouth", "dark urine", "dizziness"],
        "secondary": ["fatigue", "headache", "weakness", "reduced urination"],
        "description": "Occurs when the body loses more fluids than it takes in.",
        "next_step": "Drink water or electrolyte solutions steadily. Seek urgent care for confusion or fainting.",
        "urgency": "Moderate",
    },
    "Contact Dermatitis": {
        "core": ["skin rash", "itchy skin", "skin redness"],
        "secondary": ["dry patches", "skin swelling", "burning skin"],
        "description": "Localized skin inflammation triggered by direct contact with an irritant or allergen.",
        "next_step": "Wash the area gently, avoid the suspected trigger, and consult a doctor if the rash spreads or blisters.",
        "urgency": "Low",
    },
}


def generate() -> None:
    rng = random.Random(SEED)
    all_symptoms = sorted(
        {
            s
            for cfg in CONDITIONS.values()
            for s in (cfg["core"] + cfg["secondary"])
        }
    )

    rows = []
    for condition, cfg in CONDITIONS.items():
        core = cfg["core"]
        secondary = cfg["secondary"]

        for _ in range(SAMPLES_PER_CONDITION):
            # Pick 2 to all core symptoms
            k_core = rng.randint(2, len(core))
            chosen = rng.sample(core, k=k_core)

            # Add 0 to 2 secondary symptoms
            k_sec = rng.randint(0, min(2, len(secondary)))
            chosen.extend(rng.sample(secondary, k=k_sec))

            # 15% chance of 1 unrelated noise symptom (mimics real patient input)
            if rng.random() < 0.15:
                noise_pool = [s for s in all_symptoms if s not in chosen]
                chosen.append(rng.choice(noise_pool))

            rng.shuffle(chosen)
            rows.append(
                {
                    "symptoms": ", ".join(chosen),
                    "condition": condition,
                }
            )

    rng.shuffle(rows)

    base_dir = Path(__file__).resolve().parent
    artifacts_dir = base_dir.parent / "app" / "ml" / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    # Save CSV dataset
    dataset_path = base_dir / "dataset.csv"
    pd.DataFrame(rows).to_csv(dataset_path, index=False)

    # Save condition metadata (used by API to enrich prediction cards)
    metadata = {
        name: {
            "description": cfg["description"],
            "next_step": cfg["next_step"],
            "urgency": cfg["urgency"],
            "known_symptoms": sorted(set(cfg["core"] + cfg["secondary"])),
        }
        for name, cfg in CONDITIONS.items()
    }
    (artifacts_dir / "conditions_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )

    # Save master symptom catalog (used by UI autocomplete)
    (artifacts_dir / "symptoms_catalog.json").write_text(
        json.dumps(all_symptoms, indent=2), encoding="utf-8"
    )

    print(f"Generated {len(rows)} rows across {len(CONDITIONS)} conditions -> {dataset_path}")
    print(f"Exported {len(all_symptoms)} unique symptoms and metadata -> {artifacts_dir}")


if __name__ == "__main__":
    generate()