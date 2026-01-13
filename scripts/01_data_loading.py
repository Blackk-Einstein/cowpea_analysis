"""
01_data_loading.py
Load and inspect the cowpea genetic data
"""
import os
import pandas as pd
import numpy as np
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.helpers import save_to_csv

def load_data(filepath="data/Data.csv", verbose=True):
    """
    Load the cowpea genetic data with comprehensive inspection
    
    Parameters:
    -----------
    filepath : str
        Path to the CSV file
    verbose : bool
        Whether to print detailed information
        
    Returns:
    --------
    df : pandas.DataFrame
        Loaded dataframe
    metadata : dict
        Dictionary with data metadata
    """
    if verbose:
        print(f" Current working directory: {os.getcwd()}")
        print(f" Loading data from: {filepath}")
    
    try:
        # Load the data
        df = pd.read_csv(filepath)
        
        if verbose:
            print(f" Data loaded successfully!")
            print(f"   Shape: {df.shape[0]} rows × {df.shape[1]} columns")
        
        # Basic inspection
        if verbose:
            print("\n DATA INSPECTION:")
            print("-" * 40)
            print("\nFirst 5 rows:")
            print(df.head())
            print("\nLast 5 rows:")
            print(df.tail())
            print("\nColumn names:")
            print(df.columns.tolist())
            print("\nData Types:")
            print(df.dtypes)
            print("\nMissing values per column:")
            print(df.isnull().sum())
            print(f"\nTotal missing values: {df.isnull().sum().sum()}")
            print("\nBasic statistics:")
            print(df.describe())
        
        # Create metadata
        metadata = {
            'file_path': filepath,
            'n_samples': df.shape[0],
            'n_features': df.shape[1],
            'sample_id_column': 'Sample ID',
            'binary_columns': [col for col in df.columns if col != 'Sample ID'],
            'missing_values': df.isnull().sum().sum(),
            'data_types': dict(df.dtypes),
            'memory_usage': df.memory_usage(deep=True).sum() / 1024**2  # MB
        }
        
        if verbose:
            print(f"\n Memory usage: {metadata['memory_usage']:.2f} MB")
            print(f" Binary markers: {len(metadata['binary_columns'])}")
            print(f" Samples: {metadata['n_samples']}")
        
        return df, metadata
        
    except FileNotFoundError:
        print(f" Error: File not found at {filepath}")
        print("Please check the file path.")
        return None, None
    except Exception as e:
        print(f" Error loading data: {e}")
        return None, None

def validate_data(df, metadata):
    """
    Validate the loaded data
    """
    print("\n DATA VALIDATION:")
    print("-" * 40)
    
    # Check for required columns
    required_cols = ['Sample ID']
    missing_cols = [col for col in required_cols if col not in df.columns]
    
    if missing_cols:
        print(f" Missing required columns: {missing_cols}")
        return False
    
    print(f" Required columns present")
    
    # Check for binary data (0/1) in marker columns
    binary_cols = metadata['binary_columns']
    non_binary = []
    
    for col in binary_cols:
        unique_vals = df[col].unique()
        valid_vals = set([0, 1])
        if not set(unique_vals).issubset(valid_vals):
            non_binary.append(col)
    
    if non_binary:
        print(f"⚠️ Non-binary values found in: {non_binary[:5]}...")
    else:
        print(f" All marker columns contain binary data (0/1)")
    
    # Check for duplicate samples
    duplicates = df['Sample ID'].duplicated().sum()
    if duplicates > 0:
        print(f"⚠️ Found {duplicates} duplicate Sample IDs")
    else:
        print(f" No duplicate Sample IDs")
    
    return True

if __name__ == "__main__":
    df, metadata = load_data()
    if df is not None:
        validate_data(df, metadata)