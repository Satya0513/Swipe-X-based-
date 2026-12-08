import pandas as pd
import numpy as np

def clean_experience(min_exp, max_exp):
    """Formats minimum and maximum experience into a single string."""
    if pd.isna(min_exp) and pd.isna(max_exp):
        return None
    
    if pd.isna(min_exp):
        return f"Up to {int(max_exp)} years"
    elif pd.isna(max_exp):
        return f"{int(min_exp)}+ years"
    else:
        if min_exp == max_exp:
            return f"{int(min_exp)} years"
        return f"{int(min_exp)}-{int(max_exp)} years"

def load_and_clean_jobs(filepath):
    """
    Reads the job market dataset, cleans it, and returns a list of dictionaries.
    """
    try:
        # 1. Read dataset
        df = pd.read_excel(filepath)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return []

    required_columns = [
        'jobId', 'companyId', 'companyName', 'title', 'tagsAndSkills',
        'location', 'jobDescription', 'minimumSalary', 'maximumSalary',
        'minimumExperience', 'maximumExperience'
    ]
    
    # Ensure all required columns exist, adding missing ones as NaN
    for col in required_columns:
        if col not in df.columns:
            df[col] = np.nan

    # 2. Data Cleaning
    # Drop rows missing core fields
    df = df.dropna(subset=['jobId', 'companyId', 'title'])
    
    # Remove duplicate jobs based on jobId
    df = df.drop_duplicates(subset=['jobId'])
    
    # Replace empty strings with NaN first
    df = df.replace(r'^\s*$', np.nan, regex=True)
    
    # Replace NaN with None
    df = df.replace({np.nan: None})

    cleaned_jobs = []
    
    for _, row in df.iterrows():
        # Format experience
        experience_str = clean_experience(row['minimumExperience'], row['maximumExperience'])
        
        job_dict = {
            'jobId': row['jobId'],
            'companyId': row['companyId'],
            'companyName': row['companyName'],
            'title': row['title'],
            'tagsAndSkills': row['tagsAndSkills'],
            'location': row['location'],
            'jobDescription': row['jobDescription'],
            'minimumSalary': row['minimumSalary'],
            'maximumSalary': row['maximumSalary'],
            'experience': experience_str,
            # Keeping raw experience values just in case they're useful later
            'minimumExperience': row['minimumExperience'],
            'maximumExperience': row['maximumExperience']
        }
        cleaned_jobs.append(job_dict)
        
    return cleaned_jobs

if __name__ == "__main__":
    # For testing purposes
    print("Testing import_jobs.py")
    # Provide a dummy file path or uncomment to test real data
    # jobs = load_and_clean_jobs("indian-job-market-dataset-2025.xlsx")
    # print(f"Loaded {len(jobs)} jobs.")
