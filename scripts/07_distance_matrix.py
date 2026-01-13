"""
07_distance_matrix.py
Calculate genetic distance matrices
"""
import pandas as pd
import numpy as np
from scipy.spatial.distance import pdist, squareform
from sklearn.metrics import pairwise_distances
from utils.helpers import save_to_csv, save_to_npy

def calculate_distance_matrices(df):
    """
    Calculate various genetic distance matrices
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Input dataframe
        
    Returns:
    --------
    distance_results : dict
        Dictionary with distance matrices
    """
    print("\n GENETIC DISTANCE ANALYSIS")
    print("-" * 40)
    
    binary_df = df.drop(columns=['Sample ID'])
    sample_ids = df['Sample ID'].tolist()
    
    distance_results = {
        'sample_ids': sample_ids,
        'n_samples': len(sample_ids)
    }
    
    # 1. Jaccard distance (for binary data)
    print("\n Calculating Jaccard distance matrix...")
    jaccard_dist = pairwise_distances(binary_df.values, metric='jaccard')
    jaccard_matrix = pd.DataFrame(jaccard_dist, 
                                  index=sample_ids, 
                                  columns=sample_ids)
    
    distance_results['jaccard'] = {
        'matrix': jaccard_matrix,
        'mean_distance': jaccard_dist.mean(),
        'min_distance': jaccard_dist.min(),
        'max_distance': jaccard_dist.max(),
        'std_distance': jaccard_dist.std()
    }
    
    print(f"  Mean Jaccard distance: {jaccard_dist.mean():.4f}")
    print(f"  Distance range: {jaccard_dist.min():.4f} - {jaccard_dist.max():.4f}")
    
    # 2. Simple matching coefficient (SMC)
    print("\n Calculating Simple Matching Coefficient...")
    smc_dist = pairwise_distances(binary_df.values, metric='hamming')
    smc_matrix = pd.DataFrame(smc_dist, 
                              index=sample_ids, 
                              columns=sample_ids)
    
    distance_results['smc'] = {
        'matrix': smc_matrix,
        'mean_distance': smc_dist.mean(),
        'min_distance': smc_dist.min(),
        'max_distance': smc_dist.max(),
        'std_distance': smc_dist.std()
    }
    
    print(f"  Mean SMC distance: {smc_dist.mean():.4f}")
    
    # 3. Euclidean distance
    print("\n Calculating Euclidean distance matrix...")
    euclidean_dist = pairwise_distances(binary_df.values, metric='euclidean')
    euclidean_matrix = pd.DataFrame(euclidean_dist, 
                                    index=sample_ids, 
                                    columns=sample_ids)
    
    distance_results['euclidean'] = {
        'matrix': euclidean_matrix,
        'mean_distance': euclidean_dist.mean(),
        'min_distance': euclidean_dist.min(),
        'max_distance': euclidean_dist.max(),
        'std_distance': euclidean_dist.std()
    }
    
    print(f"  Mean Euclidean distance: {euclidean_dist.mean():.4f}")
    
    # 4. Calculate similarity matrices (1 - distance)
    print("\n Calculating similarity matrices...")
    
    jaccard_similarity = 1 - jaccard_dist
    smc_similarity = 1 - smc_dist
    
    # Normalize Euclidean to 0-1 range for similarity
    euclidean_max = euclidean_dist.max()
    if euclidean_max > 0:
        euclidean_similarity = 1 - (euclidean_dist / euclidean_max)
    else:
        euclidean_similarity = np.ones_like(euclidean_dist)
    
    distance_results['similarity'] = {
        'jaccard': pd.DataFrame(jaccard_similarity, index=sample_ids, columns=sample_ids),
        'smc': pd.DataFrame(smc_similarity, index=sample_ids, columns=sample_ids),
        'euclidean': pd.DataFrame(euclidean_similarity, index=sample_ids, columns=sample_ids)
    }
    
    # 5. Find most similar and most distant pairs
    print("\n Identifying most similar/distant sample pairs...")
    
    # For Jaccard (most common for binary data)
    np.fill_diagonal(jaccard_dist, np.inf)  # Ignore self-comparisons
    
    min_idx = np.unravel_index(np.argmin(jaccard_dist), jaccard_dist.shape)
    max_idx = np.unravel_index(np.argmax(jaccard_dist), jaccard_dist.shape)
    
    distance_results['extreme_pairs'] = {
        'most_similar': {
            'sample1': sample_ids[min_idx[0]],
            'sample2': sample_ids[min_idx[1]],
            'distance': jaccard_dist[min_idx]
        },
        'most_distant': {
            'sample1': sample_ids[max_idx[0]],
            'sample2': sample_ids[max_idx[1]],
            'distance': jaccard_dist[max_idx]
        }
    }
    
    print(f"  Most similar pair: {sample_ids[min_idx[0]]} & {sample_ids[min_idx[1]]} "
          f"(distance: {jaccard_dist[min_idx]:.4f})")
    print(f"  Most distant pair: {sample_ids[max_idx[0]]} & {sample_ids[max_idx[1]]} "
          f"(distance: {jaccard_dist[max_idx]:.4f})")
    
    # 6. Save matrices
    print("\n Saving distance matrices...")
    
    # Save as CSV
    jaccard_matrix.to_csv('output/matrices/jaccard_distance_matrix.csv')
    smc_matrix.to_csv('output/matrices/smc_distance_matrix.csv')
    euclidean_matrix.to_csv('output/matrices/euclidean_distance_matrix.csv')
    
    # Save similarity matrices
    distance_results['similarity']['jaccard'].to_csv('output/matrices/jaccard_similarity_matrix.csv')
    distance_results['similarity']['smc'].to_csv('output/matrices/smc_similarity_matrix.csv')
    
    # Save as numpy arrays for faster loading
    save_to_npy(jaccard_dist, 'output/matrices/jaccard_distance.npy')
    save_to_npy(smc_dist, 'output/matrices/smc_distance.npy')
    
    # Save summary
    summary_df = pd.DataFrame({
        'Metric': ['Jaccard', 'SMC', 'Euclidean'],
        'Mean_Distance': [jaccard_dist.mean(), smc_dist.mean(), euclidean_dist.mean()],
        'Min_Distance': [jaccard_dist.min(), smc_dist.min(), euclidean_dist.min()],
        'Max_Distance': [jaccard_dist.max(), smc_dist.max(), euclidean_dist.max()],
        'Std_Distance': [jaccard_dist.std(), smc_dist.std(), euclidean_dist.std()]
    })
    
    save_to_csv(summary_df, 'output/tables/distance_metrics_summary.csv')
    
    print(f" Distance matrices saved to output/matrices/")
    
    return distance_results