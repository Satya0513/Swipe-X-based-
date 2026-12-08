import json
import re
from collections import defaultdict

def is_valid_skill(skill_str):
    """
    Applies cleaning rules to determine if a string is a valid skill.
    """
    if not skill_str:
        return False
        
    # Ignore strings longer than 100 characters
    if len(skill_str) > 100:
        return False
        
    # Ignore strings containing URLs or email addresses
    if 'http://' in skill_str or 'https://' in skill_str or 'www.' in skill_str or '@' in skill_str:
        return False
        
    # Ignore strings that are just phone numbers (7+ digits, allowing spaces/dashes/plus)
    # Strip spaces, dashes, plus signs, parentheses to check if it's mostly digits
    digits_only = re.sub(r'[\s\-\+\(\)]', '', skill_str)
    if digits_only.isdigit() and len(digits_only) >= 7:
        return False
        
    # Ignore phrases with more than 12 words
    word_count = len(skill_str.split())
    if word_count > 12:
        return False
        
    return True

def normalize_skill(skill_str):
    """
    Normalizes a skill string: lowercase, strip punctuation, collapse spaces.
    """
    # Convert to lowercase
    normalized = skill_str.lower()
    
    # Remove trailing/leading punctuation
    # Using regex to strip non-alphanumeric characters from start and end
    normalized = re.sub(r'^[^a-z0-9]+|[^a-z0-9]+$', '', normalized)
    
    # Collapse multiple spaces
    normalized = re.sub(r'\s+', ' ', normalized)
    
    return normalized.strip()

def extract_and_build_vocabulary(jobs):
    """
    Analyzes the tagsAndSkills from the provided jobs list and returns a clean vocabulary.
    """
    skill_counts = defaultdict(int)
    original_casing = {}
    
    for job in jobs:
        tags_and_skills = job.get('tagsAndSkills')
        if not tags_and_skills or not isinstance(tags_and_skills, str):
            continue
            
        # Split by comma
        skills = [s.strip() for s in tags_and_skills.split(',')]
        
        for skill in skills:
            if not skill:
                continue
                
            if is_valid_skill(skill):
                normalized = normalize_skill(skill)
                if not normalized:
                    continue
                    
                skill_counts[normalized] += 1
                
                # Keep the first encountered valid casing or a title-cased version for presentation
                if normalized not in original_casing:
                    # If the original has good casing, keep it, otherwise just title case the normalized
                    original_casing[normalized] = skill.strip()
    
    # Build the final output dictionary
    vocabulary = {}
    for norm_skill, count in skill_counts.items():
        vocabulary[norm_skill] = {
            "name": original_casing[norm_skill],
            "frequency": count
        }
        
    # Sort by frequency descending
    sorted_vocab = dict(sorted(vocabulary.items(), key=lambda item: item[1]['frequency'], reverse=True))
    
    return sorted_vocab

def save_vocabulary(vocabulary, filepath):
    """Saves the vocabulary dictionary to a JSON file."""
    with open(filepath, 'w') as f:
        json.dump(vocabulary, f, indent=4)

if __name__ == "__main__":
    print("Testing build_skill_vocabulary.py")
    
    # Dummy data for testing
    dummy_jobs = [
        {"tagsAndSkills": "Python, Java, Spring Boot, http://mywebsite.com, very long description that definitely exceeds the maximum allowed twelve words limit so it should be dropped, @email.com"},
        {"tagsAndSkills": "python ,  SQL,  Machine Learning, +91 9876543210, Python, JAVA"},
        {"tagsAndSkills": "React.js, Node.js, Express, Python"}
    ]
    
    vocab = extract_and_build_vocabulary(dummy_jobs)
    print(json.dumps(vocab, indent=2))
