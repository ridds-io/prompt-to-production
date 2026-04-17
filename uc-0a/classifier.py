"""
UC-0A — Complaint Classifier
Guided by agents.md enforcement rules and skills.md specifications.
"""
import argparse
import csv
import re

# Schema enforcement
ALLOWED_CATEGORIES = {
    "Pothole", "Flooding", "Streetlight", "Waste", "Noise", 
    "Road Damage", "Heritage Damage", "Heat Hazard", "Drain Blockage", "Other"
}
ALLOWED_PRIORITIES = {"Urgent", "Standard", "Low"}
SEVERITY_KEYWORDS = {"injury", "child", "school", "hospital", "ambulance", "fire", "hazard", "fell", "collapse"}


def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row per agents.md enforcement rules.
    
    Args:
        row: dict with at least a 'description' field (string)
    
    Returns:
        dict with keys: category, priority, reason, flag
    
    Enforcement:
    - Category must be exactly one of the 10 allowed values
    - Priority is 'Urgent' if severity keywords present, else Standard/Low
    - Reason must cite specific words from description (one sentence)
    - Flag is 'NEEDS_REVIEW' if category cannot be determined, else blank
    """
    description = row.get("description", "").strip()
    
    if not description:
        return {
            "category": "Other",
            "priority": "Standard",
            "reason": "No description provided.",
            "flag": "NEEDS_REVIEW"
        }
    
    description_lower = description.lower()
    
    # Determine category by keyword matching
    category = categorize_complaint(description_lower)
    
    # Determine priority: check for severity keywords (case-insensitive)
    priority = "Urgent" if any(keyword in description_lower for keyword in SEVERITY_KEYWORDS) else "Standard"
    
    # Generate reason: cite specific words from description
    reason = generate_reason(description, category)
    
    # Set flag if category is ambiguous (Other)
    flag = "NEEDS_REVIEW" if category == "Other" else ""
    
    return {
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag
    }


def categorize_complaint(description_lower: str) -> str:
    """
    Map complaint description to exactly one allowed category.
    Returns the category name or 'Other' if ambiguous.
    """
    category_keywords = {
        "Pothole": ["pothole", "hole", "pit", "pavement"],
        "Flooding": ["flood", "water", "waterlog", "submerged"],
        "Streetlight": ["light", "streetlight", "lamp", "brightness", "dark", "lighting"],
        "Waste": ["waste", "garbage", "trash", "litter", "dump"],
        "Noise": ["noise", "loud", "sound", "honking", "horn", "music"],
        "Road Damage": ["road damage", "cracked", "crack", "broken road", "asphalt"],
        "Heritage Damage": ["heritage", "monument", "historical", "ancient", "temple", "church"],
        "Heat Hazard": ["heat", "hot", "temperature", "extreme heat"],
        "Drain Blockage": ["drain", "blocked", "clog", "blockage", "sewage"],
    }
    
    # Match against category keywords
    for category, keywords in category_keywords.items():
        if any(keyword in description_lower for keyword in keywords):
            return category
    
    return "Other"


def generate_reason(description: str, category: str) -> str:
    """
    Generate a one-sentence reason citing specific words from description.
    """
    # Extract first sentence or truncate to keep it concise
    sentences = description.split(".")
    first_sentence = sentences[0].strip()
    
    if len(first_sentence) > 150:
        first_sentence = first_sentence[:147] + "..."
    
    return f"Classified as {category}: {first_sentence}"


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    
    Per skills.md:
    - Read input CSV with complaint data
    - Apply classify_complaint to each row
    - Write output CSV with original columns plus category, priority, reason, flag
    - Handle missing files, malformed rows, missing description field
    - Report count of skipped rows
    """
    skipped_rows = 0
    processed_rows = 0
    
    try:
        # Read input CSV
        with open(input_path, mode='r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            
            if reader.fieldnames is None:
                raise ValueError(f"Input file {input_path} is empty or malformed")
            
            rows_data = []
            for row_num, row in enumerate(reader, start=2):  # Start at 2 (header is row 1)
                try:
                    if not row.get("description"):
                        print(f"Warning: Row {row_num} lacks description field; setting to Other with NEEDS_REVIEW")
                        row["category"] = "Other"
                        row["priority"] = "Standard"
                        row["reason"] = "No description provided."
                        row["flag"] = "NEEDS_REVIEW"
                        skipped_rows += 1
                    else:
                        classified = classify_complaint(row)
                        row.update(classified)
                        processed_rows += 1
                    rows_data.append(row)
                except Exception as e:
                    print(f"Warning: Skipping row {row_num} due to error: {e}")
                    skipped_rows += 1
                    continue
        
        # Write output CSV with original columns plus classification results
        if rows_data:
            output_fieldnames = list(rows_data[0].keys())
            with open(output_path, mode='w', encoding='utf-8', newline='') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=output_fieldnames)
                writer.writeheader()
                writer.writerows(rows_data)
        
        print(f"Processed: {processed_rows} rows | Skipped: {skipped_rows} rows")
    
    except FileNotFoundError:
        raise FileNotFoundError(f"Input file not found: {input_path}")
    except csv.Error as e:
        raise ValueError(f"CSV parsing error in {input_path}: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
