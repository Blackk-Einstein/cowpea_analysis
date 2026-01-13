"""
05_visualization.py
Create comprehensive visualizations
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os
from scipy import stats
import matplotlib.gridspec as gridspec

def set_visualization_style():
    """Set consistent visualization style"""
    plt.style.use('seaborn-v0_8-whitegrid')
    sns.set_palette("husl")
    plt.rcParams['figure.figsize'] = (12, 8)
    plt.rcParams['font.size'] = 11
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['axes.labelsize'] = 12

def create_all_plots(df, stats_dict, band_analysis=None, output_dir="../output/plots"):
    """
    Create all visualization plots
    
    Parameters:
    -----------
    df : pandas.DataFrame
        Input dataframe
    stats_dict : dict
        Statistics dictionary
    band_analysis : dict, optional
        Band analysis results
    output_dir : str
        Directory to save plots
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Set style
    set_visualization_style()
    
    # Extract data
    binary_df = df.drop(columns=['Sample ID'])
    band_frequency = pd.Series(stats_dict['band_frequency'])
    band_richness = pd.Series(stats_dict['band_richness'])
    
    print("\n CREATING VISUALIZATIONS")
    print("-" * 40)
    
    # 1. PLOT 1: Band frequency per fragment size (FROM NOTEBOOK)
    print("  Creating Plot 1: Band frequency by fragment size...")
    fig1, ax1 = plt.subplots(figsize=(14, 6))
    
    # Sort by frequency for better visualization
    sorted_freq = band_frequency.sort_values(ascending=False)
    
    bars = ax1.bar(range(len(sorted_freq)), sorted_freq.values, 
                   color=plt.cm.viridis(np.linspace(0, 1, len(sorted_freq))))
    
    # Highlight high frequency bands
    threshold = sorted_freq.quantile(0.9)
    for i, (idx, val) in enumerate(sorted_freq.items()):
        if val >= threshold:
            bars[i].set_color('darkorange')
    
    ax1.set_title("Band Frequency by Fragment Size", fontsize=16, fontweight='bold', pad=20)
    ax1.set_xlabel("Fragment Size (bp)", fontsize=12)
    ax1.set_ylabel("Number of Samples with Band Present", fontsize=12)
    ax1.set_xticks(range(len(sorted_freq)))
    ax1.set_xticklabels(sorted_freq.index, rotation=90, fontsize=8)
    ax1.grid(True, alpha=0.3)
    
    # Add legend for highlighted bars
    ax1.legend([bars[0], bars[-1]], ['Regular', 'Top 10% Frequency'], loc='upper right')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/01_band_frequency.pdf", format='pdf', dpi=300, bbox_inches='tight')
    plt.savefig(f"{output_dir}/01_band_frequency.png", format='png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # 2. PLOT 2: Distribution of band counts per sample (FROM NOTEBOOK)
    print("  Creating Plot 2: Distribution of band counts per sample...")
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    
    # Create histogram with KDE
    sns.histplot(band_richness, bins=15, kde=True, color='darkorange', 
                 edgecolor='black', linewidth=1, ax=ax2)
    
    # Add vertical lines for mean and median
    mean_val = band_richness.mean()
    median_val = band_richness.median()
    ax2.axvline(mean_val, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_val:.1f}')
    ax2.axvline(median_val, color='green', linestyle='--', linewidth=2, label=f'Median: {median_val:.1f}')
    
    ax2.set_title("Distribution of Band Counts per Sample", fontsize=16, fontweight='bold', pad=20)
    ax2.set_xlabel("Number of Bands", fontsize=12)
    ax2.set_ylabel("Number of Samples", fontsize=12)
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/02_band_richness_distribution.pdf", format='pdf', dpi=300)
    plt.savefig(f"{output_dir}/02_band_richness_distribution.png", format='png', dpi=300)
    plt.show()
    
    # 3. PLOT 3: Cumulative band frequency
    print("  Creating Plot 3: Cumulative band frequency...")
    fig3, ax3 = plt.subplots(figsize=(12, 6))
    
    cumulative_freq = sorted_freq.cumsum() / sorted_freq.sum() * 100
    
    ax3.plot(range(len(cumulative_freq)), cumulative_freq.values, 
             color='steelblue', linewidth=2, marker='o', markersize=4)
    ax3.fill_between(range(len(cumulative_freq)), cumulative_freq.values, 
                     alpha=0.3, color='steelblue')
    
    ax3.set_title("Cumulative Band Frequency Distribution", fontsize=16, fontweight='bold', pad=20)
    ax3.set_xlabel("Number of Markers (sorted by frequency)", fontsize=12)
    ax3.set_ylabel("Cumulative Percentage of Total Bands (%)", fontsize=12)
    ax3.grid(True, alpha=0.3)
    
    # Add annotations
    markers_50 = (cumulative_freq >= 50).idxmax()
    ax3.axvline(x=markers_50, color='red', linestyle='--', alpha=0.7)
    ax3.text(markers_50, 50, f'50% at {markers_50} markers', 
             verticalalignment='bottom', horizontalalignment='right')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/03_cumulative_frequency.pdf", format='pdf', dpi=300)
    plt.savefig(f"{output_dir}/03_cumulative_frequency.png", format='png', dpi=300)
    plt.show()
    
    # 4. PLOT 4: Boxplot of band richness by sample groups
    print("  Creating Plot 4: Band richness boxplot...")
    fig4, ax4 = plt.subplots(figsize=(10, 6))
    
    # Create sample groups (e.g., high, medium, low richness)
    n_groups = 3
    group_labels = ['Low', 'Medium', 'High']
    group_bins = pd.qcut(band_richness, n_groups, labels=group_labels)
    
    group_data = []
    for label in group_labels:
        group_data.append(band_richness[group_bins == label])
    
    box = ax4.boxplot(group_data, labels=group_labels, patch_artist=True,
                      medianprops=dict(color='black', linewidth=2),
                      boxprops=dict(facecolor='lightblue', alpha=0.7))
    
    # Color boxes
    colors = ['lightgreen', 'lightblue', 'lightcoral']
    for patch, color in zip(box['boxes'], colors):
        patch.set_facecolor(color)
    
    ax4.set_title("Band Richness Distribution by Sample Groups", fontsize=16, fontweight='bold', pad=20)
    ax4.set_xlabel("Sample Group", fontsize=12)
    ax4.set_ylabel("Number of Bands", fontsize=12)
    ax4.grid(True, alpha=0.3, axis='y')
    
    # Add individual points
    for i, data in enumerate(group_data, 1):
        x = np.random.normal(i, 0.04, size=len(data))
        ax4.scatter(x, data, alpha=0.5, s=30, color='gray')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/04_band_richness_boxplot.pdf", format='pdf', dpi=300)
    plt.savefig(f"{output_dir}/04_band_richness_boxplot.png", format='png', dpi=300)
    plt.show()
    
    # 5. PLOT 5: Heatmap of band presence/absence
    print("  Creating Plot 5: Band presence/absence heatmap...")
    fig5, ax5 = plt.subplots(figsize=(15, 10))
    
    # Sort samples by band richness for better visualization
    sorted_indices = band_richness.sort_values(ascending=False).index
    sorted_binary = binary_df.iloc[sorted_indices]
    
    # Sort markers by frequency
    sorted_markers = sorted_freq.index[:50]  # Show top 50 markers
    sorted_binary = sorted_binary[sorted_markers]
    
    # Create heatmap
    cax = ax5.imshow(sorted_binary.values, cmap='RdYlBu_r', aspect='auto', 
                     interpolation='nearest')
    
    ax5.set_title("Band Presence/Absence Heatmap (Top 50 Markers)", 
                  fontsize=16, fontweight='bold', pad=20)
    ax5.set_xlabel("Genetic Markers", fontsize=12)
    ax5.set_ylabel("Samples (sorted by richness)", fontsize=12)
    
    # Set ticks
    ax5.set_xticks(range(len(sorted_markers)))
    ax5.set_xticklabels(sorted_markers, rotation=90, fontsize=6)
    ax5.set_yticks(range(len(sorted_indices)))
    ax5.set_yticklabels(df.iloc[sorted_indices]['Sample ID'], fontsize=8)
    
    # Add colorbar
    cbar = fig5.colorbar(cax, ax=ax5, shrink=0.8)
    cbar.set_label('Band Presence (1) / Absence (0)', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/05_band_presence_heatmap.pdf", format='pdf', dpi=300, bbox_inches='tight')
    plt.savefig(f"{output_dir}/05_band_presence_heatmap.png", format='png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"\n All plots saved to: {output_dir}/")
    
    return {
        'plot_files': [f"{output_dir}/01_band_frequency.pdf",
                      f"{output_dir}/02_band_richness_distribution.pdf",
                      f"{output_dir}/03_cumulative_frequency.pdf",
                      f"{output_dir}/04_band_richness_boxplot.pdf",
                      f"{output_dir}/05_band_presence_heatmap.pdf"]
    }