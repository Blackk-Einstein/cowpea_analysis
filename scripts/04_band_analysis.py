"""
04_band_analysis.py
Analyze band patterns and polymorphism
"""
import pandas as pd
import numpy as np
from itertools import combinations
from utils.helpers import save_to_csv

def analyze_band_patterns(df, stats_dict):
    """
    Analyze band patterns and polymorphism
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Input dataframe
    stats_dict : dict
        Statistics from descriptive analysis
        
    Returns:
    --------
    analysis_results : dict
        Dictionary with analysis results
    """
    print("\n BAND PATTERN ANALYSIS")
    print("-" * 40)
    
    binary_df = df.drop(columns=['Sample ID'])
    analysis_results = {}
    
    # 1. Identify unique band patterns
    band_patterns = binary_df.apply(lambda x: ''.join(map(str, x)), axis=1)
    unique_patterns = band_patterns.unique()
    
    analysis_results['unique_patterns'] = {
        'total_patterns': len(band_patterns),
        'unique_patterns': len(unique_patterns),
        'pattern_diversity': len(unique_patterns) / len(band_patterns) * 100
    }
    
    print(f"\n BAND PATTERNS:")
    print(f"  Total patterns: {len(band_patterns)}")
    print(f"  Unique patterns: {len(unique_patterns)}")
    print(f"  Pattern diversity: {analysis_results['unique_patterns']['pattern_diversity']:.1f}%")
    
    # 2. Find most common band patterns
    pattern_counts = band_patterns.value_counts().head(10)
    analysis_results['common_patterns'] = pattern_counts.to_dict()
    
    print(f"\n TOP 5 MOST COMMON PATTERNS:")
    for pattern, count in pattern_counts.head().items():
        print(f"  Pattern: {pattern[:30]}... | Count: {count} | Frequency: {count/len(band_patterns)*100:.1f}%")
    
    # 3. Analyze band sharing between samples
    print(f"\n BAND SHARING ANALYSIS:")
    
    # Calculate band sharing matrix
    n_samples = len(binary_df)
    band_sharing = np.zeros((n_samples, n_samples))
    
    for i in range(n_samples):
        for j in range(n_samples):
            if i != j:
                shared = ((binary_df.iloc[i] == 1) & (binary_df.iloc[j] == 1)).sum()
                total = ((binary_df.iloc[i] == 1) | (binary_df.iloc[j] == 1)).sum()
                band_sharing[i, j] = shared / total if total > 0 else 0
    
    # Calculate average band sharing
    upper_tri = band_sharing[np.triu_indices(n_samples, k=1)]
    analysis_results['band_sharing'] = {
        'mean_sharing': upper_tri.mean(),
        'median_sharing': np.median(upper_tri),
        'min_sharing': upper_tri.min(),
        'max_sharing': upper_tri.max(),
        'std_sharing': upper_tri.std()
    }
    
    print(f"  Mean band sharing: {analysis_results['band_sharing']['mean_sharing']:.3f}")
    print(f"  Range: {analysis_results['band_sharing']['min_sharing']:.3f} - {analysis_results['band_sharing']['max_sharing']:.3f}")
    
    # 4. Identify diagnostic bands (present in only one sample)
    diagnostic_bands = {}
    for col in binary_df.columns:
        if binary_df[col].sum() == 1:
            sample_idx = binary_df[binary_df[col] == 1].index[0]
            sample_id = df.iloc[sample_idx]['Sample ID']
            diagnostic_bands[col] = sample_id
    
    analysis_results['diagnostic_bands'] = {
        'count': len(diagnostic_bands),
        'bands': diagnostic_bands
    }
    
    print(f"\n DIAGNOSTIC BANDS (unique to one sample):")
    print(f"  Number of diagnostic bands: {len(diagnostic_bands)}")
    
    if diagnostic_bands:
        print("  Examples (first 5):")
        for band, sample in list(diagnostic_bands.items())[:5]:
            print(f"    {band} → Sample {sample}")
    
    # Save analysis results
    save_to_csv(pd.DataFrame({
        'Pattern': pattern_counts.index,
        'Count': pattern_counts.values,
        'Frequency': pattern_counts.values / len(band_patterns) * 100
    }), 'output/tables/band_patterns.csv')
    
    return analysis_results