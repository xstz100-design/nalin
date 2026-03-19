# coding: utf-8
# -*- coding: utf-8 -*-

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import sys
import io

# 配置编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

class UserProfile(BaseModel):
    """
    Stores a dynamic profile of the chat partner, updated by agents.
    """
    name: Optional[str] = Field(None, description="Client's name")
    email: Optional[str] = Field(None, description="Client's email ID")
    phone_number: Optional[str] = Field(None, description="Client's phone number")
    location: Optional[str] = Field(None, description="Client's geographical location (state/country)")
    city: Optional[str] = Field(None, description="Client's city")
    industry: Optional[str] = Field(None, description="Client's business industry")
    business: Optional[str] = Field(None, description="Client's business details or company name")
    export_status: Optional[str] = Field(None, description="Client's export situation (e.g., 'local only', 'neighboring countries')")
    own_brand: Optional[bool] = Field(None, description="Whether the client has their own brand")
    interest_in_exhibition: Optional[str] = Field(None, description="Client's interest level or specific areas in the exhibition")
    relationship_status: str = Field("initial_contact", description="Current stage of relationship (e.g., 'initial_contact', 'ice_broken', 'information_gathered', 'friendly', 'ambiguous')")
    last_interaction_summary: Optional[str] = Field(None, description="Summary of the last conversation turn")
    # Additional fields for compatibility
    trust_level: int = Field(0, description="Trust level (0-100)")
    conversation_stage: Optional[str] = Field(None, description="Current stage in conversation")
    interests: Optional[Dict[str, Any]] = Field(None, description="Client's interests")
    disinterested_events: list[str] = Field([], description="List of events the client has explicitly shown disinterest in.")
    interested_topics: list[str] = Field([], description="List of topics the client has shown interest in.")

    def update_profile(self, new_data: Dict[str, Any]):
        """Updates the profile with new information."""
        for key, value in new_data.items():
            if hasattr(self, key) and value is not None:
                if key == "disinterested_events" and isinstance(value, list):
                    setattr(self, key, list(set(getattr(self, key) + value)))  # Add and deduplicate
                elif key == "interested_topics" and isinstance(value, list):
                    setattr(self, key, list(set(getattr(self, key) + value)))  # Add and deduplicate
                else:
                    setattr(self, key, value)
        # print(f"User profile updated: {self.model_dump_json(indent=2)}") # disable for now to avoid verbose logs

# Example usage (for testing/demonstration)
if __name__ == "__main__":
    profile = UserProfile()
    profile.update_profile({"name": "Chacko Mathew", "email": "info@sunvoice.in", "location": "Delhi"})
    print(profile.name) # Output: Chacko Mathew
    profile.update_profile({"industry": "Speaker Manufacturing", "relationship_status": "information_gathered", "disinterested_events": ["DigiTech ASEAN Thailand 2025"]})
    print(profile.relationship_status) # Output: information_gathered
    print(profile.disinterested_events) # Output: ['DigiTech ASEAN Thailand 2025']
    profile.update_profile({"disinterested_events": ["Another Event"]})
    print(profile.disinterested_events) # Output: ['DigiTech ASEAN Thailand 2025', 'Another Event'] (order may vary)
    profile.update_profile({"interested_topics": ["AI", "Events"]})
    print(profile.interested_topics)
    profile.update_profile({"interested_topics": ["Technology"]})
    print(profile.interested_topics)
