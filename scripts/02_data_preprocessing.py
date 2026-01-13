"""
02_data_preprocessing.py
Preprocess and clean the genetic data
"""
import pandas as pd
import numpy as np
from utils.helpers import save_to_csv

def preprocess_data(df, metadata):
    """
    Clean and preprocess the genetic data
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Input dataframe
    metadata : dict
        Data metadata
        
    Returns:
    --------
    df_clean : pandas.DataFrame
        Cleaned dataframe
    preprocessing_info : dict
        Information about preprocessing steps
    """
    print("\n🧹 DATA PREPROCESSING")
    print("-" * 40)
    
    # Create a copy
    df_clean = df.copy()
    preprocessing_info = {
        'original_shape': df.shape,
        'steps': [],
        'removed_samples': [],
        'removed_markers': []
    }
    
    # Step 1: Handle missing values
    missing_before = df_clean.isnull().sum().sum()
    if missing_before > 0:
        # For genetic data, we might want to remove markers with too many missing values
        # or impute with 0 (assuming absence)
        df_clean = df_clean.fillna(0)
        preprocessing_info['steps'].append('Missing values filled with 0')
        print(f" Filled {missing_before} missing values with 0")
    
    # Step 2: Remove markers with no variation (all 0s or all 1s)
    binary_cols = metadata['binary_columns']
    markers_to_remove = []
    
    for col in binary_cols:
        if col in df_clean.columns:
            unique_vals = df_clean[col].nunique()
            if unique_vals == 1:
                markers_to_remove.append(col)
    
    if markers_to_remove:
        df_clean = df_clean.drop(columns=markers_to_remove)
        preprocessing_info['removed_markers'] = markers_to_remove
        preprocessing_info['steps'].append(f'Removed {len(markers_to_remove)} invariant markers')
        print(f" Removed {len(markers_to_remove)} invariant markers")
    
    # Step 3: Remove samples with too many missing markers
    # Calculate percentage of markers present per sample
    marker_cols = [col for col in df_clean.columns if col != 'Sample ID']
    if marker_cols:
        sample_missing = df_clean[marker_cols].apply(lambda x: (x == 0).sum() / len(marker_cols), axis=1)
        
        # Set threshold (e.g., remove samples with >50% missing)
        threshold = 0.5
        samples_to_remove = sample_missing[sample_missing > threshold].index.tolist()
        
        if samples_to_remove:
            sample_ids = df_clean.loc[samples_to_remove, 'Sample ID'].tolist()
            df_clean = df_clean.drop(index=samples_to_remove)
            preprocessing_info['removed_samples'] = sample_ids
            preprocessing_info['steps'].append(f'Removed {len(samples_to_remove)} samples with >{threshold*100}% missing data')
            print(f" Removed {len(samples_to_remove)} samples with >{threshold*100}% missing data")
    
    # Step 4: Verify binary data
    for col in marker_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].apply(lambda x: 1 if x > 0 else 0)
    
    preprocessing_info['steps'].append('Ensured all marker data is binary (0/1)')
    
    # Update metadata
    preprocessing_info['final_shape'] = df_clean.shape
    preprocessing_info['n_markers_removed'] = len(markers_to_remove)
    preprocessing_info['n_samples_removed'] = len(preprocessing_info['removed_samples'])
    
    print(f"\n Preprocessing Summary:")
    print(f"   Original shape: {preprocessing_info['original_shape']}")
    print(f"   Final shape: {preprocessing_info['final_shape']}")
    print(f"   Markers removed: {preprocessing_info['n_markers_removed']}")
    print(f"   Samples removed: {preprocessing_info['n_samples_removed']}")
    
    # Save cleaned data
    save_to_csv(df_clean, 'output/tables/cleaned_data.csv')
    print(f"\n Saved cleaned data to: output/tables/cleaned_data.csv")
    
    return df_clean, preprocessing_info