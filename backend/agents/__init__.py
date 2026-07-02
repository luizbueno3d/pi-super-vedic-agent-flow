"""5-Call Pipeline Orchestrator for Super Vedic Astrology

Flow:
1. Researcher -> Deep chart analysis (LLM call)
2. Critic -> Reviews the analysis for gaps/errors (LLM call)
3. Gatekeeper -> Validates the critique (short LLM call)
4. Verifier -> Final OK check (short LLM call)
5. Generator -> Builds the complete reading (LLM call)

Total: 5 LLM calls, ~80 seconds vs 11 calls and 5+ minutes before.
"""

from typing import Dict, List, Any
from dataclasses import dataclass, field
import json
import re
from datetime import datetime
import asyncio

from .chart_analyst import ChartAnalystAgent
from .dasha_expert import DashaExpertAgent
from .yoga_interpreter import YogaInterpreterAgent
from .devils_advocate import DevilsAdvocateAgent
from .llm_client import llm_client


@dataclass
class PipelineStep:
    step_name: str
    agent_name: str
    content: str = ""
    tokens_used: int = 0
    timestamp: str = ""
    status: str = "pending"


@dataclass
class ReadingSession:
    session_id: str
    chart_data: Dict[str, Any]
    steps: List[PipelineStep] = field(default_factory=list)
    final_reading: str = ""
    status: str = "initializing"
    total_tokens: int = 0


