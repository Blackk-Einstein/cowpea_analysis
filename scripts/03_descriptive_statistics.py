"""
03_descriptive_statistics.py
Calculate comprehensive descriptive statistics
"""
import pandas as pd
import numpy as np
from scipy import stats
from utils.helpers import save_to_csv, save_to_json

def calculate_descriptive_stats(df):
    """
    Calculate comprehensive descriptive statistics
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Input dataframe
        
    Returns:
    --------
    stats_dict : dict
        Dictionary containing all statistics
    """
    print("\n DESCRIPTIVE STATISTICS")
    print("-" * 40)
    
    # Drop non-binary columns (assuming first column is Sample ID)
    binary_df = df.drop(columns=['Sample ID'])
    
    # 1. Band frequency per fragment size (FROM NOTEBOOK)
    band_frequency = binary_df.sum()
    
    # 2. Total bands per sample (band richness) (FROM NOTEBOOK)
    band_richness = binary_df.sum(axis=1)
    
    # 3. Additional statistics
    # Marker statistics
    marker_stats = {
        'mean_frequency': band_frequency.mean(),
        'median_frequency': band_frequency.median(),
        'std_frequency': band_frequency.std(),
        'min_frequency': band_frequency.min(),
        'max_frequency': band_frequency.max(),
        'total_bands': band_frequency.sum(),
        'polymorphic_markers': (band_frequency > 0).sum(),
        'monomorphic_markers': (band_frequency == 0).sum(),
        'percentage_polymorphic': ((band_frequency > 0).sum() / len(band_frequency)) * 100
    }
    
    # Sample statistics
    sample_stats = {
        'mean_richness': band_richness.mean(),
        'median_richness': band_richness.median(),
        'std_richness': band_richness.std(),
        'min_richness': band_richness.min(),
        'max_richness': band_richness.max(),
        'cv_richness': (band_richness.std() / band_richness.mean()) * 100 if band_richness.mean() > 0 else 0,
        'skewness': band_richness.skew(),
        'kurtosis': band_richness.kurtosis()
    }
    
    # Detailed band richness statistics (FROM NOTEBOOK)
    band_richness_stats = band_richness.describe().to_dict()
    
    # Create comprehensive stats dictionary
    stats_dict = {
        'band_frequency': band_frequency.to_dict(),
        'band_richness': band_richness.to_dict(),
        'band_richness_summary': band_richness_stats,
        'marker_statistics': marker_stats,
        'sample_statistics': sample_stats,
        'n_samples': df.shape[0],
        'n_markers': binary_df.shape[1]
    }
    
    # Print summary
    print("\n STATISTICS SUMMARY:")
    print("=" * 40)
    print(f"\nSAMPLES:")
    print(f"  Number of samples: {stats_dict['n_samples']}")
    print(f"  Mean band richness: {sample_stats['mean_richness']:.2f}")
    print(f"  Band richness range: {sample_stats['min_richness']} - {sample_stats['max_richness']}")
    print(f"  Standard deviation: {sample_stats['std_richness']:.2f}")
    
    print(f"\nMARKERS:")
    print(f"  Number of markers: {stats_dict['n_markers']}")
    print(f"  Polymorphic markers: {marker_stats['polymorphic_markers']} ({marker_stats['percentage_polymorphic']:.1f}%)")
    print(f"  Mean band frequency: {marker_stats['mean_frequency']:.2f}")
    print(f"  Frequency range: {marker_stats['min_frequency']} - {marker_stats['max_frequency']}")
    
    print(f"\nBAND RICHNESS DETAILS:")
    for key, value in band_richness_stats.items():
        print(f"  {key}: {value:.2f}")
    
    # Save statistics
    save_to_csv(pd.DataFrame(band_frequency).reset_index().rename(columns={'index': 'Fragment', 0: 'Frequency'}), 
                'output/tables/band_frequency.csv')
    save_to_csv(pd.DataFrame(band_richness).reset_index().rename(columns={'index': 'Sample_Index', 0: 'Richness'}), 
                'output/tables/band_richness.csv')
    save_to_json(stats_dict, 'output/tables/descriptive_statistics.json')
    
    print(f"\n Statistics saved to output/tables/")
    
    return stats_dict