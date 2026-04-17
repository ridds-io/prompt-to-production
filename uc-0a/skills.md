# skills.md

skills:

- name: classify_complaint
  description: Classifies a single citizen complaint into category, priority, and reason with proper enforcement of schema rules.
  input: A single complaint record with at least a `description` field (string) containing the citizen's complaint text.
  output: Dictionary with fields `category` (one of the 10 allowed values), `priority` (Urgent/Standard/Low), `reason` (one sentence citing specific words from description), and `flag` (NEEDS_REVIEW or blank).
  error_handling: If the category cannot be determined from the description alone, set category to "Other" and flag to "NEEDS_REVIEW". If severity keywords (injury, child, school, hospital, ambulance, fire, hazard, fell, collapse) are present, force priority to "Urgent". Reject any category value not in the allowed list.

- name: batch_classify
  description: Reads a CSV file of complaints and applies classify_complaint to each row, writing results to an output CSV.
  input: File path to input CSV with columns including `description`; output file path for results.
  output: CSV file at the specified output path with original columns plus `category`, `priority`, `reason`, and `flag` columns.
  error_handling: If input file is missing or malformed, raise an error with the file path. If a row lacks a description field, log a warning and set category to "Other" with flag "NEEDS_REVIEW". Skip rows that cannot be parsed; report the count of skipped rows at completion.
