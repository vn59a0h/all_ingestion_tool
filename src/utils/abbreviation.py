"""
Abbreviation and Target Name Generation Module

This module handles NLP-based abbreviation generation and target name creation
for SAP table and column descriptions.
"""

import re
import json
from pathlib import Path


def generate_smart_abbreviation(word):
    """
    Generate smart abbreviation using proven algorithms.
    
    Rules:
    1. Keep first letter
    2. Remove vowels (except first letter)
    3. Keep consonant clusters
    4. Minimum 3-4 characters
    5. Maximum 5 characters
    
    Examples:
        article → artcl
        validity → vldty
        condition → cndtn
        record → rcrd
    
    Args:
        word: Word to abbreviate
    
    Returns:
        Abbreviated word (str)
    """
    if len(word) <= 4:
        return word
    
    vowels = set('aeiou')
    result = [word[0]]  # Always keep first letter
    
    # Process remaining letters
    for i in range(1, len(word)):
        char = word[i]
        # Keep consonants, skip vowels
        if char not in vowels:
            result.append(char)
    
    abbr = ''.join(result)
    
    # Ensure minimum length
    if len(abbr) < 3:
        abbr = word[:4]
    
    # Ensure maximum length
    if len(abbr) > 5:
        abbr = abbr[:5]
    
    return abbr


