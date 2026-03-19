# Customer Information Preload System - Quick Start

## 📋 Overview

The customer information preload system allows you to pre-set known customer information and event context before creating a Nalin session. This enables Nalin to:

1. ✅ Use personalized greetings (e.g., "Hi Rajesh!" instead of "Hello!")
2. ✅ Avoid repeatedly asking for known information (name, company, industry, etc.)
3. ✅ Adjust conversation strategy based on event type
4. ✅ Reference previously sent invitations

## 🚀 Quick Start

### Basic Usage: Using Preset Templates

```python
from aworld.examples.nalin_chatbot.customer_preload import PreloadTemplates
from aworld.examples.nalin_chatbot.multi_user_manager import MultiUserSessionManager

# 1. Create preload configuration (using template)
preload_config = PreloadTemplates.digitech_tech_company(
    user_id="customer_001",
    name="Rajesh Kumar",
    company="TechVision India",
    email="rajesh@techvision.in"
)

# 2. Create session manager
manager = MultiUserSessionManager()

# 3. Create session using preload configuration
session_id = await manager.create_session(
    user_id="customer_001",
    preload_config=preload_config  # 🔥 Key parameter
)

# 4. Nalin will automatically use the preset opening message:
# "Hi Rajesh Kumar! 😊 I'm Nalin from Bangkok. 
#  I sent you our DigiTech ASEAN Thailand 2025 invitation earlier,
#  did you get a chance to check it out?"
```

## 📦 Preset Templates

The system provides 3 commonly used templates:

### 1️⃣ DigiTech Exhibition Template
```python
config = PreloadTemplates.digitech_tech_company(
    user_id="customer_001",
    name="Rajesh Kumar",          # Optional
    company="TechVision India",   # Optional
    email="rajesh@tech.in"        # Optional
)
```

**Applicable Scenarios**:
- DigiTech ASEAN exhibition invitation
- Tech industry customers
- B2B business events

**Generated Opening Messages**:
- With name: "Hi [Name]! 😊 I'm Nalin... I sent you our DigiTech invitation..."
- With company: "Hello! We sent an email to [Company] about DigiTech..."
- Minimal info: "Hi! We sent you information about DigiTech ASEAN..."

### 2️⃣ Wedding Customer Template
```python
config = PreloadTemplates.wedding_customer(
    user_id="wedding_001",
    name="Priya",                  # Optional
    wedding_date="March 15, 2026"  # Optional
)
```

**Applicable Scenarios**:
- Wedding floral decoration
- Instagram/social media potential customers
- B2C personal services

**Generated Opening Message**:
"Hi [Name]! 😊 I'm Nalin, I run a flower business in Bangkok 🌸 We also help organize events."

### 3️⃣ Cold Outreach Template
```python
config = PreloadTemplates.cold_outreach(
    user_id="cold_001",
    industry="E-commerce",  # Optional
    source="LinkedIn"       # Optional
)
```

**Applicable Scenarios**:
- LinkedIn cold outreach
- Minimal customer information
- First-time contact

**Generated Opening Message**:
"Hello! I'm Nalin from Bangkok 😊 I run a flower business and help organize events."

## 🎯 Fully Custom Configuration

If preset templates are not enough, you can fully customize:

```python
from aworld.examples.nalin_chatbot.customer_preload import (
    CustomerPreloadConfig,
    CustomerKnownInfo,
    EventContext,
    EventType,
    OpeningStrategy
)

# Custom customer information
customer_info = CustomerKnownInfo(
    user_id="amit_corp",
    name="Amit Patel",
    company_name="Global Innovations Ltd",
    industry="Manufacturing",
    city="Mumbai",
    email="amit@globalinnovations.com",
    job_title="CEO",
    known_interests=["Technology", "Export"],
    source="LinkedIn"
)

# Custom event information
event_context = EventContext(
    event_type=EventType.CORPORATE_EVENT,
    event_name="Bangkok Tech Summit 2025",
    event_date="December 10-12, 2025",
    event_location="Queen Sirikit Convention Center",
    event_description="Connecting Asian manufacturers with technology",
    target_industries=["Manufacturing", "Technology"],
    key_features=[
        "Live product demos",
        "One-on-one business matching",
        "Export strategy workshops"
    ],
    invitation_sent_date="2025-10-15",
    invitation_method="email"
)

# Combine into complete configuration
config = CustomerPreloadConfig(
    customer_info=customer_info,
    event_context=event_context,
    opening_strategy=OpeningStrategy.PROFESSIONAL_DIRECT,
    mention_previous_invitation=True,
    skip_name_question=True,
    skip_industry_question=True,
    personalization_level="high"
)

# Use custom configuration
session_id = await manager.create_session(
    user_id="amit_corp",
    preload_config=config
)
```

