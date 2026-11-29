
import os
import json
import random
import string
from datetime import date, timedelta

random.seed(42)

# Output directory
OUT = "Synthetic_PAN_Data"
PAN_DIR = os.path.join(OUT, "pan_cards")

os.makedirs(PAN_DIR, exist_ok=True)

# Names
first_names = [
    "AARAV", "RIYA", "KABIR", "ANANYA", "DEVANSH",
    "ISHITA", "VIVAAN", "MEERA", "ARJUN", "NAINA",
    "REYANSH", "TARA", "ADITYA", "KIARA", "NEIL",
    "SANA", "ROHAN", "MYRA", "YASH", "DIYA",
    "KUNAL", "ADITI", "PARTH", "SIMRAN", "AHAAN",
    "ZOYA", "ISHAN", "AVNI", "DHRUV", "NAVYA"
]

last_names = [
    "MEHTA", "KAPOOR", "MALHOTRA", "VERMA", "RAO",
    "SHARMA", "KHANNA", "BANSAL", "SETHI", "JOSHI",
    "GUPTA", "MENON", "NAIR", "DAS", "CHAWLA",
    "IYER", "GILL", "SHAH", "ARORA", "REDDY",
    "BOSE", "SINHA", "JAIN", "KAUR", "ROY",
    "MALIK", "PILLAI", "DESAI", "OBEROI", "AGARWAL"
]

father_first_names = [
    "RAJESH", "AMIT", "SURESH", "RAMESH", "SANJAY",
    "VIJAY", "MANOJ", "ASHOK", "DEEPAK", "ANIL",
    "SUNIL", "PRAVEEN", "MAHESH", "RAVI", "AJAY",
    "PRADEEP", "VINOD", "MUKESH", "ARVIND", "NARESH"
]

categories = [
    "clean",
    "messy_labels",
    "missing_father_name",
    "missing_dob",
    "invalid_pan_format",
    "hindi_english"
]


# Generate PAN-like number
def generate_pan():
    alphabets = string.ascii_uppercase
    numbers = string.digits

    return (
        ''.join(random.choices(alphabets, k=5)) +
        ''.join(random.choices(numbers, k=4)) +
        random.choice(alphabets)
    )


# Validate PAN format
def validate_pan(pan):
    import re

    if not pan:
        return False

    return bool(re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", pan))


# Generate random DOB between 1970 and 2003
def generate_dob():
    start_date = date(1970, 1, 1)
    end_date = date(2003, 12, 31)

    days = (end_date - start_date).days
    random_days = random.randint(0, days)

    return start_date + timedelta(days=random_days)


records = []
generated_pan_numbers = set()

for i in range(30):

    idx = i + 1
    category = categories[i // 5]

    # Employee name
    first = first_names[i]
    last = last_names[i]

    name = f"{first} {last}"

    # Father's name
    father_first = random.choice(father_first_names)
    father_name = f"{father_first} {last}"

    # Date of birth
    dob = generate_dob()

    # Generate unique PAN
    pan_number = generate_pan()

    while pan_number in generated_pan_numbers:
        pan_number = generate_pan()

    generated_pan_numbers.add(pan_number)

    # Apply category variations
    if category == "missing_father_name":
        father_name_display = None
    else:
        father_name_display = father_name

    if category == "missing_dob":
        dob_display = None
    else:
        dob_display = dob

    if category == "invalid_pan_format":
        # Intentionally generate invalid PAN format
        pan_number = (
            ''.join(random.choices(string.ascii_uppercase, k=4)) +
            ''.join(random.choices(string.digits, k=5)) +
            random.choice(string.ascii_uppercase)
        )

    # Labels
    if category == "messy_labels":
        name_label = "Applicant Name"
        father_label = "Father / Guardian Name"
        dob_label = "Birth Date"
        pan_label = "PAN No."

    elif category == "hindi_english":
        name_label = "नाम / Name"
        father_label = "पिता का नाम / Father's Name"
        dob_label = "जन्म तिथि / Date of Birth"
        pan_label = "पैन नंबर / PAN"

    else:
        name_label = "Name"
        father_label = "Father's Name"
        dob_label = "Date of Birth"
        pan_label = "PAN"

    # Build PAN card text
    lines = [
        "======================================",
        "      INCOME TAX DEPARTMENT",
        "   PERMANENT ACCOUNT NUMBER CARD",
        "======================================",
        f"{name_label}: {name}",
        f"{father_label}: {father_name_display or 'NOT PROVIDED'}",
        f"{dob_label}: {dob_display.strftime('%d/%m/%Y') if dob_display else 'NOT PROVIDED'}",
        f"{pan_label}: {pan_number}",
        "======================================"
    ]
    #print(f"PAN Format Valid: {pan_number}"),
    # Save individual PAN file
    filename = f"pan_{idx:03d}_{category}.txt"

    filepath = os.path.join(PAN_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # Ground truth
    record = {
        "file": filename,
        "type": category,
        "name": name,
        "father_name": father_name_display,
        "date_of_birth": (
            dob_display.isoformat() if dob_display else None
        ),
        "pan_number": pan_number,
        "pan_format_valid": validate_pan(pan_number)
    }

    records.append(record)


# Generate final truth.json
truth = {
    "dataset": "Synthetic PAN Card Dataset",
    "version": "1.0",
    "synthetic_data": True,
    "total_records": len(records),
    "records": records
}

truth_path = os.path.join(OUT, "truth.json")

with open(truth_path, "w", encoding="utf-8") as f:
    json.dump(truth, f, indent=4, ensure_ascii=False)


# Final output
print("======================================")
print("PAN DATASET GENERATED SUCCESSFULLY!")
print("======================================")
print("Total PAN Cards:", len(records))
print("Output Folder:", OUT)
print("PAN Cards Folder:", PAN_DIR)
print("Ground Truth:", truth_path)
print("======================================")