def generate_target_name(description, abbreviations, stemmer, lemmatizer, 
                        combined_stopwords, missing_words, used_names=None, 
                        fallback='lemma', max_length=20, max_parts=4):
    """
    Generate concise target name from description using intelligent abbreviation.
    
    Priority:
    1. Use abbreviations from dictionary
    2. Smart word selection (skip filler words using comprehensive stop words)
    3. Aggressive abbreviation for remaining words
    4. Limit total length and parts
    
    Args:
        description: Source description (e.g., "Material Number")
        abbreviations: Dict of word -> abbreviation mappings
        stemmer: NLTK Porter Stemmer instance
        lemmatizer: NLTK WordNet Lemmatizer instance
        combined_stopwords: Set of stop words (NLTK + domain-specific)
        missing_words: Dict to track missing words for auto-learning
        used_names: Set of already used names (for uniqueness check)
        fallback: 'stem' or 'lemma' for fallback strategy
        max_length: Maximum total length of generated name (default: 20)
        max_parts: Maximum number of word parts (default: 4)
    
    Returns:
        target_name: Generated name (e.g., "matl_nbr")
    """
    if used_names is None:
        used_names = set()
    
    # Clean and normalize
    desc = description.lower().strip()
    
    # Remove special characters and normalize
    desc = re.sub(r'[:/\-]', ' ', desc)  # Replace special chars with space
    desc = re.sub(r'[^a-z0-9\s]', '', desc)  # Remove other special chars
    
    # Split into words
    words = re.findall(r'\b\w+\b', desc)
    
    # Filter using comprehensive stop words
    # Keep words that are: not stop words, length >= 2, and not pure numbers (unless single digit)
    filtered_words = []
    for w in words:
        # Skip stop words
        if w in combined_stopwords:
            continue
        # Skip very short words
        if len(w) < 2:
            continue
        # Keep single digits, skip longer number sequences
        if w.isdigit() and len(w) > 2:
            continue
        filtered_words.append(w)
    
    # If all words were filtered out, fall back to original words (excluding stop words only)
    if not filtered_words:
        filtered_words = [w for w in words if w not in combined_stopwords and len(w) >= 2]
    
    # Process each word with intelligent abbreviation
    target_parts = []
    for word in filtered_words[:max_parts]:  # Limit number of parts
        if word in abbreviations:
            # Use predefined abbreviation
            target_parts.append(abbreviations[word])
        else:
            # Track missing word for auto-learning
            missing_words[word] = missing_words.get(word, 0) + 1
            
            # Smart abbreviation logic
            if len(word) <= 4:
                # Short words: keep as-is
                shortened = word
            elif word.isdigit():
                # Numbers: keep as-is
                shortened = word
            else:
                # Apply lemmatization/stemming first for better normalization
                if fallback == 'stem':
                    shortened = stemmer.stem(word)
                else:
                    shortened = lemmatizer.lemmatize(word)
                
                # Check if lemmatized word is in abbreviations
                if shortened in abbreviations:
                    shortened = abbreviations[shortened]
                else:
                    # Generate smart abbreviation (remove vowels)
                    shortened = generate_smart_abbreviation(shortened)
            
            target_parts.append(shortened)
    
    # If no parts generated, use first word of original description
    if not target_parts:
        first_word = words[0] if words else 'col'
        target_parts = [first_word[:4]]
    
    # Join with underscore
    target_name = '_'.join(target_parts)
    
    # If still too long, apply further truncation
    if len(target_name) > max_length:
        # Truncate each part proportionally
        num_parts = len(target_parts)
        max_part_length = max(2, (max_length - num_parts + 1) // num_parts)
        target_parts = [part[:max_part_length] for part in target_parts]
        target_name = '_'.join(target_parts)
    
    # Ensure uniqueness
    original_name = target_name
    counter = 1
    while target_name in used_names:
        # Add counter but keep within length limit
        suffix = f"_{counter}"
        if len(original_name) + len(suffix) > max_length:
            target_name = original_name[:max_length - len(suffix)] + suffix
        else:
            target_name = f"{original_name}_{counter}"
        counter += 1
    
    return target_name


def initialize_nlp_tools(abbreviations_file='data/word_abbreviations.json'):
    """
    Initialize NLP tools and load abbreviations dictionary.
    
    Args:
        abbreviations_file: Path to abbreviations JSON file
    
    Returns:
        Dict containing:
        - stemmer: Porter Stemmer instance
        - lemmatizer: WordNet Lemmatizer instance
        - combined_stopwords: Set of stop words
        - abbreviations: Dict of word -> abbreviation mappings
        - missing_words: Empty dict for tracking missing words
    """
    try:
        import nltk
        from nltk.corpus import stopwords
        from nltk.stem import PorterStemmer
        from nltk.stem import WordNetLemmatizer
        
        # Download required NLTK data
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        nltk.download('omw-1.4', quiet=True)
        
        # Initialize NLP tools
        stemmer = PorterStemmer()
        lemmatizer = WordNetLemmatizer()
        
        # Get comprehensive English stop words from NLTK
        nltk_stopwords = set(stopwords.words('english'))
        
        # Add domain-specific stop words (SAP/Database/Business context)
        domain_stopwords = {
            # Articles & Determiners
            'the', 'a', 'an', 'this', 'that', 'these', 'those',
            
            # Prepositions
            'of', 'for', 'on', 'in', 'at', 'to', 'from', 'with', 'by', 'as', 'into', 'through',
            
            # Conjunctions
            'and', 'or', 'but', 'nor', 'yet', 'so',
            
            # Verbs (common auxiliary & be-verbs)
            'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            
            # Database/SAP generic terms (non-meaningful for naming)
            'table', 'field', 'column', 'record', 'data', 'info', 'information',
            'text', 'description', 'name', 'type', 'code', 'indicator', 'flag',
            'value', 'number', 'id', 'key', 'master', 'detail', 'header',
            
            # Time-related generic terms
            'date', 'time', 'timestamp', 'period', 'year', 'month', 'day',
            
            # Status/State generic terms
            'status', 'state', 'active', 'inactive', 'deleted', 'valid', 'invalid'
        }
        
        # Combine NLTK stopwords with domain-specific ones
        combined_stopwords = nltk_stopwords.union(domain_stopwords)
        
        print("✅ NLP tools initialized")
        print(f"   • Stemmer: Porter Stemmer")
        print(f"   • Lemmatizer: WordNet Lemmatizer")
        print(f"   • Stop words: {len(combined_stopwords)} words (NLTK + Domain-specific)")
        
    except Exception as e:
        print(f"❌ Error initializing NLP tools: {e}")
        raise
    
    # Load abbreviations dictionary
    with open(abbreviations_file, 'r') as f:
        abbreviations = json.load(f)
    
    print(f"✅ Loaded {len(abbreviations)} custom abbreviation rules")
    
    # Track missing words for auto-learning
    missing_words = {}  # {word: count}
    
    return {
        'stemmer': stemmer,
        'lemmatizer': lemmatizer,
        'combined_stopwords': combined_stopwords,
        'abbreviations': abbreviations,
        'missing_words': missing_words
    }


def update_abbreviations_dictionary(missing_words, abbreviations, output_file='data/word_abbreviations.json'):
    """
    Auto-learning: Update dictionary with new discovered words.
    
    Args:
        missing_words: Dict of {word: count} from processing
        abbreviations: Current abbreviations dict to update
        output_file: Path to save updated dictionary
    
    Returns:
        Dict with keys:
        - updated: Boolean indicating if updates were made
        - new_count: Number of new abbreviations added
    """
    if not missing_words:
        print(f"\n✅ No new words discovered - dictionary is complete for this dataset")
        return {'updated': False, 'new_count': 0}
    
    print(f"\n{'='*80}")
    print(f"📚 AUTO-LEARNING: Discovered {len(missing_words)} new words")
    print(f"{'='*80}\n")
    
    # Sort by frequency (most common first)
    sorted_missing = sorted(missing_words.items(), key=lambda x: x[1], reverse=True)
    
    # Generate abbreviations for top words
    new_abbreviations = {}
    for word, count in sorted_missing[:20]:  # Show top 20
        abbr = generate_smart_abbreviation(word)
        new_abbreviations[word] = abbr
        print(f"  {word:20} → {abbr:8} (used {count} times)")
    
    # Merge with existing abbreviations
    abbreviations.update(new_abbreviations)
    
    # Save updated dictionary
    with open(output_file, 'w') as f:
        json.dump(abbreviations, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Dictionary updated with {len(new_abbreviations)} new abbreviations")
    print(f"📝 Saved to: {output_file}")
    print(f"💡 Next run will use these improved abbreviations!")
    
    return {'updated': True, 'new_count': len(new_abbreviations)}
