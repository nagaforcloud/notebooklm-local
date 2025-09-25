import json
import os
import re
from collections import defaultdict
import nltk
from config import NOTEBOOKS_DIR

# Download required NLTK data (run once)
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('punkt')
    nltk.download('averaged_perceptron_tagger')

# Try to download punkt_tab if needed
try:
    nltk.data.find('tokenizers/punkt_tab/english')
except LookupError:
    try:
        nltk.download('punkt_tab')
    except:
        pass  # Continue without punkt_tab if download fails

# Fallback to basic sentence splitting if NLTK fails
def basic_sent_tokenize(text):
    """Basic sentence tokenizer as fallback."""
    sentences = re.split(r'[.!?]+', text)
    return [s.strip() for s in sentences if s.strip()]

class KnowledgeGraphExtractor:
    def __init__(self):
        """Initialize the knowledge graph extractor with patterns."""
        # Patterns for extracting (subject, predicate, object) triples
        self.patterns = [
            # Subject Verb Object patterns
            r'([A-Za-z][^.]*?)\\s+(is|are|was|were|has|have|had|can|could|will|would|should)\\s+([A-Za-z][^.]*?)[.\\n]?',
            r'([A-Za-z][^.]*?)\\s+(causes|caused|leads to|results in|produces|generates|creates)\\s+([A-Za-z][^.]*?)[.\\n]?',
            r'([A-Za-z][^.]*?)\\s+(increases|decreases|reduces|enhances|improves|worsens)\\s+([A-Za-z][^.]*?)[.\\n]?',
            r'([A-Za-z][^.]*?)\\s+(depends on|relies on|requires|needs)\\s+([A-Za-z][^.]*?)[.\\n]?',
            r'([A-Za-z][^.]*?)\\s+(affects|impacts|influences)\\s+([A-Za-z][^.]*?)[.\\n]?',
            r'([A-Za-z][^.]*?)\\s+(raises|raises concerns about|addresses|discusses)\\s+([A-Za-z][^.]*?)[.\\n]?',
        ]
        
        # Verb patterns that indicate relationships
        self.predicate_verbs = {
            'causation': ['cause', 'causes', 'caused', 'lead to', 'leads to', 'result in', 'results in', 'produce', 'produces', 'generate', 'generates'],
            'change': ['increase', 'increases', 'decrease', 'decreases', 'reduce', 'reduces', 'enhance', 'enhances', 'improve', 'improves'],
            'dependency': ['require', 'requires', 'need', 'needs', 'depend on', 'depends on', 'rely on', 'relies on'],
            'impact': ['affect', 'affects', 'impact', 'impacts', 'influence', 'influences'],
            'relation': ['relate to', 'related to', 'associate with', 'associated with', 'connect to', 'connected to']
        }
    
    def extract_triples(self, text):
        """
        Extract (subject, predicate, object) triples from text using regex patterns.
        """
        triples = []
        
        # Split text into sentences
        try:
            sentences = sent_tokenize(text)
        except:
            # Fallback to basic sentence tokenization
            sentences = basic_sent_tokenize(text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence or len(sentence) < 10:  # Skip very short sentences
                continue
                
            # Try each pattern
            for pattern in self.patterns:
                matches = re.findall(pattern, sentence, re.IGNORECASE)
                for match in matches:
                    if len(match) == 3:
                        subject, predicate, obj = match
                        # Clean up the extracted entities
                        subject = self._clean_entity(subject)
                        predicate = self._clean_entity(predicate)
                        obj = self._clean_entity(obj)
                        
                        # Only add non-empty triples
                        if subject and predicate and obj:
                            triples.append({
                                's': subject,
                                'p': predicate,
                                'o': obj,
                                'sentence': sentence
                            })
        
        return triples
    
    def _clean_entity(self, entity):
        """
        Clean and normalize extracted entities.
        """
        # Remove extra whitespace
        entity = re.sub(r'\s+', ' ', entity.strip())
        
        # Remove leading/trailing articles
        entity = re.sub(r'^(the|a|an|The|A|An)\s+', '', entity)
        
        # Remove trailing punctuation
        entity = re.sub(r'[.,;:!?]+$', '', entity)
        
        return entity.strip()
    
    def extract_triples_pos(self, text):
        """
        Extract triples using POS tagging for more sophisticated extraction.
        """
        triples = []
        
        # Split into sentences
        try:
            sentences = sent_tokenize(text)
        except:
            # Fallback to basic sentence tokenization
            sentences = basic_sent_tokenize(text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence or len(sentence) < 10:
                continue
            
            try:
                # Tokenize and tag POS
                tokens = word_tokenize(sentence)
                pos_tags = pos_tag(tokens)
                
                # Look for patterns: Noun/Proper Noun + Verb + Noun/Proper Noun
                for i in range(len(pos_tags) - 2):
                    # Pattern: (Noun/Proper Noun) + (Verb) + (Noun/Proper Noun)
                    if (pos_tags[i][1] in ['NN', 'NNS', 'NNP', 'NNPS'] and 
                        pos_tags[i+1][1] in ['VB', 'VBD', 'VBG', 'VBN', 'VBP', 'VBZ'] and
                        pos_tags[i+2][1] in ['NN', 'NNS', 'NNP', 'NNPS']):
                        
                        subject = pos_tags[i][0]
                        verb = pos_tags[i+1][0]
                        obj = pos_tags[i+2][0]
                        
                        # Extend subject and object phrases
                        subject_phrase = self._extend_phrase(pos_tags, i, -1)
                        obj_phrase = self._extend_phrase(pos_tags, i+2, 1)
                        
                        triples.append({
                            's': self._clean_entity(subject_phrase),
                            'p': verb,
                            'o': self._clean_entity(obj_phrase),
                            'sentence': sentence
                        })
            except:
                # Skip sentences that cause POS tagging errors
                continue
        
        return triples
    
    def _extend_phrase(self, pos_tags, start_idx, direction):
        """
        Extend a phrase by including determiners, adjectives, etc.
        """
        phrase = [pos_tags[start_idx][0]]
        
        if direction == -1:  # Extend backwards
            idx = start_idx - 1
            while idx >= 0 and pos_tags[idx][1] in ['DT', 'JJ', 'JJR', 'JJS', 'NN', 'NNP']:
                phrase.insert(0, pos_tags[idx][0])
                idx -= 1
        else:  # Extend forwards
            idx = start_idx + 1
            while idx < len(pos_tags) and pos_tags[idx][1] in ['JJ', 'JJR', 'JJS', 'NN', 'NNS', 'NNP', 'NNPS']:
                phrase.append(pos_tags[idx][0])
                idx += 1
        
        return ' '.join(phrase)

class KnowledgeGraphManager:
    def __init__(self, notebook_id):
        """Initialize knowledge graph manager for a specific notebook."""
        self.notebook_id = notebook_id
        self.notebook_path = os.path.join(NOTEBOOKS_DIR, notebook_id)
        self.graph_file = os.path.join(self.notebook_path, "graph.json")
        self.extractor = KnowledgeGraphExtractor()
    
    def add_chunk_triples(self, chunk_text, chunk_id=None):
        """
        Extract and add triples from a text chunk to the knowledge graph.
        """
        # Extract triples using both methods
        regex_triples = self.extractor.extract_triples(chunk_text)
        pos_triples = self.extractor.extract_triples_pos(chunk_text)
        
        # Combine and deduplicate triples
        all_triples = regex_triples + pos_triples
        unique_triples = self._deduplicate_triples(all_triples)
        
        # Add chunk ID if provided
        for triple in unique_triples:
            if chunk_id:
                triple['chunk_id'] = chunk_id
        
        # Load existing triples
        existing_triples = self.load_graph()
        
        # Add new triples
        existing_triples.extend(unique_triples)
        
        # Save updated graph
        self.save_graph(existing_triples)
        
        return unique_triples
    
    def _deduplicate_triples(self, triples):
        """
        Remove duplicate triples based on subject, predicate, and object.
        """
        seen = set()
        unique_triples = []
        
        for triple in triples:
            key = (triple['s'].lower(), triple['p'].lower(), triple['o'].lower())
            if key not in seen:
                seen.add(key)
                unique_triples.append(triple)
        
        return unique_triples
    
    def load_graph(self):
        """
        Load the knowledge graph from file.
        """
        if os.path.exists(self.graph_file):
            try:
                with open(self.graph_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading graph: {e}")
                return []
        else:
            return []
    
    def save_graph(self, triples):
        """
        Save the knowledge graph to file.
        """
        # Create directory if it doesn't exist
        os.makedirs(self.notebook_path, exist_ok=True)
        
        try:
            with open(self.graph_file, 'w') as f:
                json.dump(triples, f, indent=2)
        except Exception as e:
            print(f"Error saving graph: {e}")
    
    def search_entity(self, entity):
        """
        Search for all triples related to a specific entity.
        """
        triples = self.load_graph()
        related_triples = []
        
        entity_lower = entity.lower()
        
        for triple in triples:
            if (entity_lower in triple['s'].lower() or 
                entity_lower in triple['o'].lower() or
                entity_lower == triple['p'].lower()):
                related_triples.append(triple)
        
        return related_triples
    
    def get_entities(self):
        """
        Get all unique entities (subjects and objects) in the graph.
        """
        triples = self.load_graph()
        entities = set()
        
        for triple in triples:
            entities.add(triple['s'])
            entities.add(triple['o'])
        
        return sorted(list(entities))
    
    def detect_contradictions(self):
        """
        Detect potential contradictions in the knowledge graph.
        """
        triples = self.load_graph()
        contradictions = []
        
        # Group triples by subject-object pairs
        so_pairs = defaultdict(list)
        for triple in triples:
            key = (triple['s'].lower(), triple['o'].lower())
            so_pairs[key].append(triple)
        
        # Check for contradictory predicates
        for (subject, obj), triple_list in so_pairs.items():
            if len(triple_list) > 1:
                predicates = [t['p'].lower() for t in triple_list]
                # Simple contradiction check: opposite verbs
                opposite_pairs = [
                    ('increase', 'decrease'),
                    ('increase', 'reduce'),
                    ('decrease', 'increase'),
                    ('reduce', 'increase'),
                    ('require', 'eliminate'),
                    ('support', 'oppose'),
                    ('agree', 'disagree')
                ]
                
                for pred1 in predicates:
                    for pred2 in predicates:
                        if pred1 != pred2:
                            for opp1, opp2 in opposite_pairs:
                                if (pred1 == opp1 and pred2 == opp2) or (pred1 == opp2 and pred2 == opp1):
                                    contradictions.append({
                                        'subject': subject,
                                        'object': obj,
                                        'contradictory_predicates': [pred1, pred2],
                                        'triples': triple_list
                                    })
                                    break
        
        return contradictions

# Global instance for current notebook
current_graph_manager = None

def get_graph_manager(notebook_id):
    """
    Get or create a graph manager for a notebook.
    """
    global current_graph_manager
    if current_graph_manager is None or current_graph_manager.notebook_id != notebook_id:
        current_graph_manager = KnowledgeGraphManager(notebook_id)
    return current_graph_manager