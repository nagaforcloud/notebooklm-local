import re
from typing import List


def plan_query(query: str, available_docs: List[str]) -> List[str]:
    """
    Break complex queries into sub-queries for retrieval
    Example:
      Input: "Compare Smith (2020) and Lee (2023) on AI ethics"
      Output: [
        "Find Smith's views on AI ethics",
        "Find Lee's views on AI ethics"
      ]
    """
    # Clean the query
    query = query.strip()
    if not query:
        return []
    
    # Look for patterns that suggest multi-hop reasoning is needed
    sub_queries = []
    
    # Pattern 1: Compare/contrast patterns
    compare_patterns = [
        r'compare\s+(.*?)\s+and\s+(.*?)(?:\s+on\s+(.*?))',
        r'contrast\s+(.*?)\s+and\s+(.*?)(?:\s+on\s+(.*?))',
        r'(.*?)\s+vs\s+(.*?)(?:\s+on\s+(.*?))',
        r'(.*?)\s+versus\s+(.*?)(?:\s+on\s+(.*?))'
    ]
    
    for pattern in compare_patterns:
        matches = re.search(pattern, query, re.IGNORECASE)
        if matches:
            part1, part2 = matches.group(1), matches.group(2)
            topic = matches.group(3) if len(matches.groups()) > 2 and matches.group(3) else ""
            
            if topic:
                sub_queries = [
                    f"Find {part1}'s views on {topic}",
                    f"Find {part2}'s views on {topic}"
                ]
            else:
                sub_queries = [
                    f"Find information about {part1}",
                    f"Find information about {part2}"
                ]
            break
    
    # Pattern 2: Multi-entity patterns (find X and Y)
    if not sub_queries:
        and_patterns = [
            r'(.*?)\s+and\s+(.*?)(?:\s+.*?relationship|\s+.*?connection|\s+.*?differences|\s+.*?similarities)',
            r'both\s+(.*?)\s+and\s+(.*?)',
            r'(.*?)\s+(?:with|about|regarding)\s+(.*?)(?:\s+and|\s+vs)'
        ]
        
        for pattern in and_patterns:
            matches = re.search(pattern, query, re.IGNORECASE)
            if matches and len(matches.groups()) >= 2:
                part1, part2 = matches.group(1), matches.group(2)
                # Check if these are likely to be different entities
                if part1.lower() != part2.lower():
                    sub_queries = [
                        f"Find information about {part1}",
                        f"Find information about {part2}"
                    ]
                    break
    
    # Pattern 3: "X and Y and Z" patterns
    if not sub_queries:
        and_list_match = re.search(r'(.+?)\s+and\s+(.+?)\s+and\s+(.+?)(?:\s|,|\.|$)', query, re.IGNORECASE)
        if and_list_match:
            part1, part2, part3 = and_list_match.group(1), and_list_match.group(2), and_list_match.group(3)
            sub_queries = [
                f"Find information about {part1}",
                f"Find information about {part2}",
                f"Find information about {part3}"
            ]
    
    # Pattern 4: Conjunction patterns with potential document names
    if not sub_queries:
        # Check for patterns like "X from Smith and Y from Johnson"
        doc_patterns = re.findall(r'(.+?)\s+from\s+([^.]+?)(?=\s+and\s+|$|,)', query, re.IGNORECASE)
        if len(doc_patterns) >= 2:
            sub_queries = [f"Find {topic} from {author}" for topic, author in doc_patterns]
    
    # Pattern 5: Temporal patterns (before/after, chronological)
    if not sub_queries:
        temporal_patterns = [
            r'(.*?)\s+(?:before|after|during|in\s+\d{4})\s+(.*?)',
            r'(?:before|after|during|in\s+\d{4})\s+(.*?)\s+(?:and|with)\s+(.*?)'
        ]
        
        for pattern in temporal_patterns:
            matches = re.search(pattern, query, re.IGNORECASE)
            if matches and len(matches.groups()) >= 2:
                part1, part2 = matches.group(1), matches.group(2)
                if part1.lower() != part2.lower():
                    sub_queries = [
                        f"Find information about {part1}",
                        f"Find information about {part2}"
                    ]
                    break
    
    # Pattern 6: Author-specific patterns (the example from docstring)
    if not sub_queries:
        author_pattern = r'(\w+\s+\(\d{4}\))\s+and\s+(\w+\s+\(\d{4}\))'
        matches = re.findall(author_pattern, query, re.IGNORECASE)
        if len(matches) >= 2:
            authors = [match for match in matches]
            # Extract just the names without years for the sub-queries
            clean_authors = []
            for author_match in authors:
                # Extract the name part (first word) from author-year pattern
                name_match = re.search(r'(\w+)', author_match)
                if name_match:
                    clean_authors.append(name_match.group(1))
            
            # Find the topic/subject of the query
            topic_match = re.search(r'on\s+(.*?)(?:$|\?|\.|,)', query, re.IGNORECASE)
            if topic_match:
                topic = topic_match.group(1).strip()
                sub_queries = [
                    f"Find {author}'s views on {topic}" for author in clean_authors
                ]
    
    # Pattern 7: General multi-topic patterns
    if not sub_queries:
        # Check for questions that might have multiple components
        multi_topic_patterns = [
            r'what.*?(?:and|with|compared to).*?',
            r'how.*?(?:and|with|compared to).*?',
            r'why.*?(?:and|with|compared to).*?'
        ]
        
        for pattern in multi_topic_patterns:
            if re.search(pattern, query, re.IGNORECASE):
                # Split by common conjunctions
                parts = re.split(r'\s+(?:and|vs\.?|versus|compared to|with|while)\s+', query, flags=re.IGNORECASE)
                if len(parts) > 1:
                    # Only create sub-queries if the parts seem meaningful
                    meaningful_parts = [part.strip() for part in parts if len(part.strip()) > 3]
                    if len(meaningful_parts) > 1:
                        sub_queries = [f"Find information about {part}" for part in meaningful_parts]
                        break
    
    # Ensure we don't return empty or redundant sub-queries
    if sub_queries:
        # Filter out empty queries and deduplicate while preserving order
        seen = set()
        filtered_sub_queries = []
        for sq in sub_queries:
            if sq and sq not in seen:
                seen.add(sq)
                filtered_sub_queries.append(sq)
        sub_queries = filtered_sub_queries
    
    # If no specific pattern matched, return the original query as a single sub-query
    if not sub_queries:
        return [query]
    
    return sub_queries