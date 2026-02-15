"""
Smart Phrase Library for Sign Language Recognition
Stores frequently used phrases and provides context-based suggestions
"""

import json
import os
from typing import List, Dict, Optional
from datetime import datetime
import asyncio
from collections import defaultdict
import re

from models import PhraseLibraryItem

class PhraseLibrary:
    """Smart phrase library with context-aware suggestions"""
    
    def __init__(self, storage_path: str = "phrases.json"):
        self.storage_path = storage_path
        self.phrases: Dict[str, PhraseLibraryItem] = {}
        self.categories = defaultdict(list)
        self.usage_stats = defaultdict(int)
        
    async def load_phrases(self):
        """Load phrases from storage"""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    
                for phrase_data in data.get('phrases', []):
                    phrase = PhraseLibraryItem(**phrase_data)
                    self.phrases[phrase.id or phrase.text] = phrase
                    self.categories[phrase.category].append(phrase.text)
                    self.usage_stats[phrase.text] = phrase.usage_count
                    
            except Exception as e:
                print(f"Error loading phrases: {e}")
        
        # Load default phrases if empty
        if not self.phrases:
            await self._load_default_phrases()
    
    async def save_phrases(self):
        """Save phrases to storage"""
        try:
            data = {
                'phrases': [
                    {
                        'id': phrase_id,
                        'text': phrase.text,
                        'category': phrase.category,
                        'confidence': phrase.confidence,
                        'usage_count': phrase.usage_count,
                        'created_at': phrase.created_at.isoformat() if phrase.created_at else None,
                        'last_used': phrase.last_used.isoformat() if phrase.last_used else None
                    }
                    for phrase_id, phrase in self.phrases.items()
                ],
                'last_updated': datetime.utcnow().isoformat()
            }
            
            with open(self.storage_path, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            print(f"Error saving phrases: {e}")
    
    async def add_phrase(self, text: str, category: str = "general", confidence: float = 0.0):
        """Add a new phrase to the library"""
        phrase_id = text.lower().replace(' ', '_')
        
        if phrase_id in self.phrases:
            # Update existing phrase
            self.phrases[phrase_id].usage_count += 1
            self.phrases[phrase_id].last_used = datetime.utcnow()
            if confidence > self.phrases[phrase_id].confidence:
                self.phrases[phrase_id].confidence = confidence
        else:
            # Create new phrase
            phrase = PhraseLibraryItem(
                id=phrase_id,
                text=text,
                category=category,
                confidence=confidence,
                usage_count=1,
                created_at=datetime.utcnow(),
                last_used=datetime.utcnow()
            )
            self.phrases[phrase_id] = phrase
            self.categories[category].append(text)
        
        self.usage_stats[text] += 1
        await self.save_phrases()
    
    async def get_phrases(self, limit: int = 50, category: Optional[str] = None) -> List[PhraseLibraryItem]:
        """Get phrases from the library"""
        phrases = list(self.phrases.values())
        
        if category:
            phrases = [p for p in phrases if p.category == category]
        
        # Sort by usage count and confidence
        phrases.sort(key=lambda x: (x.usage_count, x.confidence), reverse=True)
        
        return phrases[:limit]
    
    async def get_suggestions(self, context: str = "", limit: int = 5) -> List[Dict[str, any]]:
        """Get contextual phrase suggestions"""
        if not context:
            # Return most frequently used phrases
            phrases = await self.get_phrases(limit=limit)
            return [
                {
                    "text": phrase.text,
                    "category": phrase.category,
                    "confidence": phrase.confidence,
                    "usage_count": phrase.usage_count
                }
                for phrase in phrases
            ]
        
        # Context-based suggestions
        context_lower = context.lower()
        suggestions = []
        
        for phrase in self.phrases.values():
            score = self._calculate_relevance_score(phrase.text.lower(), context_lower)
            if score > 0:
                suggestions.append({
                    "text": phrase.text,
                    "category": phrase.category,
                    "confidence": phrase.confidence,
                    "usage_count": phrase.usage_count,
                    "relevance_score": score
                })
        
        # Sort by relevance and usage
        suggestions.sort(key=lambda x: (x["relevance_score"], x["usage_count"]), reverse=True)
        
        return suggestions[:limit]
    
    def _calculate_relevance_score(self, phrase: str, context: str) -> float:
        """Calculate relevance score between phrase and context"""
        # Simple scoring based on word overlap and similarity
        phrase_words = set(phrase.split())
        context_words = set(context.split())
        
        # Exact match
        if phrase in context or context in phrase:
            return 1.0
        
        # Word overlap
        overlap = len(phrase_words.intersection(context_words))
        if overlap > 0:
            return overlap / max(len(phrase_words), len(context_words))
        
        # Partial word matching
        for p_word in phrase_words:
            for c_word in context_words:
                if p_word in c_word or c_word in p_word:
                    return 0.3
        
        return 0.0
    
    async def _load_default_phrases(self):
        """Load default common sign language phrases"""
        default_phrases = [
            # Greetings
            ("hello", "greetings", 90),
            ("good morning", "greetings", 85),
            ("good afternoon", "greetings", 85),
            ("good evening", "greetings", 85),
            ("goodbye", "greetings", 90),
            ("see you later", "greetings", 80),
            ("nice to meet you", "greetings", 85),
            
            # Basic needs
            ("please", "basic", 95),
            ("thank you", "basic", 95),
            ("you're welcome", "basic", 90),
            ("excuse me", "basic", 90),
            ("sorry", "basic", 90),
            ("help", "basic", 95),
            ("yes", "basic", 100),
            ("no", "basic", 100),
            
            # Questions
            ("what", "questions", 95),
            ("where", "questions", 95),
            ("when", "questions", 95),
            ("who", "questions", 95),
            ("why", "questions", 95),
            ("how", "questions", 95),
            ("what time", "questions", 90),
            ("how much", "questions", 90),
            
            # Family
            ("mother", "family", 85),
            ("father", "family", 85),
            ("sister", "family", 85),
            ("brother", "family", 85),
            ("family", "family", 90),
            ("child", "family", 80),
            
            # Food
            ("eat", "food", 90),
            ("drink", "food", 90),
            ("water", "food", 95),
            ("food", "food", 95),
            ("hungry", "food", 85),
            ("thirsty", "food", 85),
            
            # Emotions
            ("happy", "emotions", 85),
            ("sad", "emotions", 85),
            ("angry", "emotions", 80),
            ("tired", "emotions", 85),
            ("excited", "emotions", 80),
            ("worried", "emotions", 80),
            
            # Common actions
            ("go", "actions", 90),
            ("come", "actions", 90),
            ("sit", "actions", 85),
            ("stand", "actions", 85),
            ("walk", "actions", 85),
            ("run", "actions", 80),
            ("stop", "actions", 90),
            ("wait", "actions", 85),
            
            # Numbers (basic)
            ("one", "numbers", 95),
            ("two", "numbers", 95),
            ("three", "numbers", 95),
            ("four", "numbers", 95),
            ("five", "numbers", 95),
            ("ten", "numbers", 90),
            
            # Time
            ("today", "time", 90),
            ("tomorrow", "time", 90),
            ("yesterday", "time", 90),
            ("now", "time", 95),
            ("later", "time", 85),
            ("morning", "time", 85),
            ("afternoon", "time", 85),
            ("evening", "time", 85),
            ("night", "time", 85),
        ]
        
        for text, category, confidence in default_phrases:
            await self.add_phrase(text, category, confidence)
    
    async def search_phrases(self, query: str, category: Optional[str] = None) -> List[PhraseLibraryItem]:
        """Search phrases by text"""
        query_lower = query.lower()
        results = []
        
        for phrase in self.phrases.values():
            if category and phrase.category != category:
                continue
                
            if query_lower in phrase.text.lower():
                results.append(phrase)
        
        # Sort by relevance and usage
        results.sort(key=lambda x: (x.usage_count, x.confidence), reverse=True)
        
        return results
    
    async def get_categories(self) -> List[str]:
        """Get all available categories"""
        return list(self.categories.keys())
    
    async def get_stats(self) -> Dict[str, any]:
        """Get library statistics"""
        return {
            "total_phrases": len(self.phrases),
            "categories": len(self.categories),
            "most_used": sorted(self.usage_stats.items(), key=lambda x: x[1], reverse=True)[:10],
            "category_counts": {cat: len(phrases) for cat, phrases in self.categories.items()}
        }
