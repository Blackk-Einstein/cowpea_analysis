"""
09_export_results.py
Export all analysis results in various formats
"""
import pandas as pd
import numpy as np
import json
import pickle
import os
from datetime import datetime
from utils.helpers import save_to_csv, save_to_json

def create_summary_report(all_results, output_dir="../output/reports"):
    """
    Create comprehensive summary report
    
    Parameters:
    -----------
    all_results : dict
        Dictionary containing all analysis results
    output_dir : str
        Output directory for reports
    """
    print("\n CREATING SUMMARY REPORT")
    print("-" * 40)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Get current date and time
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Extract key results
    summary = {
        'analysis_metadata': {
            'analysis_date': current_time,
            'pipeline_version': '1.0',
            'scripts_executed': list(all_results.keys())
        }
    }
    
    # Add results from each step
    for step_name, results in all_results.items():
        if results:  # Only add if results exist
            summary[step_name] = extract_key_metrics(results)
    
    # Create markdown report
    markdown_report = create_markdown_report(summary, all_results)
    
    # Save reports
    with open(f"{output_dir}/summary_report.md", 'w') as f:
        f.write(markdown_report)
    
    with open(f"{output_dir}/summary_report.json", 'w') as f:
        json.dump(summary, f, indent=2, default=convert_numpy)
    
    # Create Excel report with multiple sheets
    create_excel_report(all_results, output_dir)
    
    print(f" Summary reports saved to {output_dir}/")
    
    return summary

def extract_key_metrics(results):
    """Extract key metrics from results"""
    key_metrics = {}
    
    if isinstance(results, dict):
        for key, value in results.items():
            if isinstance(value, (int, float, str, bool)):
                key_metrics[key] = value
            elif isinstance(value, dict):
                # Recursively extract from sub-dictionaries
                sub_metrics = extract_key_metrics(value)
                if sub_metrics:
                    key_metrics[key] = sub_metrics
            elif isinstance(value, (pd.Series, pd.DataFrame)):
                # Extract basic stats from pandas objects
                if isinstance(value, pd.Series):
                    key_metrics[f"{key}_summary"] = {
                        'mean': float(value.mean()) if value.dtype.kind in 'biufc' else None,
                        'std': float(value.std()) if value.dtype.kind in 'biufc' else None,
                        'min': float(value.min()) if value.dtype.kind in 'biufc' else None,
                        'max': float(value.max()) if value.dtype.kind in 'biufc' else None
                    }
    
    return key_metrics

def create_markdown_report(summary, all_results):
    """Create markdown format report"""
    report = f"""# Cowpea Genetic Analysis Report

**Analysis Date:** {summary['analysis_metadata']['analysis_date']}  
**Pipeline Version:** {summary['analysis_metadata']['pipeline_version']}

---

## Executive Summary

This report summarizes the genetic analysis of {all_results.get('data_loading', {}).get('n_samples', 'N/A')} 
cowpea samples using {all_results.get('data_loading', {}).get('n_markers', 'N/A')} molecular markers.

### Key Findings:

1. **Genetic Diversity**: {summary.get('genetic_diversity', {}).get('summary', {}).get('diversity_category', 'N/A')} diversity level
2. **Number of Clusters**: {summary.get('cluster_analysis', {}).get('n_clusters_found', 'N/A')} distinct genetic groups identified
3. **Polymorphism**: {summary.get('descriptive_statistics', {}).get('marker_statistics', {}).get('percentage_polymorphic', 'N/A'):.1f}% of markers were polymorphic

---

## Detailed Results

### 1. Data Overview

- **Total Samples**: {all_results.get('data_loading', {}).get('n_samples', 'N/A')}
- **Total Markers**: {all_results.get('data_loading', {}).get('n_markers', 'N/A')}
- **Data Quality**: {all_results.get('data_preprocessing', {}).get('n_samples_removed', 0)} samples removed during preprocessing

### 2. Descriptive Statistics

#### Band Richness:
- **Mean**: {summary.get('descriptive_statistics', {}).get('sample_statistics', {}).get('mean_richness', 'N/A'):.1f} bands per sample
- **Range**: {summary.get('descriptive_statistics', {}).get('sample_statistics', {}).get('min_richness', 'N/A')} - {summary.get('descriptive_statistics', {}).get('sample_statistics', {}).get('max_richness', 'N/A')}
- **Standard Deviation**: {summary.get('descriptive_statistics', {}).get('sample_statistics', {}).get('std_richness', 'N/A'):.1f}

#### Marker Frequency:
- **Mean Frequency**: {summary.get('descriptive_statistics', {}).get('marker_statistics', {}).get('mean_frequency', 'N/A'):.1f}
- **Polymorphic Markers**: {summary.get('descriptive_statistics', {}).get('marker_statistics', {}).get('polymorphic_markers', 'N/A')} ({summary.get('descriptive_statistics', {}).get('marker_statistics', {}).get('percentage_polymorphic', 'N/A'):.1f}%)

### 3. Genetic Diversity Metrics

#### Nei's Gene Diversity (He):
- **Mean He**: {summary.get('genetic_diversity', {}).get('nei_diversity', {}).get('mean_He', 'N/A'):.4f}
- **Range**: {summary.get('genetic_diversity', {}).get('nei_diversity', {}).get('min_He', 'N/A'):.4f} - {summary.get('genetic_diversity', {}).get('nei_diversity', {}).get('max_He', 'N/A'):.4f}

#### Shannon Diversity Index:
- **Mean**: {summary.get('genetic_diversity', {}).get('shannon_diversity', {}).get('mean_shannon', 'N/A'):.4f}

#### Polymorphism Information Content (PIC):
- **Mean PIC**: {summary.get('genetic_diversity', {}).get('pic', {}).get('mean_pic', 'N/A'):.4f}
- **Highly Polymorphic Markers**: {summary.get('genetic_diversity', {}).get('pic', {}).get('highly_polymorphic', 'N/A')}

### 4. Genetic Distances

#### Jaccard Distance:
- **Mean Distance**: {summary.get('distance_matrices', {}).get('jaccard', {}).get('mean_distance', 'N/A'):.4f}
- **Most Similar Pair**: {summary.get('distance_matrices', {}).get('extreme_pairs', {}).get('most_similar', {}).get('sample1', 'N/A')} & {summary.get('distance_matrices', {}).get('extreme_pairs', {}).get('most_similar', {}).get('sample2', 'N/A')} ({summary.get('distance_matrices', {}).get('extreme_pairs', {}).get('most_similar', {}).get('distance', 'N/A'):.4f})
- **Most Distant Pair**: {summary.get('distance_matrices', {}).get('extreme_pairs', {}).get('most_distant', {}).get('sample1', 'N/A')} & {summary.get('distance_matrices', {}).get('extreme_pairs', {}).get('most_distant', {}).get('sample2', 'N/A')} ({summary.get('distance_matrices', {}).get('extreme_pairs', {}).get('most_distant', {}).get('distance', 'N/A'):.4f})

### 5. Cluster Analysis

- **Number of Clusters**: {summary.get('cluster_analysis', {}).get('n_clusters_found', 'N/A')}
- **Clustering Agreement**: {summary.get('cluster_analysis', {}).get('consensus', {}).get('agreement_rate', 'N/A'):.3f}
- **PCA Explained Variance**: {summary.get('cluster_analysis', {}).get('dimensionality_reduction', {}).get('pca', {}).get('total_variance', 'N/A')*100:.1f}%

---

## Files Generated

### Output Directory Structure: