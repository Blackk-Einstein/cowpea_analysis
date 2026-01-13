"""
settings.py
Configuration settings for the cowpea analysis pipeline
"""

# Analysis parameters
ANALYSIS_CONFIG = {
    # Data parameters
    'data_file': 'data/Data.csv',
    'sample_id_column': 'Sample ID',
    
    # Preprocessing parameters
    'missing_value_threshold': 0.5,  # Remove samples with >50% missing data
    'remove_invariant_markers': True,
    
    # Diversity analysis parameters
    'diversity_metrics': ['nei', 'shannon', 'pic'],
    
    # Distance matrix parameters
    'distance_metrics': ['jaccard', 'smc', 'euclidean'],
    
    # Clustering parameters
    'clustering_methods': ['hierarchical', 'kmeans'],
    'max_clusters': 10,
    
    # Visualization parameters
    'plot_formats': ['pdf', 'png'],
    'plot_dpi': 300,
    
    # Output parameters
    'output_formats': ['csv', 'json', 'excel'],
}

# Visualization settings
VISUALIZATION_CONFIG = {
    'style': 'seaborn-v0_8-whitegrid',
    'color_palette': 'husl',
    'figure_size': (12, 8),
    'font_size': 11,
    'title_size': 14,
    'label_size': 12,
}

# Genetic analysis settings
GENETIC_CONFIG = {
    # PIC thresholds
    'pic_thresholds': {
        'high': 0.5,
        'medium': 0.25,
        'low': 0.0
    },
    
    # Distance thresholds for clustering
    'distance_thresholds': {
        'very_similar': 0.2,
        'similar': 0.4,
        'distant': 0.6,
        'very_distant': 0.8
    }
}

def get_config():
    """Get complete configuration"""
    config = {
        'analysis': ANALYSIS_CONFIG,
        'visualization': VISUALIZATION_CONFIG,
        'genetic': GENETIC_CONFIG
    }
    return config