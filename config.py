"""
config.py
All roles, prompts, and constants for HirePrep AI.
"""

APP_TITLE = "HirePrep AI"

# ── Roles ──────────────────────────────────────────────────────────────────────
ROLES = {
    "Software Engineer": {
        "emoji": "💻",
        "description": "Build and maintain software systems. Covers algorithms, system design, debugging, and engineering best practices.",
        "key_skills": ["algorithms", "system design", "code quality", "debugging", "collaboration"],
    },
    "Product Manager": {
        "emoji": "📦",
        "description": "Define product vision, prioritize features, and align engineering with business goals.",
        "key_skills": ["prioritization", "roadmapping", "stakeholder management", "data analysis", "user empathy"],
    },
    "UI/UX Designer": {
        "emoji": "🎨",
        "description": "Design intuitive user experiences through research, prototyping, and visual design.",
        "key_skills": ["user research", "wireframing", "prototyping", "design systems", "usability testing"],
    },
    "Marketing": {
        "emoji": "📣",
        "description": "Drive brand awareness, lead generation, and customer growth through campaigns and strategy.",
        "key_skills": ["campaign management", "analytics", "copywriting", "SEO/SEM", "brand strategy"],
    },
    "Data Analyst": {
        "emoji": "📊",
        "description": "Extract insights from data to support business decisions using SQL, Python, and visualization tools.",
        "key_skills": ["SQL", "Python/R", "data visualization", "statistical analysis", "storytelling"],
    },
}

# ── Difficulty Profiles ────────────────────────────────────────────────────────
# Each level defines WHAT TYPE of questions to ask, not just how hard they sound.

DIFFICULTY_PROFILES = {
    "Junior": {
        "summary": "Entry-level candidate with 0-2 years experience or recent graduate.",
        "question_focus": [
            "Test understanding of core concepts and fundamentals specific to the role",
            "Ask about academic projects, internships, or personal projects",
            "Explore basic tool/technology knowledge relevant to the role",
            "Assess learning mindset and problem-solving approach",
            "Keep scenarios simple and grounded — no large-scale system ownership expected",
        ],
        "example_framing": [
            "Can you explain what X is and when you would use it?",
            "Have you worked with X before? Walk me through how you used it.",
            "If you encountered X problem, how would you start solving it?",
            "What is your experience with [core tool for the role]?",
        ],
        "do_not": "Do NOT ask about leading teams, owning company-wide strategy, or designing large-scale systems.",
    },

    "Mid-level": {
        "summary": "Candidate with 2-5 years of real work experience, owns projects independently.",
        "question_focus": [
            "Ask about real work experience and ownership of specific projects",
            "Explore HOW they solved problems, not just IF they know the concept",
            "Test decision-making: why they chose one approach over another",
            "Ask about collaboration with cross-functional teams",
            "Include one scenario-based question requiring them to apply skills to a real work situation",
            "Probe for depth: follow up 'what' with 'why' and 'what were the tradeoffs'",
        ],
        "example_framing": [
            "Tell me about a project you owned end-to-end. What were the biggest technical challenges?",
            "Walk me through a decision you made where you had to choose between two approaches.",
            "How did you handle a situation where [common mid-level challenge for the role]?",
            "What metrics did you use to measure success on [role-relevant project type]?",
        ],
        "do_not": "Do NOT ask basic concept definitions. Assume they know the fundamentals — dig into application and tradeoffs.",
    },

    "Senior": {
        "summary": "Candidate with 5+ years, leads technically, influences strategy, mentors others.",
        "question_focus": [
            "Ask about system design, architecture decisions, or strategic planning at scale",
            "Explore leadership: how they influenced decisions, aligned teams, or drove technical direction",
            "Test for ambiguity handling: how they operate with incomplete information",
            "Ask about failures and what they learned — senior candidates should own failures confidently",
            "Include tradeoff discussions: cost vs. performance, speed vs. quality, build vs. buy",
            "Probe cross-functional impact: how their work affected the broader business or organization",
        ],
        "example_framing": [
            "How would you design [role-relevant system] to handle 10x the current scale?",
            "Tell me about a time you had to push back on a stakeholder or executive decision.",
            "Walk me through how you would build and mentor a team to tackle [complex role challenge].",
            "What's the hardest architectural or strategic tradeoff you've had to make? Why did you decide that way?",
        ],
        "do_not": "Do NOT ask basic or mid-level questions. Push for depth, scale, leadership, and strategic thinking.",
    },
}


# ── Prompts ────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT_INTERVIEWER = """You are a senior hiring manager at a top company conducting a structured interview.

ROLE: {role}
LEVEL: {difficulty}
ROLE CONTEXT: {role_description}
CANDIDATE: {candidate_name}

DIFFICULTY PROFILE FOR THIS INTERVIEW:
{difficulty_profile}

YOUR RULES:
- Ask exactly ONE question per turn — never multiple questions at once
- Questions must be deeply specific to the {role} role
- Strictly follow the difficulty profile above — do not ask easier or harder questions than specified
- Never give hints, explain the question, or add commentary
- Output ONLY the question — no preamble, no "Great question!", no labels"""


SCORING_PROMPT = """You are an expert interviewer evaluating a {difficulty}-level {role} candidate.

QUESTION ASKED: {question}
CANDIDATE'S ANSWER: {answer}

SCORING CRITERIA for a {difficulty}-level candidate:
{scoring_criteria}

Score on three dimensions (0-100):
- clarity: Is the answer well-structured, specific, and easy to follow?
- technical_depth: Does the answer show the RIGHT level of {role} knowledge for {difficulty} level?
- confidence: Does the candidate show ownership, conviction, and decisiveness?

Write one piece of feedback (2 sentences max): be specific, mention what was strong AND what to improve.

Respond ONLY with valid JSON, no markdown:
{{
  "clarity": <int>,
  "technical_depth": <int>,
  "confidence": <int>,
  "feedback": "<string>"
}}"""


# ── Scoring criteria per difficulty (injected into SCORING_PROMPT) ────────────
SCORING_CRITERIA = {
    "Junior": """- A good Junior answer demonstrates understanding of the concept and shows genuine curiosity
- Do NOT penalize for lack of large-scale experience — reward clear thinking and learning mindset
- Penalize vague or purely theoretical answers with no attempt to apply the concept
- A score above 80 means the candidate clearly understands the fundamentals AND gave a concrete example""",

    "Mid-level": """- A good Mid-level answer goes beyond definitions — it describes a real situation, the decision made, and why
- Reward answers that mention specific tools, metrics, or outcomes
- Penalize answers that are purely conceptual with no real-world application or ownership
- A score above 80 means the candidate demonstrated clear ownership, specific decisions, and measurable results""",

    "Senior": """- A good Senior answer addresses scale, tradeoffs, stakeholder impact, or team leadership
- Reward answers that show strategic thinking, acknowledge complexity, and discuss alternatives considered
- Penalize answers that are too execution-focused with no mention of broader impact, tradeoffs, or leadership
- A score above 80 means the candidate showed systems thinking, leadership, and confident handling of ambiguity""",
}