## 🔧 Configuration Options Details

### CustomerKnownInfo (Known Customer Information)

| Field | Type | Description | Example |
|------|------|------|------|
| `user_id` | str | Unique customer ID (required) | "customer_001" |
| `name` | str | Customer name | "Rajesh Kumar" |
| `email` | str | Customer email | "rajesh@tech.in" |
| `phone` | str | Customer phone | "+91 98765 43210" |
| `city` | str | City | "Mumbai" |
| `country` | str | Country | "India" |
| `company_name` | str | Company name | "TechVision India" |
| `industry` | str | Industry | "Technology" |
| `job_title` | str | Job title | "CEO" |
| `known_interests` | list | Known interests | ["AI", "Export"] |
| `source` | str | Customer source | "LinkedIn" |

### EventContext (Event Context)

| Field | Type | Description | Example |
|------|------|------|------|
| `event_type` | EventType | Event type | EventType.DIGITECH_ASEAN |
| `event_name` | str | Event name | "DigiTech ASEAN 2025" |
| `event_date` | str | Event date | "November 19-21, 2025" |
| `event_location` | str | Event location | "IMPACT Centre, Bangkok" |
| `target_industries` | list | Target industries | ["Tech", "IT"] |
| `key_features` | list | Event highlights | ["Int'l speakers", "Networking"] |
| `invitation_sent_date` | str | Invitation sent date | "2025-10-15" |

### CustomerPreloadConfig (Strategy Configuration)

| Field | Type | Description | Default |
|------|------|------|--------|
| `opening_strategy` | OpeningStrategy | Opening strategy | WARM_PERSONALIZED |
| `skip_name_question` | bool | Skip name question | True (if name known) |
| `skip_industry_question` | bool | Skip industry question | True (if industry known) |
| `mention_previous_invitation` | bool | Mention invitation | True |
| `personalization_level` | str | Personalization level | "high" |

## 📊 Batch Import Customers

Bulk import customers from CRM system:

```python
# Simulate CRM data
crm_customers = [
    {"user_id": "001", "name": "Vikram", "company": "Delhi Tech", "email": "v@dt.in"},
    {"user_id": "002", "name": "Sunita", "company": "BLR Solutions", "email": "s@blr.com"},
    {"user_id": "003", "name": "Arjun", "company": "Mumbai Inno", "email": "a@mi.in"},
]

manager = MultiUserSessionManager()

for customer in crm_customers:
    # Create preload config for each customer
    preload_config = PreloadTemplates.digitech_tech_company(
        user_id=customer["user_id"],
        name=customer["name"],
        company=customer["company"],
        email=customer["email"]
    )
    
    # Create session
    session_id = await manager.create_session(
        user_id=customer["user_id"],
        preload_config=preload_config
    )
    
    print(f"✓ {customer['name']} - {session_id}")
```

## 🧠 Nalin's Smart Behavior

With preload enabled, Nalin will:

### ✅ Auto-Skip Known Questions

**Without preload**:
```
Nalin: Hi! What's your name?
User: Rajesh
Nalin: Nice to meet you Rajesh! What company do you work for?
User: TechVision India
```

**With preload**:
```
Nalin: Hi Rajesh Kumar! 😊 I sent you our DigiTech invitation earlier, 
       did you get a chance to check it out?
User: Yes, I got it!
Nalin: Great! What aspect interests you most - the speakers or networking?
(Goes directly into event details, no need to repeat asking for name and company)
```

### ✅ Personalized Opening Strategy

Auto-adjusts based on known information level:

