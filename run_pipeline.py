"""
run_pipeline.py
Main script to run the complete cowpea analysis pipeline
"""
import sys
import os
import time
from datetime import datetime

# Add scripts directory to path
sys.path.append('scripts')
sys.path.append('scripts/utils')

def run_pipeline():
    """Execute the complete analysis pipeline"""
    print("\n" + "="*60)
    print(" COWPEA GENETIC ANALYSIS PIPELINE")
    print("="*60)
    
    start_time = time.time()
    all_results = {}
    
    try:
        # Step 0: Setup environment
        print("\n🔧 STEP 0: Setting up environment...")
        from scripts.setup_environment import setup_environment
        if not setup_environment():
            print(" Environment setup failed. Exiting.")
            return
        
        # Step 1: Load data
        print("\n STEP 1: Loading data...")
        from scripts.data_loading import load_data, validate_data
        df, metadata = load_data()
        if df is None:
            print(" Data loading failed. Exiting.")
            return
        all_results['data_loading'] = metadata
        
        # Validate data
        if not validate_data(df, metadata):
            print(" Data validation issues found. Continuing anyway...")
        
        # Step 2: Preprocess data
        print("\n🧹 STEP 2: Preprocessing data...")
        from scripts.data_preprocessing import preprocess_data
        df_clean, preprocessing_info = preprocess_data(df, metadata)
        all_results['data_preprocessing'] = preprocessing_info
        
        # Step 3: Descriptive statistics
        print("\n STEP 3: Calculating descriptive statistics...")
        from scripts.descriptive_statistics import calculate_descriptive_stats
        stats_dict = calculate_descriptive_stats(df_clean)
        all_results['descriptive_statistics'] = stats_dict
        
        # Step 4: Band analysis
        print("\n STEP 4: Analyzing band patterns...")
        from scripts.band_analysis import analyze_band_patterns
        band_analysis = analyze_band_patterns(df_clean, stats_dict)
        all_results['band_analysis'] = band_analysis
        
        # Step 5: Visualization
        print("\n STEP 5: Creating visualizations...")
        from scripts.visualization import create_all_plots
        visualization_results = create_all_plots(df_clean, stats_dict, band_analysis)
        all_results['visualization'] = visualization_results
        
        # Step 6: Genetic diversity
        print("\n STEP 6: Calculating genetic diversity...")
        from scripts.genetic_diversity import calculate_genetic_diversity
        diversity_results = calculate_genetic_diversity(df_clean, stats_dict)
        all_results['genetic_diversity'] = diversity_results
        
        # Step 7: Distance matrices
        print("\n STEP 7: Calculating distance matrices...")
        from scripts.distance_matrix import calculate_distance_matrices
        distance_results = calculate_distance_matrices(df_clean)
        all_results['distance_matrices'] = distance_results
        
        # Step 8: Cluster analysis
        print("\n STEP 8: Performing cluster analysis...")
        from scripts.cluster_analysis import perform_cluster_analysis
        cluster_results = perform_cluster_analysis(df_clean, distance_results)
        all_results['cluster_analysis'] = cluster_results
        
        # Step 9: Export results
        print("\n STEP 9: Exporting results...")
        from scripts.export_results import export_all_results
        summary = export_all_results(all_results)
        all_results['summary'] = summary
        
        # Calculate execution time
        end_time = time.time()
        execution_time = end_time - start_time
        
        print("\n" + "="*60)
        print(" PIPELINE COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"\n ANALYSIS SUMMARY:")
        print(f"   Execution time: {execution_time:.2f} seconds")
        print(f"   Samples analyzed: {metadata['n_samples']}")
        print(f"   Markers analyzed: {len(metadata['binary_columns'])}")
        print(f"   Genetic clusters found: {cluster_results.get('n_clusters_found', 'N/A')}")
        print(f"   Output directory: {os.path.abspath('output')}")
        
        print("\n OUTPUT FILES CREATED:")
        print("   ├── output/plots/      - Visualization plots")
        print("   ├── output/tables/     - Statistical tables")
        print("   ├── output/matrices/   - Distance matrices")
        print("   └── output/reports/    - Summary reports")
        
        print("\n NEXT STEPS:")
        print("   1. Review plots in output/plots/")
        print("   2. Check summary report in output/reports/summary_report.md")
        print("   3. Analyze cluster assignments in output/tables/cluster_assignments.csv")
        print("   4. Use distance matrices for further population structure analysis")
        
        print("\n" + "="*60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Pipeline interrupted by user.")
    except Exception as e:
        print(f"\n\n Pipeline failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    # Redirect stdout to log file
    import sys
    original_stdout = sys.stdout
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f'logs/pipeline_{timestamp}.log'
    
    try:
        with open(log_file, 'w') as f:
            sys.stdout = f
            success = run_pipeline()
        sys.stdout = original_stdout
        
        if success:
            print(f" Pipeline completed. Log saved to: {log_file}")
            
            # Display final message
            print("\n" + "="*60)
            print(" ANALYSIS COMPLETE!")
            print("="*60)
            print("\nTo view your results:")
            print(f"1. Open folder: {os.path.abspath('output')}")
            print(f"2. Check the report: output/reports/summary_report.md")
            print(f"3. Review log file: {log_file}")
        else:
            print(f" Pipeline failed. Check log: {log_file}")
            
    except Exception as e:
        sys.stdout = original_stdout
        print(f" Error running pipeline: {e}")