from build_skill_vocabulary import is_valid_skill, normalize_skill

def extract_clean_skills(skills_str):
    """
    Extracts and normalizes skills from a comma-separated string using the 
    vocabulary builder rules.
    """
    if not skills_str or not isinstance(skills_str, str):
        return set()
        
    skills = [s.strip() for s in skills_str.split(',')]
    clean_skills = set()
    
    for skill in skills:
        if is_valid_skill(skill):
            normalized = normalize_skill(skill)
            if normalized:
                clean_skills.add(normalized)
                
    return clean_skills

def get_ranked_recommendations(candidate_data, list_of_jobs):
    """
    Calculates the recommendation score for a list of jobs against a candidate profile.
    Returns the jobs sorted in descending order based on their recommendation_score.
    """
    # Parse candidate data
    candidate_skills = set(s.lower().strip() for s in candidate_data.get('skills', []))
    candidate_location = candidate_data.get('preferred_location', '').lower().strip()
    candidate_job_type = candidate_data.get('preferred_job_type', '').lower().strip()
    
    scored_jobs = []
    
    for job in list_of_jobs:
        job_score = 0.0
        
        # 1. Skill Match (70% Weight)
        job_skills_str = job.get('tagsAndSkills', '')
        job_skills = extract_clean_skills(job_skills_str)
        
        if job_skills:
            matched_skills = candidate_skills.intersection(job_skills)
            skill_score = (len(matched_skills) / len(job_skills)) * 70.0
            job_score += skill_score
        else:
            # If a job requires no skills, how should it be scored?
            # Assuming a neutral baseline or 0 depending on product rules. We'll award 0 for skill match 
            # if no skills are defined or matched, to avoid division by zero.
            skill_score = 0.0
            
        # 2. Location Match (15% Weight)
        job_location = str(job.get('location', '')).lower().strip()
        location_score = 0.0
        if candidate_location and candidate_location in job_location:
            location_score = 15.0
            job_score += location_score
            
        # 3. Job Type Match (15% Weight)
        # Using a dummy 'employmentType' if present, otherwise defaults to empty string
        job_type = str(job.get('employmentType', '')).lower().strip()
        type_score = 0.0
        if candidate_job_type and candidate_job_type == job_type:
            type_score = 15.0
            job_score += type_score
            
        # Compile result
        scored_job = job.copy()
        scored_job['recommendation_score'] = round(job_score, 2)
        scored_job['match_details'] = {
            'skill_score': round(skill_score, 2),
            'location_score': location_score,
            'type_score': type_score,
            'matched_skills_count': len(matched_skills) if job_skills else 0
        }
        
        scored_jobs.append(scored_job)
        
    # Sort in descending order based on score
    ranked_jobs = sorted(scored_jobs, key=lambda x: x['recommendation_score'], reverse=True)
    return ranked_jobs

if __name__ == '__main__':
    from import_jobs import load_and_clean_jobs
    from build_skill_vocabulary import extract_and_build_vocabulary
    import pandas as pd
    import os
    
    print("--- Job Recommendation Pipeline Demonstration ---")
    
    # 1. Create a dummy dataset for demonstration
    dummy_data = {
        'jobId': [1, 2, 3],
        'companyId': [101, 102, 103],
        'companyName': ['Tech Corp', 'Data Inc', 'Web Solutions'],
        'title': ['Python Backend Developer', 'Data Scientist', 'Frontend Engineer'],
        'tagsAndSkills': [
            'Python, Django, PostgreSQL, REST API',
            'Python, Machine Learning, Pandas, SQL',
            'JavaScript, React, CSS, HTML, very long description that is more than twelve words and thus invalid'
        ],
        'location': ['Bangalore, Karnataka', 'Mumbai, Maharashtra', 'Remote'],
        'jobDescription': ['Develop backend services.', 'Analyze data.', 'Build UI.'],
        'minimumSalary': [1000000, 1200000, 800000],
        'maximumSalary': [1500000, 1800000, 1200000],
        'minimumExperience': [2, 3, 1],
        'maximumExperience': [5, 5, 3],
        'employmentType': ['Full-time', 'Full-time', 'Contract']
    }
    
    dummy_excel_path = 'dummy_jobs.xlsx'
    df = pd.DataFrame(dummy_data)
    df.to_excel(dummy_excel_path, index=False)
    
    # 2. Ingest Dataset
    print("\\n[Part 1] Ingesting Dataset...")
    imported_jobs = load_and_clean_jobs(dummy_excel_path)
    print(f"Loaded {len(imported_jobs)} valid jobs.")
    
    # Mock adding employmentType if the dataset doesn't explicitly map it, though we added it in dummy_data
    # Since import_jobs.py strictly filters columns, 'employmentType' will be dropped. Let's re-inject it for demo
    for i, job in enumerate(imported_jobs):
        job['employmentType'] = dummy_data['employmentType'][i]
    
    # 3. Build Skill Vocabulary
    print("\\n[Part 2] Building Skill Vocabulary...")
    vocab = extract_and_build_vocabulary(imported_jobs)
    print(f"Extracted {len(vocab)} unique skills. Top 3 skills:")
    for i, (k, v) in enumerate(vocab.items()):
        if i >= 3: break
        print(f" - {v['name']} (Freq: {v['frequency']})")
        
    # 4. Generate Recommendations
    print("\\n[Part 3] Generating Recommendations...")
    candidate_profile = {
        'skills': ['Python', 'Django', 'SQL', 'machine learning'],
        'preferred_location': 'Bangalore',
        'preferred_job_type': 'full-time'
    }
    print(f"Candidate Profile: {candidate_profile}")
    
    recommendations = get_ranked_recommendations(candidate_profile, imported_jobs)
    
    print("\\nTop Job Matches:")
    for i, job in enumerate(recommendations):
        print(f"{i+1}. {job['title']} at {job['companyName']} - Score: {job['recommendation_score']}%")
        print(f"   Match Details: {job['match_details']}")
        
    # Cleanup dummy file
    if os.path.exists(dummy_excel_path):
        os.remove(dummy_excel_path)
