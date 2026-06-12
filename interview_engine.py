"""
interview_engine.py
Core logic: manages questions, calls Groq LLM, scores answers.
"""

import os
import json
import re
from groq import Groq
from config import ROLES, SYSTEM_PROMPT_INTERVIEWER, SCORING_PROMPT, DIFFICULTY_PROFILES, SCORING_CRITERIA

# ── API Key: reads from secrets.py ───────────────────────────────────────────
try:
    from secrets_config import GROQ_API_KEY, GROQ_MODEL
except ImportError:
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
    GROQ_MODEL = "llama-3.3-70b-versatile"


class InterviewSession:
    """Manages a single interview session end-to-end."""

    def __init__(self, role: str, difficulty: str, candidate_name: str):
        self.role = role
        self.difficulty = difficulty
        self.candidate_name = candidate_name
        self.total_questions = 5
        self.current_question_num = 1
        self.history = []
        self.client = Groq(api_key=GROQ_API_KEY)   # ← uses secrets_config.py
        self.model = GROQ_MODEL
        self._current_question = ""

    def get_next_question(self) -> str:
        question = self._generate_question()
        self._current_question = question
        return question

    def submit_answer(self, answer: str) -> dict:
        scores, feedback = self._score_answer(self._current_question, answer)
        self.history.append({
            "question": self._current_question,
            "answer": answer,
            "scores": scores,
            "feedback": feedback
        })
        self.current_question_num += 1

        if self.is_finished():
            return {"scores": scores, "feedback": feedback, "next_question": ""}

        next_q = self._generate_question()
        self._current_question = next_q
        return {"scores": scores, "feedback": feedback, "next_question": next_q}

    def is_finished(self) -> bool:
        return self.current_question_num > self.total_questions

    def generate_final_report(self, scores_list: list) -> dict:
        return self._build_final_report(scores_list)

    def _call_llm(self, system: str, user: str, max_tokens: int = 600) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": user}
            ],
            max_tokens=max_tokens,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()

    def _generate_question(self) -> str:
        # Support preset + free-text custom roles
        if self.role in ROLES:
            role_description = ROLES[self.role]["description"]
        else:
            role_description = f"A professional working as a {self.role}. Ask relevant interview questions for this role."
        q_num = self.current_question_num

        history_ctx = ""
        if self.history:
            recent = self.history[-2:]
            history_ctx = "\n".join(
                [f"Q: {h['question']}\nA: {h['answer']}" for h in recent]
            )

        # Build difficulty profile string for prompt injection
        profile = DIFFICULTY_PROFILES.get(self.difficulty, DIFFICULTY_PROFILES["Junior"])
        profile_text = (
            f"Level summary: {profile['summary']}\n\n"
            f"Question focus for this level:\n" +
            "\n".join(f"  - {f}" for f in profile["question_focus"]) +
            f"\n\nDO NOT: {profile['do_not']}"
        )

        system = SYSTEM_PROMPT_INTERVIEWER.format(
            role=self.role,
            difficulty=self.difficulty,
            role_description=role_description,
            candidate_name=self.candidate_name,
            difficulty_profile=profile_text
        )

        user_msg = f"""Generate interview question #{q_num} of {self.total_questions}.
Role: {self.role} ({self.difficulty} level)
Question types: behavioral, technical, situational, motivation, problem-solving.

Previous Q&A (don't repeat topics):
{history_ctx if history_ctx else 'None yet.'}

Instructions:
- Output ONLY the question, no preamble
- Make it specific to {self.role}
- For question #{q_num}, focus on: {self._question_type(q_num)}
"""
        return self._call_llm(system, user_msg, max_tokens=200)

    def _score_answer(self, question: str, answer: str) -> tuple:
        criteria = SCORING_CRITERIA.get(self.difficulty, SCORING_CRITERIA["Junior"])
        prompt = SCORING_PROMPT.format(
            role=self.role,
            difficulty=self.difficulty,
            question=question,
            answer=answer,
            scoring_criteria=criteria
        )

        raw = self._call_llm(
            system="You are an expert interview evaluator. Always respond with valid JSON only.",
            user=prompt,
            max_tokens=400
        )

        try:
            clean = re.sub(r"```json|```", "", raw).strip()
            data = json.loads(clean)
            scores = {
                "clarity":         int(data.get("clarity", 60)),
                "technical_depth": int(data.get("technical_depth", 60)),
                "confidence":      int(data.get("confidence", 60)),
            }
            feedback = data.get("feedback", "Good answer. Keep practicing.")
        except (json.JSONDecodeError, ValueError):
            scores = {"clarity": 65, "technical_depth": 65, "confidence": 65}
            feedback = "Answer received. Keep giving specific examples."

        scores = {k: max(0, min(100, v)) for k, v in scores.items()}
        return scores, feedback

    def _build_final_report(self, scores_list: list) -> dict:
        if not scores_list:
            scores_list = [{"clarity": 60, "technical_depth": 60, "confidence": 60}]

        avg_clarity = round(sum(s.get("clarity", 60) for s in scores_list) / len(scores_list))
        avg_tech    = round(sum(s.get("technical_depth", 60) for s in scores_list) / len(scores_list))
        avg_conf    = round(sum(s.get("confidence", 60) for s in scores_list) / len(scores_list))
        overall     = round((avg_clarity + avg_tech + avg_conf) / 3)

        verdict_map = [
            (75, 101, "STRONG HIRE ✦"),
            (55,  75, "CONSIDER — NEEDS POLISH"),
            (0,   55, "NOT READY — KEEP PRACTICING"),
        ]
        verdict = next(v for lo, hi, v in verdict_map if lo <= overall < hi)

        history_summary = "\n".join([
            f"Q{i+1}: {h['question']}\nA: {h['answer'][:200]}..."
            for i, h in enumerate(self.history)
        ])

        analysis_prompt = f"""You are an expert career coach reviewing a mock interview.

Role: {self.role} ({self.difficulty})
Candidate: {self.candidate_name}
Overall score: {overall}/100

Interview transcript:
{history_summary}

Respond ONLY with this JSON (no extra text):
{{
  "strengths": ["strength 1", "strength 2", "strength 3"],
  "improvements": ["improvement 1", "improvement 2", "improvement 3"],
  "ai_risk": <integer 0-100>,
  "ai_risk_note": "<one sentence>",
  "roadmap": [
    {{"week": 1, "focus": "topic", "tasks": ["task1", "task2", "task3"]}},
    {{"week": 2, "focus": "topic", "tasks": ["task1", "task2", "task3"]}},
    {{"week": 3, "focus": "topic", "tasks": ["task1", "task2", "task3"]}},
    {{"week": 4, "focus": "topic", "tasks": ["task1", "task2", "task3"]}}
  ]
}}"""

        raw = self._call_llm(
            system="You are an expert career coach. Output only valid JSON.",
            user=analysis_prompt,
            max_tokens=800
        )

        try:
            clean = re.sub(r"```json|```", "", raw).strip()
            data = json.loads(clean)
        except (json.JSONDecodeError, ValueError):
            data = {
                "strengths": ["Clear communication", "Relevant experience", "Good foundation"],
                "improvements": ["Add more examples", "Deepen technical answers", "Show more enthusiasm"],
                "ai_risk": 40,
                "ai_risk_note": "This role has moderate AI automation risk.",
                "roadmap": [
                    {"week": 1, "focus": "Core Skills", "tasks": ["Review fundamentals", "Practice tools", "Read industry blogs"]},
                    {"week": 2, "focus": "Communication", "tasks": ["Write 5 STAR stories", "Record mock answers", "Get feedback"]},
                    {"week": 3, "focus": "Industry Knowledge", "tasks": ["Study case studies", "Follow news", "Join communities"]},
                    {"week": 4, "focus": "Mock Interviews", "tasks": ["3 full mocks", "Review recordings", "Refine weak areas"]},
                ]
            }

        return {
            "overall_score": overall,
            "avg_scores": {"clarity": avg_clarity, "technical_depth": avg_tech, "confidence": avg_conf},
            "verdict": verdict,
            "strengths": data.get("strengths", [])[:3],
            "improvements": data.get("improvements", [])[:3],
            "ai_risk": int(data.get("ai_risk", 40)),
            "ai_risk_note": data.get("ai_risk_note", ""),
            "roadmap": data.get("roadmap", []),
        }

    @staticmethod
    def _question_type(q_num: int) -> str:
        types = {
            1: "icebreaker/motivation — why this role?",
            2: "technical/hard skills",
            3: "behavioral — past experience (STAR format)",
            4: "situational/problem-solving",
            5: "culture fit + future goals",
        }
        return types.get(q_num, "general")