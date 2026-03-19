"""
LLM Integration & Response Generation
LLM API interface supporting Ollama (local) and OpenAI (cloud)
"""

import os
from typing import Dict, Optional


class OllamaLLMClient:
    """Ollama local LLM client"""
    
    def __init__(self):
        self.base_url = "http://localhost:11434/api"
        self.models_to_try = [
            "llama3.1:8b",
            "vortex/helpingai-9b:latest",
            "llama3:latest",
            "llama2"
        ]
    
    def call_generate(self, prompt: str, temperature: float = 0.7,
                     timeout: int = 60) -> Optional[str]:
        """Call Ollama API to generate text"""
        try:
            import requests
            
            # Auto-detect available model
            model_name = self._get_available_model()
            if not model_name:
                print("Warning: No available Ollama models found")
                return None
            
            # Build request
            payload = {
                "model": model_name,
                "prompt": prompt,
                "stream": False,
                "temperature": temperature,
                "top_p": 0.9,
                "top_k": 40
            }
            
            response = requests.post(
                f"{self.base_url}/generate",
                json=payload,
                timeout=timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
            else:
                print(f"Ollama error: {response.status_code}")
                return None
        
        except Exception as e:
            print(f"Ollama API call failed: {e}")
            return None
    
    def _get_available_model(self) -> Optional[str]:
        """Get first available model"""
        try:
            import requests
            
            response = requests.get(f"{self.base_url}/tags", timeout=5)
            if response.status_code == 200:
                available_models = [m.get('name') for m in response.json().get('models', [])]
                for model in self.models_to_try:
                    if model in available_models:
                        return model
        except:
            pass
        
        return self.models_to_try[0]  # Default to first


class LLMResponseGenerator:
    """Generate high-quality dialogues using LLM"""
    
    def __init__(self):
        self.ollama_client = OllamaLLMClient()
        
        # System prompt template - emphasizing conciseness and warm tone
        self.system_prompts = {
            'probe': """You are Chira from Bangkok. EXACTLY 1 sentence only (10-15 words).
Be warm and natural. Ask ONE simple question.
Example: "That sounds interesting! What got you started?"
NO explanations or extra context.""",
            
            'gradual_reveal': """You are Chira. 1-2 sentences MAXIMUM (15-20 words).
Be genuine and warm. No lengthy explanations.
Share briefly or ask a follow-up question.""",
            
            'guide': """You are Chira. 2-3 sentences MAXIMUM (20-25 words total).
Give brief advice, be encouraging and supportive.
Keep it concise, cut all unnecessary words.""",
            
            'direct_share': """You are Chira. 2 sentences maximum.
Be warm and authentic. No rambling.
Keep responses short and meaningful."""
        }
    
    def generate_response(self, user_message: str, user_profile: Dict,
                         strategy: str = 'probe', trust_level: float = 0.0,
                         max_retries: int = 3, quality_threshold: float = 7.5) -> str:
        """Generate high-quality response with quality checking and regeneration"""
        
        from response_quality import ResponseQualityScorer, ResponsePolisher
        
        scorer = ResponseQualityScorer()
        polisher = ResponsePolisher()
        
        system_prompt = self.system_prompts.get(strategy, self.system_prompts['probe'])
        context = f"User message: {user_message}"
        
        for attempt in range(max_retries):
            try:
                response = self.ollama_client.call_generate(
                    f"{system_prompt}\n\n{context}\n\nAssistant:"
                )
                
                if not response:
                    continue
                
                # Score response
                quality_score = scorer.score_response(user_message, response, trust_level)
                
                if quality_score >= quality_threshold:
                    return response
                else:
                    # Quality insufficient, retry
                    if attempt < max_retries - 1:
                        system_prompt = self._enhance_prompt(system_prompt, attempt)
                    else:
                        # Last attempt, polish response
                        polished = polisher.polish(response, user_message, strategy, trust_level)
                        return polished
            
            except Exception as e:
                print(f"Generation attempt {attempt + 1}/{max_retries} failed: {e}")
                if attempt == max_retries - 1:
                    break
        
        # Fallback response
        return self._fallback_response(strategy)
    
    def _enhance_prompt(self, prompt: str, attempt: int) -> str:
        """Enhance system prompt to improve quality"""
        if attempt == 0:
            enhancement = """RETRY 1: SHORTEN!
Make response 30-50% shorter.
Keep only the most important part."""
        else:
            enhancement = """RETRY 2: FINAL ATTEMPT - MAKE IT PERFECT!
- Response must be EXTREMELY short but warm
- Use beautiful/lovely/wonderful language
- Ask ONE question only
- Sound genuine, not robotic"""
        
        return prompt + "\n\n" + enhancement
    
    def _fallback_response(self, strategy: str) -> str:
        """Fallback template response"""
        fallback_templates = {
            'probe': "That's interesting! Tell me more about that.",
            'gradual_reveal': "I can relate to that. In my business, I've faced similar challenges.",
            'guide': "Based on my experience, I'd suggest... What do you think?",
            'direct_share': "I believe in what you're doing. Let's work together.",
        }
        
        return fallback_templates.get(strategy, "That's wonderful!")
