"""
Mapping Generation Module

This module handles the generation of table and column mappings across
multiple banners, including description comparison and winner selection.
"""

from collections import Counter
from .abbreviation import generate_target_name


def determine_best_description(descriptions):
    """
    Determine the best description from multiple banner descriptions.
    
    Logic (Priority Order):
    1. Majority vote - If 2+ banners have same description, that wins
    2. If all different - Pick most descriptive (longest, most content)
    3. Tiebreaker - Game → Makro → Builders
    
    Args:
        descriptions: Dict {banner_name: description}
    
    Returns:
        Tuple: (winning_banner, winning_description)
    """
    if not descriptions:
        return None, None
    
    # If only one banner
    if len(descriptions) == 1:
        banner = list(descriptions.keys())[0]
        return banner, descriptions[banner]
    
    # Count occurrences of each description
    desc_counts = Counter(descriptions.values())
    
    # Check for majority (appears in 2+ banners)
    max_count = max(desc_counts.values())
    if max_count >= 2:
        # Get the description(s) with maximum count
        majority_descs = [desc for desc, count in desc_counts.items() if count == max_count]
        
        # If multiple descriptions have same count, use priority
        if len(majority_descs) > 1:
            # Pick by priority
            banner_priority = ['Game', 'Makro', 'Builders']
            for banner in banner_priority:
                if banner in descriptions and descriptions[banner] in majority_descs:
                    return banner, descriptions[banner]
        
        # Single majority winner - find which banner has it (prefer by priority)
        winning_desc = majority_descs[0]
        banner_priority = ['Game', 'Makro', 'Builders']
        for banner in banner_priority:
            if banner in descriptions and descriptions[banner] == winning_desc:
                return banner, winning_desc
        
        # Fallback
        for banner, desc in descriptions.items():
            if desc == winning_desc:
                return banner, desc
    
    # All descriptions are different - use scoring
    banner_priority = ['Game', 'Makro', 'Builders']
    
    scored_descriptions = []
    for banner, desc in descriptions.items():
        # Calculate score
        length_score = len(desc)
        word_count = len(desc.split())
        
        # Bonus for non-generic terms
        generic_terms = {'field', 'table', 'data', 'text', 'code', 'number', 'name', 'id'}
        words = set(desc.lower().split())
        non_generic_words = words - generic_terms
        content_score = len(non_generic_words) * 10
        
        # Priority bonus (Game=30, Makro=20, Builders=10)
        priority_score = 0
        if banner == 'Game':
            priority_score = 30
        elif banner == 'Makro':
            priority_score = 20
        elif banner == 'Builders':
            priority_score = 10
        
        total_score = length_score + word_count + content_score + priority_score
        scored_descriptions.append((total_score, banner, desc))
    
    # Sort by score (descending)
    scored_descriptions.sort(reverse=True)
    
    # Return winner
    return scored_descriptions[0][1], scored_descriptions[0][2]


def generate_table_mappings(table_name, banner_data, abbreviations, stemmer, 
                           lemmatizer, combined_stopwords, missing_words):
    """
    Generate target name mappings for a table across all banners.
    Uses the "best" description from all banners to generate target names.
    
    Args:
        table_name: Name of the table (e.g., 'A071')
        banner_data: Dict of {banner_name: parsed_data} from in-memory parsing
        abbreviations: Dict of word abbreviations
        stemmer: NLTK Porter Stemmer instance
        lemmatizer: NLTK WordNet Lemmatizer instance
        combined_stopwords: Set of stop words
        missing_words: Dict to track missing words for auto-learning
    
    Returns:
        {
            'winning_banner': 'Game',
            'source_table': 'A071',
            'target_table': 'matl_plant',
            'column_mappings': {...},
            'banner_data': {...}
        }
    """
    # Collect table descriptions from all banners
    table_descriptions = {}
    for banner, data in banner_data.items():
        table_descriptions[banner] = data['Table Short Description']
    
    # Determine winning description for table
    winning_banner, winning_table_desc = determine_best_description(table_descriptions)
    
    print(f"📊 Table Descriptions Comparison:")
    for banner in sorted(banner_data.keys()):
        marker = "🏆" if banner == winning_banner else "  "
        print(f"  {marker} {banner:10}: {banner_data[banner]['Table Short Description']}")
    
    print(f"\n🎯 Winner: {winning_banner}")
    print(f"📋 Table: {banner_data[winning_banner]['Table Name']} - {winning_table_desc}")
    
    # Generate target table name using winning description
    used_names = set()
    target_table = generate_target_name(
        winning_table_desc,
        abbreviations,
        stemmer,
        lemmatizer,
        combined_stopwords,
        missing_words,
        used_names,
        max_length=20,
        max_parts=4
    )
    used_names.add(target_table)
    
    print(f"🎯 Target Table: {target_table}\n")
    
    # Collect all columns from winning banner
    winning_data = banner_data[winning_banner]
    
    # Get unique column names across all banners
    all_column_names = set()
    for data in banner_data.values():
        for col in data['Columns']:
            all_column_names.add(col['name'])
    
    # Sort for deterministic processing
    sorted_column_names = sorted(all_column_names)
    
    # Generate column mappings
    column_mappings = {}
    print("Generating column mappings (choosing best description from all banners):")
    
    for col_name in sorted_column_names:
        # Collect descriptions for this column from all banners
        col_descriptions = {}
        col_metadata = None
        
        for banner, data in banner_data.items():
            for col in data['Columns']:
                if col['name'] == col_name:
                    col_descriptions[banner] = col['description']
                    # Use winning banner's metadata
                    if banner == winning_banner:
                        col_metadata = {
                            'data_type': col['data_type'],
                            'is_key': col['is_key']
                        }
        
        # If column doesn't exist in winning banner, use first available
        if not col_metadata:
            for banner, data in banner_data.items():
                for col in data['Columns']:
                    if col['name'] == col_name:
                        col_metadata = {
                            'data_type': col['data_type'],
                            'is_key': col['is_key']
                        }
                        break
                if col_metadata:
                    break
        
        # Determine winning description for this column
        col_winning_banner, col_winning_desc = determine_best_description(col_descriptions)
        
        # Generate target name using winning description
        target_name = generate_target_name(
            col_winning_desc,
            abbreviations,
            stemmer,
            lemmatizer,
            combined_stopwords,
            missing_words,
            used_names,
            max_length=18,
            max_parts=3
        )
        used_names.add(target_name)
        
        # Show which banner won for this column
        winner_marker = f"[{col_winning_banner}]" if len(col_descriptions) > 1 else ""
        
        column_mappings[col_name] = {
            'target_name': target_name,
            'data_type': col_metadata['data_type'],
            'is_key': col_metadata['is_key'],
            'winning_description': col_winning_desc,
            'winning_banner': col_winning_banner,
            'banner_descriptions': col_descriptions
        }
        
        print(f"  {col_name:15} → {target_name:20} {winner_marker:10} ({col_winning_desc})")
    
    return {
        'winning_banner': winning_banner,
        'source_table': banner_data[winning_banner]['Table Name'],
        'source_table_description': winning_table_desc,
        'target_table': target_table,
        'column_mappings': column_mappings,
        'banner_data': banner_data
    }
