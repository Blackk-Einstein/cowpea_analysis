"""
08_cluster_analysis.py
Perform cluster analysis on genetic data
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
from scipy.spatial.distance import squareform
from sklearn.decomposition import PCA
from sklearn.manifold import MDS
from sklearn.cluster import KMeans, DBSCAN
from utils.helpers import save_to_csv, save_to_json

def perform_cluster_analysis(df, distance_results):
    """
    Perform comprehensive cluster analysis
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Input dataframe
    distance_results : dict
        Distance matrices results
        
    Returns:
    --------
    cluster_results : dict
        Dictionary with clustering results
    """
    print("\n CLUSTER ANALYSIS")
    print("-" * 40)
    
    binary_df = df.drop(columns=['Sample ID'])
    sample_ids = df['Sample ID'].tolist()
    
    cluster_results = {
        'sample_ids': sample_ids,
        'n_clusters_found': None
    }
    
    # Use Jaccard distance matrix
    jaccard_dist = distance_results['jaccard']['matrix'].values
    
    # 1. Hierarchical clustering
    print("\n🌿 Performing hierarchical clustering...")
    
    # Create linkage matrix
    Z = linkage(squareform(jaccard_dist), method='average')
    
    # Determine optimal number of clusters using different methods
    print("  Determining optimal number of clusters...")
    
    # Method 1: Using inconsistency method
    last_merges = Z[-10:, 2]
    last_rev = last_merges[::-1]
    idxs = np.arange(1, len(last_rev) + 1)
    
    # Calculate acceleration (second derivative)
    acceleration = np.diff(last_rev, 2)
    if len(acceleration) > 0:
        optimal_k_hier = acceleration.argmax() + 2
    else:
        optimal_k_hier = 3  # Default
    
    print(f"  Suggested clusters (hierarchical): {optimal_k_hier}")
    
    # Cut dendrogram
    clusters_hier = fcluster(Z, optimal_k_hier, criterion='maxclust')
    
    cluster_results['hierarchical'] = {
        'linkage_matrix': Z,
        'optimal_k': optimal_k_hier,
        'cluster_labels': clusters_hier.tolist(),
        'cluster_assignments': dict(zip(sample_ids, clusters_hier))
    }
    
    # 2. K-means clustering
    print("\n Performing K-means clustering...")
    
    # Determine optimal k using elbow method
    inertias = []
    K_range = range(2, min(10, len(sample_ids)))
    
    for k in K_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(binary_df.values)
        inertias.append(kmeans.inertia_)
    
    # Find elbow point
    diffs = np.diff(inertias)
    diff_ratios = diffs[1:] / diffs[:-1]
    if len(diff_ratios) > 0:
        optimal_k_kmeans = np.argmin(diff_ratios) + 3  # +3 because we start from k=2
    else:
        optimal_k_kmeans = 3
    
    # Perform K-means with optimal k
    kmeans = KMeans(n_clusters=optimal_k_kmeans, random_state=42, n_init=10)
    kmeans_labels = kmeans.fit_predict(binary_df.values)
    
    cluster_results['kmeans'] = {
        'optimal_k': optimal_k_kmeans,
        'inertia': kmeans.inertia_,
        'cluster_centers': kmeans.cluster_centers_.tolist(),
        'cluster_labels': kmeans_labels.tolist(),
        'cluster_assignments': dict(zip(sample_ids, kmeans_labels.tolist()))
    }
    
    print(f"  Optimal K (elbow method): {optimal_k_kmeans}")
    print(f"  K-means inertia: {kmeans.inertia_:.2f}")
    
    # 3. Dimensionality Reduction for visualization
    print("\n Performing dimensionality reduction...")
    
    # PCA
    pca = PCA(n_components=2)
    pca_result = pca.fit_transform(binary_df.values)
    
    # MDS
    mds = MDS(n_components=2, dissimilarity='precomputed', random_state=42)
    mds_result = mds.fit_transform(jaccard_dist)
    
    cluster_results['dimensionality_reduction'] = {
        'pca': {
            'components': pca_result.tolist(),
            'explained_variance': pca.explained_variance_ratio_.tolist(),
            'total_variance': pca.explained_variance_ratio_.sum()
        },
        'mds': {
            'components': mds_result.tolist(),
            'stress': mds.stress_
        }
    }
    
    print(f"  PCA explained variance: {pca.explained_variance_ratio_.sum()*100:.1f}%")
    print(f"  MDS stress: {mds.stress_:.4f}")
    
    # 4. Consensus clustering (combine hierarchical and k-means)
    print("\n Creating consensus clustering...")
    
    # Create consensus matrix
    consensus_matrix = np.zeros((len(sample_ids), len(sample_ids)))
    
    # Compare cluster assignments
    for i in range(len(sample_ids)):
        for j in range(len(sample_ids)):
            if i != j:
                # Check if samples are in same cluster in both methods
                same_hier = clusters_hier[i] == clusters_hier[j]
                same_kmeans = kmeans_labels[i] == kmeans_labels[j]
                
                # Consensus: average of agreements
                consensus_matrix[i, j] = (int(same_hier) + int(same_kmeans)) / 2
    
    # Determine consensus clusters
    # Simple approach: use hierarchical clustering on consensus matrix
    Z_consensus = linkage(squareform(1 - consensus_matrix), method='average')
    clusters_consensus = fcluster(Z_consensus, optimal_k_hier, criterion='maxclust')
    
    cluster_results['consensus'] = {
        'consensus_matrix': consensus_matrix.tolist(),
        'cluster_labels': clusters_consensus.tolist(),
        'cluster_assignments': dict(zip(sample_ids, clusters_consensus)),
        'agreement_rate': np.mean(consensus_matrix)
    }
    
    final_k = len(np.unique(clusters_consensus))
    cluster_results['n_clusters_found'] = final_k
    
    print(f"\n CLUSTERING SUMMARY")
    print("="*40)
    print(f"Final number of clusters: {final_k}")
    print(f"Cluster sizes:")
    
    unique, counts = np.unique(clusters_consensus, return_counts=True)
    for cluster_id, count in zip(unique, counts):
        print(f"  Cluster {cluster_id}: {count} samples")
    
    print(f"Consensus agreement rate: {cluster_results['consensus']['agreement_rate']:.3f}")
    print("="*40)
    
    # 5. Save clustering results
    print("\n Saving clustering results...")
    
    # Create cluster assignments table
    cluster_df = pd.DataFrame({
        'Sample_ID': sample_ids,
        'Hierarchical_Cluster': clusters_hier,
        'KMeans_Cluster': kmeans_labels,
        'Consensus_Cluster': clusters_consensus,
        'PCA1': pca_result[:, 0],
        'PCA2': pca_result[:, 1],
        'MDS1': mds_result[:, 0],
        'MDS2': mds_result[:, 1]
    })
    
    save_to_csv(cluster_df, 'output/tables/cluster_assignments.csv')
    
    # Save detailed results
    save_to_json(cluster_results, 'output/tables/clustering_results.json')
    
    print(f" Clustering results saved to output/tables/")
    
    return cluster_results