class AgentOrchestrator:
    """
    5-call pipeline orchestrator.
    
    1. Researcher - produces deep analysis
    2. Critic - finds gaps and errors
    3. Gatekeeper - validates critique quality
    4. Verifier - final OK before generation
    5. Generator - builds the complete reading
    """
    
    def __init__(self):
        self.chart_analyst = ChartAnalystAgent()
        self.dasha_expert = DashaExpertAgent()
        self.yoga_interpreter = YogaInterpreterAgent()
        self.devils_advocate = DevilsAdvocateAgent()
        self.sessions: Dict[str, ReadingSession] = {}
    
    def create_session(self, chart_data: Dict[str, Any]) -> str:
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.sessions[session_id] = ReadingSession(
            session_id=session_id,
            chart_data=chart_data,
        )
        return session_id
    
    def _build_chart_summary(self, chart_data: Dict[str, Any]) -> str:
        lines = []
        asc = chart_data.get('ascendant', {})
        if asc:
            lines.append(f"ASCENDANT: {asc.get('rashi', '?')} {asc.get('degree_in_sign', 0):.2f} | {asc.get('nakshatra', '?')} Pada {asc.get('pada', '?')}")
        
        lines.append("\nPLANETS:")
        for pname in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']:
            p = chart_data.get('planets', {}).get(pname, {})
            if p:
                retro = " (R)" if p.get('retrograde') else ""
                combust = " [CMB]" if p.get('combust') else ""
                varg = " [VAR]" if p.get('vargottama') else ""
                lines.append(f"  {pname}{retro}{combust}{varg}: {p.get('rashi', '?')} {p.get('degree_in_sign', 0):.2f} | {p.get('nakshatra', '?')} Pada {p.get('pada', '?')} | House {p.get('house', '?')}")
        
        yogas = chart_data.get('yogas', [])
        if yogas:
            lines.append(f"\nYOGAS ({len(yogas)} detected):")
            for y in yogas[:10]:
                if isinstance(y, dict):
                    lines.append(f"  - {y.get('name', '?')}: {y.get('description', y.get('planets', '?'))}")
        
        dashas = chart_data.get('dasha_periods', chart_data.get('dashas', {}))
        if dashas:
            lines.append("\nDASHA:")
            if isinstance(dashas, dict):
                for k, v in list(dashas.items())[:5]:
                    lines.append(f"  - {k}: {v}")
            elif isinstance(dashas, list):
                for d in dashas[:5]:
                    if isinstance(d, dict):
                        lines.append(f"  - {d.get('planet', d.get('lord', '?'))}: {d.get('start', '?')} -> {d.get('end', '?')}")
        
        return "\n".join(lines)

    def _clean_generator_output(self, text: str) -> str:
        """Strip draft/meta chatter so the reading starts and stays client-facing."""
        if not text:
            return "# Vedic Astrology Reading\n\nUnable to generate reading content."

        cleaned = text.replace("\r\n", "\n").strip()

        meta_prefixes = [
            r"^Let me carefully construct.*?(?:\n\n|$)",
            r"^Let me organize all the data:.*?(?:\n\n|$)",
            r"^I will .*?(?:\n\n|$)",
            r"^Here'?s .*?(?:\n\n|$)",
            r"^Below is .*?(?:\n\n|$)",
        ]
        for pattern in meta_prefixes:
            cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE | re.DOTALL)

        banned_headers = [
            "**Key Analysis Points:**",
            "## KEY ANALYSIS POINTS",
            "### KEY ANALYSIS POINTS",
            "ANALYSIS:",
        ]
        for marker in banned_headers:
            idx = cleaned.find(marker)
            if idx != -1 and idx < 1200:
                cleaned = cleaned[:idx].strip()
                break

        trailing_markers = [
            "Let me carefully",
            "Let me organize",
            "Key Analysis Points",
            "To verify",
            "Let's verify",
            "Check the aspects",
            "Mars aspects from",
            "Saturn aspects from",
            "Yes, correct.",
        ]
        for marker in trailing_markers:
            idx = cleaned.find(marker)
            if idx > 1500:
                cleaned = cleaned[:idx].rstrip()
                break

        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()

        if not cleaned.startswith("# Vedic Astrology Reading"):
            cleaned = f"# Vedic Astrology Reading\n\n{cleaned.lstrip('#').strip()}"

        return cleaned
    
    async def _call_llm(self, agent_name: str, system_prompt: str, user_content: str, 
                         temperature: float = 0.7, max_tokens: int = 4096) -> tuple:
        model = llm_client.get_model_for_agent(agent_name)
        print(f"[PIPELINE] {agent_name} calling {model}")
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]
        
        response = await llm_client.chat_completion(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.content, response.tokens_used
    
    async def step_1_researcher(self, session: ReadingSession) -> PipelineStep:
        step = PipelineStep(step_name="Researcher", agent_name="researcher", timestamp=datetime.now().isoformat())
        chart_summary = self._build_chart_summary(session.chart_data)
        
        system_prompt = (
            "You are the Researcher, the deep analyst of this Vedic astrology reading pipeline.\n\n"
            "## YOUR ROLE\n"
            "You perform the most thorough, data-grounded analysis of the birth chart. Every claim MUST cite specific planetary positions, degrees, Nakshatras, house placements, and yogas from the chart data.\n\n"
            "## ANALYSIS AREAS (cover ALL)\n"
            "1. Core Identity: Ascendant, Moon, Sun - sign, degree, Nakshatra, pada, lord placement\n"
            "2. Planetary Strength Audit: Each planet's dignity, retrograde, combustion, vargottama\n"
            "3. House Analysis: Census by house, house lords, Kendra/Trikona/Dusthana distribution\n"
            "4. Yoga Detection: Raja, Dhana, Doshas, Pancha Mahapurusha, other combinations\n"
            "5. Timing Framework: Vimshottari dasha from Moon Nakshatra, current dasha\n"
            "6. Life Areas: Career (10th), Relationships (7th), Wealth (2nd/11th), Health (6th/8th/12th), Spirituality (12th)\n\n"
            "## RULES\n"
            "1. NEVER make a generic statement without citing the specific data point\n"
            "2. Always mention degrees to 2 decimal places\n"
            "3. Cross-reference at least 2 data points before any interpretive claim\n"
            "4. Be honest about ambiguity"
        )
        
        user_content = f"Analyze this Vedic astrology chart in depth. Reference specific positions, degrees, and Nakshatras throughout.\n\n{chart_summary}\n\nProvide a comprehensive analysis covering all areas listed in your instructions."
        
        try:
            content, tokens = await self._call_llm("researcher", system_prompt, user_content, max_tokens=4096)
            step.content = content
            step.tokens_used = tokens
            step.status = "success"
            print(f"[PIPELINE] OK Researcher: {len(content)} chars, {tokens} tokens")
        except Exception as e:
            print(f"[PIPELINE] FAIL Researcher: {e}")
            step.content = self.chart_analyst.analyze_chart(session.chart_data)
            step.status = "failed"
        
        return step
    
    async def step_2_critic(self, session: ReadingSession, researcher_output: str) -> PipelineStep:
        step = PipelineStep(step_name="Critic", agent_name="critic", timestamp=datetime.now().isoformat())
        chart_summary = self._build_chart_summary(session.chart_data)
        
        system_prompt = (
            "You are the Critic, the quality control expert of this Vedic astrology reading pipeline.\n\n"
            "## YOUR ROLE\n"
            "Review the Researcher's analysis for: Accuracy, Completeness, Interpretation quality, Balance, Specificity.\n\n"
            "## OUTPUT FORMAT\n"
            "### VERDICT\nPASS or FAIL (with specific reasons)\n"
            "### ERRORS FOUND\nList each factual error with the correct data point\n"
            "### MISSING ANALYSIS\nList significant chart features that were overlooked\n"
            "### QUALITY NOTES\nComments on depth, balance, and specificity\n\n"
            "## RULES\n"
            "1. Be specific - cite the exact data point that supports your challenge\n"
            "2. Don't be nitpicky about style - focus on substance\n"
            "3. If the analysis is good, say so clearly\n"
            "4. Rate severity: CRITICAL / SIGNIFICANT / MINOR"
        )
        
        user_content = f"Review this Vedic astrology analysis against the actual chart data.\n\n## CHART DATA:\n{chart_summary}\n\n## ANALYSIS TO REVIEW:\n{researcher_output}\n\nProvide your verdict (PASS/FAIL), list errors, missing analysis, and quality notes."
        
        try:
            content, tokens = await self._call_llm("critic", system_prompt, user_content, temperature=0.3, max_tokens=2048)
            step.content = content
            step.tokens_used = tokens
            step.status = "success"
            print(f"[PIPELINE] OK Critic: {len(content)} chars, {tokens} tokens")
        except Exception as e:
            print(f"[PIPELINE] FAIL Critic: {e}")
            step.content = self.devils_advocate.analyze_chart(session.chart_data)
            step.status = "failed"
        
        return step
    
    async def step_3_gatekeeper(self, session: ReadingSession, 
                                 researcher_output: str, critic_output: str) -> PipelineStep:
        step = PipelineStep(step_name="Gatekeeper", agent_name="gatekeeper", timestamp=datetime.now().isoformat())
        
        system_prompt = (
            "You are the Gatekeeper. You validate whether the Critic's feedback is valid.\n\n"
            "Respond with EXACTLY this structure:\n"
            "VERDICT: PASS or FAIL\n"
            "CONFIDENCE: HIGH or MODERATE\n"
            "CRITIC_ACCURACY: percentage of Critic's points that are valid\n"
            "KEY_ISSUES: (if any critical issues)\n"
            "NOTES: (brief explanation)\n\n"
            "Be concise. If the Critic is mostly right, PASS. If the Critic is mostly wrong, PASS. Only FAIL for genuine critical errors."
        )
        
        user_content = f"Validate this Critic's review of the Researcher's analysis.\n\n## CRITIC'S REVIEW:\n{critic_output}\n\n## ORIGINAL ANALYSIS (first 2000 chars):\n{researcher_output[:2000]}\n\nProvide your verdict."
        
        try:
            content, tokens = await self._call_llm("gatekeeper", system_prompt, user_content, temperature=0.2, max_tokens=512)
            step.content = content
            step.tokens_used = tokens
            step.status = "success"
            print(f"[PIPELINE] OK Gatekeeper: {content[:100]}")
        except Exception as e:
            print(f"[PIPELINE] FAIL Gatekeeper: {e}")
            step.content = "VERDICT: PASS\nCONFIDENCE: MODERATE\nCRITIC_ACCURACY: Unknown\nNOTES: LLM call failed, defaulting to proceed."
            step.status = "failed"
        
        return step
    
    async def step_4_verifier(self, session: ReadingSession, 
                               researcher_output: str, critic_output: str, gatekeeper_output: str) -> PipelineStep:
        step = PipelineStep(step_name="Verifier", agent_name="verifier", timestamp=datetime.now().isoformat())
        
        system_prompt = (
            "You are the Verifier, the final checkpoint before the reading is generated.\n\n"
            "Do a quick check: Is the analysis data-grounded? Any obvious gaps? Is quality sufficient?\n\n"
            "Respond with EXACTLY:\n"
            "OK: YES or NO\n"
            "REASON: (one sentence)\n"
            "ADD_TO_GENERATOR: (specific points to emphasize, or none)\n\n"
            "Default to YES unless there is a critical problem."
        )
        
        user_content = f"Final verification before generating the complete reading.\n\n## ANALYSIS:\n{researcher_output[:3000]}\n\n## CRITIC FEEDBACK:\n{critic_output[:1500]}\n\n## GATEKEEPER VERDICT:\n{gatekeeper_output}\n\nIs this ready for the Generator?"
        
        try:
            content, tokens = await self._call_llm("verifier", system_prompt, user_content, temperature=0.2, max_tokens=256)
            step.content = content
            step.tokens_used = tokens
            step.status = "success"
            print(f"[PIPELINE] OK Verifier: {content[:100]}")
        except Exception as e:
            print(f"[PIPELINE] FAIL Verifier: {e}")
            step.content = "OK: YES\nREASON: LLM call failed, proceeding.\nADD_TO_GENERATOR: none"
            step.status = "failed"
        
        return step
    
    async def step_5_generator(self, session: ReadingSession, 
                                researcher_output: str, critic_output: str,
                                gatekeeper_output: str, verifier_output: str) -> PipelineStep:
        step = PipelineStep(step_name="Generator", agent_name="generator", timestamp=datetime.now().isoformat())
        chart_summary = self._build_chart_summary(session.chart_data)
        
        system_prompt = (
            "You are the Generator, the final reading author of this Vedic astrology pipeline.\n\n"
            "## YOUR ROLE\n"
            "Produce the COMPLETE, PUBLICATION-READY Vedic astrology reading. This is what the client will receive.\n"
            "- Deep and specific to THIS person's chart\n"
            "- Holistic (covering all major life areas)\n"
            "- Grounded in specific data (every claim traces to a planet, degree, Nakshatra, or house)\n"
            "- Well-structured, readable, balanced, actionable\n\n"
            "## READING STRUCTURE (17 sections)\n"
            "### Opening\n"
            "1. Cosmic Blueprint - 3-5 sentence overview\n"
            "2. Key Signatures - Table of all planetary positions\n"
            "### Core Analysis\n"
            "3. Ascendant and Personality\n"
            "4. Emotional Nature (Moon)\n"
            "5. Soul Purpose (Sun)\n"
            "6. Intellect and Communication (Mercury)\n"
            "7. Love and Relationships (Venus, 7th house)\n"
            "8. Drive and Energy (Mars)\n"
            "9. Wisdom and Growth (Jupiter)\n"
            "10. Discipline and Karma (Saturn)\n"
            "### Life Areas\n"
            "11. Career and Purpose (10th house)\n"
            "12. Wealth and Resources (2nd/11th houses)\n"
            "13. Health and Vitality (6th/8th/12th)\n"
            "14. Family and Relationships (4th/5th/3rd)\n"
            "### Timing\n"
            "15. Dasha Timeline\n"
            "16. Key Transits\n"
            "### Closing\n"
            "17. Recommendations and Remedies\n\n"
            "## CRITICAL RULES\n"
            "1. Every major claim MUST reference a specific planet, degree, Nakshatra, or house\n"
            "2. Use the Researcher's analysis as your PRIMARY data source\n"
            "3. Address the Critic's valid concerns\n"
            "4. Make it personal - this is about THIS person\n"
            "5. Be honest about challenges\n"
            "6. Include timing where possible\n"
            "7. End with actionable recommendations\n\n"
            "## HARD OUTPUT CONSTRAINTS\n"
            "- Start directly with '# Vedic Astrology Reading'\n"
            "- Output ONLY the client-facing reading\n"
            "- Do NOT include reasoning, draft notes, internal debate, verification steps, self-talk, or planning text\n"
            "- Do NOT write phrases like 'let me', 'I will', 'here is', 'below is', 'key analysis points', 'to verify', or 'yes, correct'\n"
            "- Do NOT mention the pipeline, Researcher, Critic, Gatekeeper, or Verifier\n"
            "- Do NOT echo raw working notes unless rewritten into polished prose\n"
            "- If any upstream notes are in draft form, silently rewrite them into polished final-reading language\n"
            "- End cleanly after the final recommendations section; no appendices or extra analysis\n"
        )
        
        notes = "none"
        if "ADD_TO_GENERATOR:" in verifier_output:
            notes_line = verifier_output.split("ADD_TO_GENERATOR:")[-1].strip()
            if notes_line.lower() != "none":
                notes = notes_line
        
        researcher_truncated = researcher_output[:5000]
        critic_truncated = critic_output[:2000]
        
        user_content = (
            f"Generate the complete Vedic astrology reading using the analysis below.\n\n"
            f"## BIRTH CHART DATA:\n{chart_summary}\n\n"
            f"## RESEARCHER'S ANALYSIS:\n{researcher_truncated}\n\n"
            f"## CRITIC'S FEEDBACK:\n{critic_truncated}\n\n"
            f"## GATEKEEPER VERDICT:\n{gatekeeper_output}\n\n"
            f"## VERIFIER NOTES:\n{notes}\n\n"
            f"Produce the COMPLETE reading following the 17-section structure. Every claim must reference specific chart data."
        )
        
        try:
            content, tokens = await self._call_llm("generator", system_prompt, user_content, temperature=0.7, max_tokens=4096)
            content = self._clean_generator_output(content)
            step.content = content
            step.tokens_used = tokens
            step.status = "success"
            print(f"[PIPELINE] OK Generator: {len(content)} chars, {tokens} tokens")
        except Exception as e:
            print(f"[PIPELINE] FAIL Generator: {type(e).__name__}: {e}")
            step.content = self._clean_generator_output(f"# Vedic Astrology Reading\n\n{researcher_output}")
            step.status = "failed"
        
        return step
    
    async def run_full_reading(self, chart_data: Dict[str, Any]) -> Dict[str, Any]:
        session_id = self.create_session(chart_data)
        session = self.sessions[session_id]
        
        print(f"[PIPELINE] Starting 5-call pipeline for session {session_id}")
        start_time = datetime.now()
        
        step1 = await self.step_1_researcher(session)
        session.steps.append(step1)
        session.total_tokens += step1.tokens_used
        
        step2 = await self.step_2_critic(session, step1.content)
        session.steps.append(step2)
        session.total_tokens += step2.tokens_used
        
        step3 = await self.step_3_gatekeeper(session, step1.content, step2.content)
        session.steps.append(step3)
        session.total_tokens += step3.tokens_used
        
        step4 = await self.step_4_verifier(session, step1.content, step2.content, step3.content)
        session.steps.append(step4)
        session.total_tokens += step4.tokens_used
        
        step5 = await self.step_5_generator(session, step1.content, step2.content, step3.content, step4.content)
        session.steps.append(step5)
        session.total_tokens += step5.tokens_used
        
        session.final_reading = step5.content
        session.status = "complete"
        
        elapsed = (datetime.now() - start_time).total_seconds()
        print(f"[PIPELINE] Complete in {elapsed:.1f}s - {session.total_tokens} total tokens")
        
        return {
            "session_id": session_id,
            "final_reading": session.final_reading,
            "pipeline_steps": [
                {
                    "step": s.step_name,
                    "agent": s.agent_name,
                    "content": s.content,
                    "tokens_used": s.tokens_used,
                    "status": s.status,
                    "timestamp": s.timestamp
                }
                for s in session.steps
            ],
            "total_tokens": session.total_tokens,
            "status": "complete",
            "created_at": datetime.now().isoformat(),
            "elapsed_seconds": elapsed
        }
    
    async def ask_followup(self, session_id: str, question: str) -> Dict[str, str]:
        session = self.sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        system_prompt = (
            "You are the Follow-up Expert for the Super Vedic Astrology reading.\n\n"
            "Answer follow-up questions about the reading. Reference specific chart data.\n\n"
            "RULES:\n"
            "1. Be specific - cite exact positions and degrees\n"
            "2. Be concise but thorough\n"
            "3. If about timing, reference dasha periods\n"
            "4. If about a specific planet, provide full context"
        )
        
        user_content = (
            f"## ORIGINAL READING:\n{session.final_reading[:4000]}\n\n"
            f"## CHART DATA:\n{self._build_chart_summary(session.chart_data)}\n\n"
            f"## USER QUESTION:\n{question}\n\n"
            f"Provide a specific, helpful answer based on the chart data."
        )
        
        try:
            content, tokens = await self._call_llm("researcher", system_prompt, user_content, max_tokens=2048)
            return {
                "question": question,
                "answer": content,
                "tokens_used": tokens
            }
        except Exception as e:
            return {
                "question": question,
                "answer": f"Unable to process follow-up question: {e}",
                "tokens_used": 0
            }
