"""
Data Extraction Pipeline

A modular pipeline for extracting and processing information from structured data.
Supports extraction of dates, numerical values, and custom analysis.
"""

import logging
from pathlib import Path
from typing import Optional

import pandas as pd
import numpy as np

from .config import SHEET_NAME
from ..extractors.date_extractor import clean_text_for_extraction, apply_date_extraction
from ..extractors.date_duration_calculator import compute_durations
from ..extractors.numerical_extractor import extract_from_multiple_columns


def setup_logging(log_file: str = "pipeline.log") -> logging.Logger:
    """Setup logging for the pipeline."""
    logger = logging.getLogger("DataExtractionPipeline")
    logger.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_format)
    
    # File handler
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    file_handler = logging.FileHandler(log_file, mode='w', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(console_format)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


class DataExtractionPipeline:
    """Orchestrates the complete data extraction pipeline."""
    
    def __init__(
        self, 
        input_excel: str,
        output_csv: str,
        text_column: str = "text",
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize the pipeline.
        
        Args:
            input_excel: Path to input Excel file
            output_csv: Path to output CSV file
            text_column: Name of the column containing text to extract from (default: "text")
            logger: Optional logger instance
        """
        self.input_excel = Path(input_excel)
        self.output_csv = Path(output_csv)
        self.text_column = text_column
        self.logger = logger or logging.getLogger("DataExtractionPipeline")
        self.df = None
    
    def run(self) -> pd.DataFrame:
        """Run the complete pipeline."""
        self.logger.info("=" * 100)
        self.logger.info("STARTING DATA EXTRACTION PIPELINE")
        self.logger.info("=" * 100)
        
        try:
            self._stage_load_data()
            self._stage_extract_dates()
            self._stage_calculate_durations()
            self._stage_extract_numerical_values()
            self._stage_save_output()
            
            self.logger.info("\n" + "=" * 100)
            self.logger.info("✅ PIPELINE EXECUTION COMPLETED SUCCESSFULLY")
            self.logger.info("=" * 100)
            
            return self.df
            
        except Exception as e:
            self.logger.error(f"❌ Pipeline failed: {e}", exc_info=True)
            raise
    
    def _stage_load_data(self) -> None:
        """Stage 1: Load data from Excel file."""
        self.logger.info("\n" + "-" * 100)
        self.logger.info("STAGE 1: LOADING DATA")
        self.logger.info("-" * 100)
        
        if not self.input_excel.exists():
            raise FileNotFoundError(f"Input file not found: {self.input_excel}")
        
        try:
            self.logger.info(f"Loading data from: {self.input_excel}")
            self.df = pd.read_excel(self.input_excel, sheet_name=SHEET_NAME)
            self.logger.info(f"✓ Loaded {len(self.df):,} rows")
            self.logger.info(f"✓ Columns: {', '.join(self.df.columns.tolist())}")
            
            if self.text_column not in self.df.columns:
                raise ValueError(f"Text column '{self.text_column}' not found in input file")
            
        except Exception as e:
            self.logger.error(f"Failed to load Excel file: {e}")
            raise
    
    def _stage_extract_dates(self) -> None:
        """Stage 2: Clean text and extract dates."""
        self.logger.info("\n" + "-" * 100)
        self.logger.info("STAGE 2: EXTRACTING DATES")
        self.logger.info("-" * 100)
        
        try:
            self.logger.info("Cleaning text...")
            self.df['clean_text'] = clean_text_for_extraction(self.df[self.text_column])
            
            self.logger.info("Extracting dates...")
            results_df = self.df.apply(apply_date_extraction, axis=1)
            self.df = self.df.join(results_df)
            
            total_rows = len(self.df)
            rows_with_dates = self.df['date_1'].notna().sum()
            rows_with_ranges = self.df['date_2'].notna().sum()
            rows_with_single = (self.df['date_1'].notna() & self.df['date_2'].isna()).sum()
            rows_with_invalid = (self.df['invalid_date_1'] | self.df['invalid_date_2']).sum()
            
            self.logger.info(f"\n✓ Date Extraction Summary:")
            self.logger.info(f"  Total rows: {total_rows:,}")
            self.logger.info(f"  Rows with at least one date: {rows_with_dates:,} ({rows_with_dates/total_rows*100:.1f}%)")
            self.logger.info(f"  Rows with date ranges: {rows_with_ranges:,} ({rows_with_ranges/total_rows*100:.1f}%)")
            self.logger.info(f"  Rows with single dates: {rows_with_single:,} ({rows_with_single/total_rows*100:.1f}%)")
            self.logger.info(f"  Rows with invalid dates: {rows_with_invalid:,} ({rows_with_invalid/total_rows*100:.1f}%)")
            
        except Exception as e:
            self.logger.error(f"Failed during date extraction: {e}")
            raise
    
    def _stage_calculate_durations(self) -> None:
        """Stage 3: Calculate duration between date_1 and date_2."""
        self.logger.info("\n" + "-" * 100)
        self.logger.info("STAGE 3: CALCULATING DURATIONS")
        self.logger.info("-" * 100)
        
        try:
            self.logger.info("Computing durations...")
            self.df = compute_durations(self.df, col1="date_1", col2="date_2")
            
            rows_with_durations = self.df['duration_days'].notna().sum()
            self.logger.info(f"✓ Durations calculated for {rows_with_durations:,} rows")
            
            if rows_with_durations > 0:
                self.logger.info(f"  Min duration: {self.df['duration_days'].min():.0f} days")
                self.logger.info(f"  Max duration: {self.df['duration_days'].max():.0f} days")
                self.logger.info(f"  Mean duration: {self.df['duration_years'].mean():.2f} years")
            
        except Exception as e:
            self.logger.error(f"Failed during duration calculation: {e}")
            raise
    
    def _stage_extract_numerical_values(self) -> None:
        """Stage 4: Extract numerical values (sample sizes, counts, etc.)."""
        self.logger.info("\n" + "-" * 100)
        self.logger.info("STAGE 4: EXTRACTING NUMERICAL VALUES")
        self.logger.info("-" * 100)
        
        try:
            self.logger.info("Extracting numerical values...")
            
            # Apply to each row - adapt based on your column names
            self.df['extracted_value'] = self.df.apply(
                lambda row: extract_from_multiple_columns(
                    row.get(self.text_column),
                    row.get('clean_text')
                ),
                axis=1
            )
            
            rows_with_values = self.df['extracted_value'].notna().sum()
            self.logger.info(f"✓ Values extracted for {rows_with_values:,} rows ({rows_with_values/len(self.df)*100:.1f}%)")
            
            if rows_with_values > 0:
                self.logger.info(f"  Min: {self.df['extracted_value'].min():.0f}, Max: {self.df['extracted_value'].max():.0f}, Mean: {self.df['extracted_value'].mean():.1f}")
            
        except Exception as e:
            self.logger.error(f"Failed during numerical extraction: {e}")
            raise
    
    def _stage_save_output(self) -> None:
        """Stage 5: Save final processed data."""
        self.logger.info("\n" + "-" * 100)
        self.logger.info("STAGE 5: SAVING FINAL OUTPUT")
        self.logger.info("-" * 100)
        
        try:
            self.output_csv.parent.mkdir(parents=True, exist_ok=True)
            
            # Escape Excel formulas in text columns
            text_columns = ['clean_text', 'text_before_date', 'connector', 'text_after_date']
            for col in text_columns:
                if col in self.df.columns:
                    self.df[col] = self.df[col].apply(
                        lambda s: ("'" + s) if isinstance(s, str) and s.startswith('=') else s
                    )
            
            self.logger.info(f"Saving output to: {self.output_csv}")
            self.df.to_csv(self.output_csv, index=False)
            
            self.logger.info(f"✓ Final output saved")
            self.logger.info(f"  Rows: {len(self.df):,}, Columns: {len(self.df.columns)}")
            self.logger.info(f"  File size: {self.output_csv.stat().st_size / (1024*1024):.2f} MB")
            
        except Exception as e:
            self.logger.error(f"Failed during output saving: {e}")
            raise