| Known Info | Opening Strategy | Example |
|---------|---------|------|
| Name + Invitation | Warm personalized | "Hi Rajesh! I sent you our DigiTech invitation..." |
| Company + Email | Professional direct | "Hello! We sent an email to TechVision about..." |
| Industry only | Event focused | "Hi! We're inviting Tech companies to DigiTech..." |
| No info | Casual friendly | "Hello! I'm Nalin from Bangkok 😊" |

### ✅ Director Context Override

Director will receive the following context to avoid repetitive questions:

```json
{
  "known_customer_info": {
    "name": "Rajesh Kumar",
    "company": "TechVision India",
    "industry": "Technology",
    "email": "rajesh@tech.in"
  },
  "skip_questions": {
    "name": true,        // Don't ask for name again
    "industry": true,    // Don't ask for industry again
    "company": true      // Don't ask for company again
  },
  "conversation_hints": {
    "can_mention_previous_email": true,
    "should_focus_on_event": true,
    "personalization_level": "high"
  }
}
```

## 💡 Usage Suggestions

### 1. When to Use Preload?

**Should Use**:
- ✅ Importing customers from CRM system
- ✅ Follow-up after email marketing campaigns
- ✅ Specific event invitations (exhibitions, weddings, etc.)
- ✅ LinkedIn/social media potential customers
- ✅ Customers with historical interaction records

**Can Skip**:
- ❌ Completely unknown random visitors
- ❌ Real-time website chat (no historical data)
- ❌ Test/demo scenarios

### 2. Information Accuracy is Important

**Wrong preload is worse than no preload**:
```python
# ❌ Wrong example: name spelled incorrectly
preload_config = PreloadTemplates.digitech_tech_company(
    name="Rajesh Kummar",  # Misspelled!
    ...
)
# Nalin will say: "Hi Rajesh Kummar!" → Customer will feel unprofessional

# ✅ Correct approach: don't preset uncertain information
preload_config = PreloadTemplates.digitech_tech_company(
    name=None,  # Leave empty if uncertain
    company="TechVision India",  # Only fill in confirmed info
    ...
)
```

### 3. Choose Template Based on Source

| Customer Source | Recommended Template | Reason |
|---------|---------|------|
| CRM Database | digitech_tech_company | Complete info, B2B scenario |
| Instagram DM | wedding_customer | Personal customer, casual friendly |
| LinkedIn cold outreach | cold_outreach | Minimal info, needs ice breaking |
| Email reply | Custom EventContext | Customize based on email subject |

## 🎮 Run Example Code

View complete demo examples:

```bash
# Run all scenario demos
python aworld/examples/nalin_chatbot/demo_customer_preload.py

# Contains 4 scenarios:
# 1. DigiTech Exhibition - Known customer info
# 2. Wedding Floral Decoration - Instagram customer
# 3. Custom Corporate Event - Fully customized
# 4. Batch Customer Import - CRM bulk import
```

## 🔍 FAQ

### Q1: What if customer info is updated during conversation?
A: UserProfile will auto-update. Preload only affects opening and initial strategy, Nalin will learn new info normally afterward.

### Q2: Can preload config be modified mid-session?
A: Cannot modify preload_config after session creation, but can directly update `chatbot.preloaded_director_context`.

### Q3: How to verify preload is working?
A: Check session metadata:
```python
session = await manager.get_session(session_id)
print(session.metadata.get('preload_config'))
```

### Q4: Does preload affect performance?
A: No. Preload only sets initial data, no runtime overhead.

## 📚 Related Files

- `customer_preload.py` - Preload system core code
- `multi_user_manager.py` - Session manager (supports preload)
- `demo_customer_preload.py` - Complete demo examples
- `user_profile_model.py` - User profile model

## 🎉 Summary

The customer information preload system makes Nalin smarter:

1. ✅ **Personalized**: Uses customer name and company
2. ✅ **Efficient**: Avoids repeating questions for known info
3. ✅ **Professional**: References previous emails/invitations
4. ✅ **Flexible**: Supports preset templates and full customization
5. ✅ **Easy to Use**: Just pass preload_config to create_session

Start using preload to make Nalin's conversations more natural and professional! 🚀
