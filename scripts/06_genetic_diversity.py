"""
06_genetic_diversity.py
Calculate genetic diversity indices and metrics
"""
import pandas as pd
import numpy as np
from scipy import stats
from sklearn.metrics import pairwise_distances
from utils.helpers import save_to_csv, save_to_json

def calculate_genetic_diversity(df, stats_dict):
    """
    Calculate comprehensive genetic diversity metrics
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Input dataframe
    stats_dict : dict
        Statistics dictionary
        
    Returns:
    --------
    diversity_results : dict
        Dictionary with diversity metrics
    """
    print("\n GENETIC DIVERSITY ANALYSIS")
    print("-" * 40)
    
    binary_df = df.drop(columns=['Sample ID'])
    diversity_results = {}
    
    # 1. Calculate Nei's genetic diversity
    print("\n Calculating Nei's genetic diversity...")
    
    # Gene frequency for each marker
    p = binary_df.mean()  # Frequency of '1' (band present)
    q = 1 - p  # Frequency of '0' (band absent)
    
    # Expected heterozygosity (Nei's gene diversity)
    He = 1 - (p**2 + q**2)
    
    diversity_results['nei_diversity'] = {
        'mean_He': He.mean(),
        'median_He': He.median(),
        'min_He': He.min(),
        'max_He': He.max(),
        'std_He': He.std(),
        'total_He': He.sum(),
        'he_per_marker': He.to_dict()
    }
    
    print(f"  Mean expected heterozygosity (He): {He.mean():.4f}")
    print(f"  Range: {He.min():.4f} - {He.max():.4f}")
    print(f"  Total gene diversity: {He.sum():.4f}")
    
    # 2. Calculate Shannon's diversity index
    print("\n Calculating Shannon's diversity index...")
    
    shannon_indices = []
    for idx, row in binary_df.iterrows():
        # Count bands per sample
        band_count = row.sum()
        if band_count > 0:
            # Calculate proportion of each band type
            proportions = row[row == 1].index
            # For simplicity, treat each band equally
            shannon = -sum([(1/band_count) * np.log(1/band_count) for _ in range(int(band_count))])
        else:
            shannon = 0
        shannon_indices.append(shannon)
    
    shannon_series = pd.Series(shannon_indices, index=binary_df.index)
    
    diversity_results['shannon_diversity'] = {
        'mean_shannon': shannon_series.mean(),
        'median_shannon': shannon_series.median(),
        'min_shannon': shannon_series.min(),
        'max_shannon': shannon_series.max(),
        'std_shannon': shannon_series.std(),
        'shannon_per_sample': shannon_series.to_dict()
    }
    
    print(f"  Mean Shannon index: {shannon_series.mean():.4f}")
    print(f"  Range: {shannon_series.min():.4f} - {shannon_series.max():.4f}")
    
    # 3. Calculate Polymorphism Information Content (PIC)
    print("\n Calculating Polymorphism Information Content (PIC)...")
    
    pic_values = 1 - (p**2 + q**2) - 2 * (p**2) * (q**2)
    pic_values = pic_values.clip(lower=0)  # Ensure non-negative
    
    diversity_results['pic'] = {
        'mean_pic': pic_values.mean(),
        'median_pic': pic_values.median(),
        'min_pic': pic_values.min(),
        'max_pic': pic_values.max(),
        'std_pic': pic_values.std(),
        'highly_polymorphic': (pic_values > 0.5).sum(),
        'moderately_polymorphic': ((pic_values > 0.25) & (pic_values <= 0.5)).sum(),
        'low_polymorphic': (pic_values <= 0.25).sum(),
        'pic_per_marker': pic_values.to_dict()
    }
    
    print(f"  Mean PIC: {pic_values.mean():.4f}")
    print(f"  Highly polymorphic markers (PIC > 0.5): {diversity_results['pic']['highly_polymorphic']}")
    print(f"  Moderately polymorphic markers (0.25 < PIC ≤ 0.5): {diversity_results['pic']['moderately_polymorphic']}")
    
    # 4. Calculate Marker Index (MI)
    print("\n Calculating Marker Index...")
    
    mi = pic_values.mean() * binary_df.shape[1]  # Mean PIC × Number of markers
    
    diversity_results['marker_index'] = {
        'marker_index': mi,
        'effective_markers': mi / 0.5  # Assuming PIC of 0.5 for effective markers
    }
    
    print(f"  Marker Index: {mi:.2f}")
    print(f"  Effective number of markers: {diversity_results['marker_index']['effective_markers']:.1f}")
    
    # 5. Calculate Resolving Power (RP)
    print("\n Calculating Resolving Power...")
    
    # RP = Σ Ib where Ib = 1 - (2 × |0.5 - p|)
    ib = 1 - (2 * abs(0.5 - p))
    rp = ib.sum()
    
    diversity_results['resolving_power'] = {
        'total_rp': rp,
        'mean_ib': ib.mean(),
        'ib_per_marker': ib.to_dict()
    }
    
    print(f"  Total Resolving Power: {rp:.2f}")
    print(f"  Mean Ib: {ib.mean():.4f}")
    
    # 6. Summary statistics
    diversity_results['summary'] = {
        'total_markers': binary_df.shape[1],
        'total_samples': binary_df.shape[0],
        'overall_diversity_score': (He.mean() + shannon_series.mean() + pic_values.mean()) / 3,
        'diversity_category': 'High' if pic_values.mean() > 0.5 else 'Moderate' if pic_values.mean() > 0.25 else 'Low'
    }
    
    print("\n" + "="*50)
    print("DIVERSITY SUMMARY")
    print("="*50)
    print(f"Overall Diversity Score: {diversity_results['summary']['overall_diversity_score']:.4f}")
    print(f"Diversity Category: {diversity_results['summary']['diversity_category']}")
    print(f"Mean PIC: {pic_values.mean():.4f}")
    print(f"Mean He: {He.mean():.4f}")
    print(f"Mean Shannon: {shannon_series.mean():.4f}")
    print("="*50)
    
    # Save results
    save_to_csv(pd.DataFrame({
        'Marker': pic_values.index,
        'PIC': pic_values.values,
        'He': He.values,
        'Ib': ib.values
    }), 'output/tables/genetic_diversity_metrics.csv')
    
    save_to_json(diversity_results, 'output/tables/genetic_diversity_results.json')
    
    print(f"\n Diversity metrics saved to output/tables/")
    
    return diversity_results