# Data Extraction Pipeline

A modular Python pipeline for extracting structured information from unstructured text data in Excel spreadsheets. Designed for scalability and reusability across different domains.

## Features

- **Date Extraction**: Intelligently extract dates from text fields using fuzzy matching and multiple pattern recognition
- **Duration Calculation**: Compute time intervals between extracted date ranges
- **Numerical Value Extraction**: Extract counts, sample sizes, and other numerical metrics
- **Flexible Configuration**: Easily adaptable to different input formats and column names
- **Comprehensive Logging**: Detailed pipeline execution logs with statistics
- **Vectorized Operations**: Efficient pandas-based processing for large datasets

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Basic Usage

```bash
python run_pipeline.py --input data/mydata.xlsx --output results.csv
```

### Advanced Usage

```bash
python run_pipeline.py \
  --input data/mydata.xlsx \
  --output output/results.csv \
  --text-column "description" \
  --sheet "Data" \
  --log pipeline.log
```

## Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--input` | Path to input Excel file | **Required** |
| `--output` | Path to output CSV file | **Required** |
| `--text-column` | Name of column containing text to extract from | `text` |
| `--sheet` | Excel sheet name | `Sheet1` |
| `--log` | Log file output path | `pipeline.log` |

## Pipeline Stages

### Stage 1: Load Data
Reads the Excel file and validates the structure.

### Stage 2: Extract Dates
- Cleans and normalizes text
- Extracts date information using pattern matching
- Flags invalid dates
- Outputs:
  - `date_1`: First extracted date (DD-MM-YYYY format)
  - `date_2`: Second extracted date (if range detected)
  - `invalid_date_1/2`: Flags for invalid dates
  - `text_before_date`: Text preceding the date
  - `connector`: Words connecting multiple dates
  - `text_after_date`: Text following the date

### Stage 3: Calculate Durations
Computes time intervals between date pairs.
- Outputs:
  - `duration_days`: Absolute difference in days
  - `duration_years`: Duration in years (days/365)

### Stage 4: Extract Numerical Values
Extracts sample sizes, counts, and other numeric metrics from text.
- Outputs:
  - `extracted_value`: Numerical value found in text

### Stage 5: Save Output
Exports enriched dataset to CSV with all extracted fields.

## Input Format

Excel file with a text column containing unstructured data:

| id | description | location |
|----|-------------|----------|
| 1 | Study conducted from January 2020 to December 2021 with 150 participants | Boston |
| 2 | Started March 2019 (n=250) | New York |

## Output Format

CSV file with original data plus extracted fields:

| id | description | location | date_1 | date_2 | duration_days | extracted_value |
|----|-------------|----------|--------|--------|---------------|-----------------|
| 1 | Study... | Boston | 01-01-2020 | 31-12-2021 | 730 | 150 |
| 2 | Started... | New York | 01-03-2019 | NaN | NaN | 250 |

## Project Structure

```
data_extraction_pipeline/
├── extraction_pipeline/          # Main pipeline package
│   ├── __init__.py
│   ├── config.py                # Configuration settings
│   └── pipeline.py              # Main pipeline orchestrator
├── extractors/                  # Extraction modules
│   ├── __init__.py
│   ├── date_extractor.py        # Date extraction logic
│   ├── date_duration_calculator.py  # Duration computation
│   └── numerical_extractor.py   # Numerical value extraction
├── data/                        # Input data (gitignored)
├── output/                      # Generated results (gitignored)
├── run_pipeline.py             # Entry point script
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git exclusions
└── README.md                   # This file
```

## Customization

### Adding Custom Extraction Logic

Extend the pipeline by creating new extractor modules in `extractors/`:

```python
# extractors/custom_extractor.py
def extract_custom_field(text):
    """Your custom extraction logic here"""
    return extracted_value

# Add to pipeline.py stage
self.df['custom_field'] = self.df[self.text_column].apply(extract_custom_field)
```

### Modifying Date Extraction Patterns

Edit `extractors/date_extractor.py` to add or modify date patterns:

```python
# Add new pattern to the patterns list in extract_dates()
patterns = [
    # ... existing patterns ...
    r'your_new_pattern_here',
]
```

### Changing Configuration Defaults

Edit `extraction_pipeline/config.py`:

```python
SHEET_NAME = "YourSheetName"  # Default Excel sheet
```

## Performance Notes

- **Vectorized Operations**: Text cleaning uses pandas string methods for speed
- **Parallel Processing**: Date extraction applies row-wise operations efficiently
- **Memory Usage**: Pandas DataFrames are kept in memory; adjust chunk sizes for very large files

## Logging

The pipeline produces detailed logs:
- **Console**: Real-time progress updates
- **File**: Complete execution log with timestamps

Example log entry:
```
2024-03-02 10:15:45,123 - DataExtractionPipeline - INFO - ✓ Loaded 50,000 rows
2024-03-02 10:15:50,456 - DataExtractionPipeline - INFO - ✓ Extracted 45,230 dates (90.5%)
```

## Troubleshooting

### "Input file not found"
```bash
# Ensure file path is correct
python run_pipeline.py --input ./data/myfile.xlsx --output output/result.csv
```

### "Text column not found"
```bash
# Verify column name matches your Excel file exactly (case-sensitive)
python run_pipeline.py --input data/file.xlsx --output result.csv --text-column "actual_column_name"
```

### "Sheet not found"
```bash
# Check Excel sheet name
python run_pipeline.py --input data/file.xlsx --output result.csv --sheet "Sheet2"
```

## Requirements

- Python 3.7+
- pandas >= 1.3.0
- openpyxl >= 3.6.0
- python-dateutil >= 2.8.0
- numpy >= 1.20.0

## License

[Specify your license here]

## Contributing

[Add contribution guidelines if open-source]
