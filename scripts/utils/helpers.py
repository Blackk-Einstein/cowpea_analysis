"""
Helper functions for file operations and utilities
"""
import json
import pandas as pd
import numpy as np
import pickle
import os
from datetime import datetime

def save_to_csv(data, filepath, index=False):
    """
    Save data to CSV file
    
    Parameters:
    -----------
    data : pandas.DataFrame or dict
        Data to save
    filepath : str
        Path to save file
    index : bool
        Whether to save index
    """
    try:
        if isinstance(data, pd.DataFrame):
            data.to_csv(filepath, index=index)
        elif isinstance(data, dict):
            pd.DataFrame.from_dict(data, orient='index').to_csv(filepath, index=True)
        elif isinstance(data, pd.Series):
            data.to_frame().to_csv(filepath, index=index)
        else:
            print(f"⚠️ Warning: Unsupported data type for CSV: {type(data)}")
    except Exception as e:
        print(f" Error saving CSV to {filepath}: {e}")

def save_to_json(data, filepath, indent=2):
    """
    Save data to JSON file
    
    Parameters:
    -----------
    data : dict or list
        Data to save
    filepath : str
        Path to save file
    indent : int
        JSON indentation
    """
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=indent, default=convert_numpy_types)
    except Exception as e:
        print(f"Error saving JSON to {filepath}: {e}")

def save_to_npy(data, filepath):
    """
    Save numpy array to .npy file
    
    Parameters:
    -----------
    data : numpy.ndarray
        Data to save
    filepath : str
        Path to save file
    """
    try:
        np.save(filepath, data)
    except Exception as e:
        print(f" Error saving NPY to {filepath}: {e}")

def convert_numpy_types(obj):
    """
    Convert numpy types to Python types for JSON serialization
    
    Parameters:
    -----------
    obj : any
        Object to convert
        
    Returns:
    --------
    converted : Python native type
    """
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, pd.Series):
        return obj.tolist()
    elif isinstance(obj, pd.DataFrame):
        return obj.to_dict()
    elif isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, set):
        return list(obj)
    raise TypeError(f"Type {type(obj)} not serializable")

def create_timestamp():
    """
    Create timestamp string
    
    Returns:
    --------
    timestamp : str
        Current timestamp in YYYYMMDD_HHMMSS format
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def ensure_directory(path):
    """
    Ensure directory exists, create if not
    
    Parameters:
    -----------
    path : str
        Directory path
    """
    os.makedirs(path, exist_ok=True)

def load_config(config_file="config/settings.json"):
    """
    Load configuration from JSON file
    
    Parameters:
    -----------
    config_file : str
        Path to config file
        
    Returns:
    --------
    config : dict
        Configuration dictionary
    """
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"⚠️ Config file not found: {config_file}")
        return {}
    except Exception as e:
        print(f" Error loading config: {e}")
        return {}