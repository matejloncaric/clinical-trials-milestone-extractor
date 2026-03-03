#!/usr/bin/env python
"""Main entry point for the data extraction pipeline."""

import argparse
import sys
from pathlib import Path

from extraction_pipeline import DataExtractionPipeline, setup_logging


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Data Extraction Pipeline - Extract dates, values, and metadata from structured data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_pipeline.py --input data/input.xlsx --output output/results.csv
  python run_pipeline.py --input data/mydata.xlsx --output results.csv --text-column "description"
  python run_pipeline.py --input data/file.xlsx --output results.csv --sheet "Data Source"
        """
    )
    
    parser.add_argument(
        '--input',
        required=True,
        help='Input Excel file path'
    )
    
    parser.add_argument(
        '--output',
        required=True,
        help='Output CSV file path'
    )
    
    parser.add_argument(
        '--log',
        default='pipeline.log',
        help='Log file (default: pipeline.log)'
    )
    
    parser.add_argument(
        '--text-column',
        default='text',
        help='Name of the text column to extract from (default: text)'
    )
    
    parser.add_argument(
        '--sheet',
        default='Sheet1',
        help='Sheet name in Excel file (default: Sheet1)'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging(args.log)
    
    # Create pipeline
    try:
        pipeline = DataExtractionPipeline(
            input_excel=args.input,
            output_csv=args.output,
            text_column=args.text_column,
            logger=logger
        )
        
        # Run pipeline
        result_df = pipeline.run()
        
        print("\n✅ Pipeline completed successfully!")
        print(f"📊 Output saved to: {args.output}")
        print(f"📝 Log saved to: {args.log}")
        
        return 0
        
    except FileNotFoundError as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"❌ Pipeline failed: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
