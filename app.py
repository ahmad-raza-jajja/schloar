"""
ScholarAI Elite — Complete Single File
All features + Groq AI + RAG + Rich Fallback
"""

import os, re, json, math, random
from datetime import datetime, date
from typing import Dict, List, Optional
import streamlit as st
import pandas as pd

# ── Try imports ───────────────────────────────────────────
try:
    from groq import Groq
    GROQ_OK = True
except ImportError:
    GROQ_OK = False

try:
    from fpdf import FPDF
    FPDF_OK = True
except ImportError:
    FPDF_OK = False

try:
    import pdfplumber
    PDF_OK = True
except ImportError:
    PDF_OK = False

# ══════════════════════════════════════════════════════════
# SCHOLARSHIP DATABASE
# ══════════════════════════════════════════════════════════
SCHOLARSHIPS = [
    {"id":1,"name":"Fulbright Foreign Student","country":"USA","amount":"Full Tuition + Stipend + Airfare + Health","deadline":"2026-10-15","gpa":3.5,"ielts":6.5,"degree":"Masters/PhD","field":"All Fields","success":"15%","url":"https://foreign.fulbrightonline.org","notes":"Apply via US Embassy Pakistan. Most prestigious US scholarship. 4000 awards/year."},
    {"id":2,"name":"Chevening Scholarship","country":"UK","amount":"Full Tuition + £1690/month + Airfare","deadline":"2026-10-07","gpa":3.0,"ielts":6.5,"degree":"Masters","field":"All Fields","success":"8%","url":"https://chevening.org","notes":"Requires 2800 hours work experience. UK government flagship. 1500 awards/year."},
    {"id":3,"name":"Gates Cambridge","country":"UK","amount":"Full Tuition + £21,000/year + Airfare","deadline":"2026-12-03","gpa":3.7,"ielts":7.5,"degree":"Masters/PhD","field":"All Fields","success":"2%","url":"https://gatescambridge.org","notes":"~80 awards/year. Bill Gates funded. Cambridge University only."},
    {"id":4,"name":"DAAD Scholarship","country":"Germany","amount":"€934–1200/month + Health + Travel","deadline":"2026-10-15","gpa":3.2,"ielts":6.0,"degree":"Masters/PhD","field":"STEM/Sciences/Social Sciences","success":"30%","url":"https://daad.de/en","notes":"World's largest scholarship org. German or English programs available."},
    {"id":5,"name":"Australia Awards","country":"Australia","amount":"Full Tuition + AUD 27,082/year + Airfare + Health","deadline":"2026-04-30","gpa":3.0,"ielts":6.5,"degree":"Masters/PhD","field":"Agriculture/Education/Health/Infrastructure","success":"25%","url":"https://australiaawards.gov.au","notes":"Apply via Australian High Commission Islamabad. Opens Jan-Feb yearly."},
    {"id":6,"name":"Erasmus Mundus","country":"Europe (Multiple)","amount":"€24,000/year + Travel Allowance","deadline":"2026-01-15","gpa":3.0,"ielts":6.5,"degree":"Masters","field":"Various","success":"20%","url":"https://erasmus-plus.ec.europa.eu","notes":"Study across 2-3 European universities. 200+ programs available."},
    {"id":7,"name":"Rhodes Scholarship","country":"UK (Oxford)","amount":"£21,000/year + Full Fees + Airfare","deadline":"2026-10-01","gpa":3.7,"ielts":7.0,"degree":"Masters/PhD","field":"All Fields","success":"2%","url":"https://rhodeshouse.ox.ac.uk","notes":"Oldest scholarship (1902). ~100 scholars/year. Extraordinary leadership needed."},
    {"id":8,"name":"Commonwealth Scholarship","country":"UK","amount":"Full Tuition + £1347/month + Airfare","deadline":"2026-12-17","gpa":3.0,"ielts":6.0,"degree":"Masters/PhD","field":"STEM/Agriculture/Health","success":"18%","url":"https://cscuk.fcdo.gov.uk","notes":"Apply via HEC Pakistan. 700+ awards/year. Research-focused."},
    {"id":9,"name":"Swedish Institute","country":"Sweden","amount":"13,000 SEK/month + 15,000 SEK grant + Insurance","deadline":"2026-02-10","gpa":3.2,"ielts":6.5,"degree":"Masters","field":"Sustainable Development","success":"25%","url":"https://si.se/en/apply/scholarships","notes":"Pakistan eligible. Opens Nov-Dec annually."},
    {"id":10,"name":"MEXT Japan","country":"Japan","amount":"144,000 JPY/month + Full Tuition + Airfare","deadline":"2026-05-31","gpa":3.0,"ielts":5.5,"degree":"Masters/PhD","field":"All Fields","success":"20%","url":"https://studyinjapan.go.jp","notes":"6-month Japanese language training included. Apply via Japanese Embassy Islamabad."},
    {"id":11,"name":"Aga Khan Foundation","country":"Top Universities Worldwide","amount":"50% Grant + 50% Soft Loan","deadline":"2026-03-31","gpa":3.0,"ielts":6.0,"degree":"Masters","field":"Health/Education/Rural Dev","success":"15%","url":"https://akdn.org","notes":"Need-based + merit. Financial need documentation required."},
    {"id":12,"name":"KGSP Korea","country":"South Korea","amount":"Full Tuition + 900,000 KRW/month + Language Training + Airfare","deadline":"2026-02-28","gpa":3.0,"ielts":5.5,"degree":"Masters/PhD","field":"All Fields","success":"30%","url":"https://niied.go.kr/eng","notes":"1 year free Korean language training. Apply via Korean Embassy Islamabad."},
    {"id":13,"name":"CSC China Scholarship","country":"China","amount":"Full Tuition + 3,000 CNY/month + Accommodation + Airfare","deadline":"2026-03-15","gpa":3.0,"ielts":6.0,"degree":"Masters/PhD","field":"All Fields","success":"40%","url":"https://csc.edu.cn/studyinchina","notes":"Most accessible for Pakistanis. 50,000+ awards/year. HEC Pakistan has special quota."},
    {"id":14,"name":"Stipendium Hungaricum","country":"Hungary","amount":"Full Tuition + 180,000 HUF/month + Accommodation + Health","deadline":"2026-01-16","gpa":3.0,"ielts":5.5,"degree":"Masters/PhD","field":"All Fields","success":"45%","url":"https://stipendiumhungaricum.hu","notes":"Pakistan has bilateral agreement. Apply via HEC Pakistan. Very accessible."},
    {"id":15,"name":"HEC Need Based","country":"Pakistan","amount":"Full Tuition + 5,000 PKR/month","deadline":"2026-06-30","gpa":2.5,"ielts":0.0,"degree":"Undergraduate/Masters","field":"All Fields","success":"60%","url":"https://hec.gov.pk","notes":"For Pakistani universities only. Financial need documentation required."},
    {"id":16,"name":"Rotary Peace Fellowship","country":"USA/Japan/Sweden/UK","amount":"Full Tuition + Stipend + Airfare + All Expenses","deadline":"2027-05-15","gpa":3.0,"ielts":6.5,"degree":"Masters","field":"Peace/Development/Int. Relations","success":"10%","url":"https://rotary.org/en/our-programs/peace-fellowships","notes":"Apply via local Rotary Club. 3+ years work experience required."},
]

# ══════════════════════════════════════════════════════════
# KNOWLEDGE BASE FOR FALLBACK
# ══════════════════════════════════════════════════════════
KB = {
    "sop": """**📝 SOP Writing — Complete Guide**

**❌ Never start with:** "I have always been passionate about..." or "Since childhood..."

**✅ Strong Opening:** Start with a specific moment, problem, or achievement.

**Perfect Structure (700-800 words):**
1. **Hook** (50 words) — One specific moment that defines you
2. **Academic Journey** (150 words) — Achievements WITH numbers (GPA, rank, projects)
3. **Research/Work** (200 words) — What you DID, what RESULTED
4. **Why This Program** (150 words) — Name specific professors, labs, courses
5. **Future Plan** (150 words) — Specific role in Pakistan with institution name

**Power Words:** catalyzed, spearheaded, pioneered, demonstrated, implemented
**Avoid:** passionate, hardworking, always wanted, dream, hope, believe

**Golden Rules:**
• Every sentence must answer: "So what?" — add the RESULT/IMPACT
• Never say "I want to learn" — say "I will apply X to solve Y in Pakistan"
• End with Pakistan impact — committees want scholars who give back""",

    "ielts": """**🎤 Complete IELTS Guide**

**Band Requirements:**
• HEC Pakistan: No requirement | Stipendium Hungaricum: 5.5+
• MEXT Japan: 5.5+ | CSC China: 6.0+ | KGSP Korea: 5.5+
• DAAD Germany: 6.0+ | Commonwealth: 6.0+
• Fulbright/Chevening/Australia: 6.5+
• Gates Cambridge: 7.5+ | Rhodes: 7.0+

**Reading (Target 7.0+):** Read questions FIRST, then skim passage. 20 min max per section.
**Writing Task 1:** Always write Overview paragraph. 170-190 words. Compare specific data with numbers.
**Writing Task 2:** State YOUR position in intro. 270-290 words. Use: Furthermore, Consequently, In contrast.
**Listening (Target 7.5+):** Read questions during preview. Answers come in ORDER.
**Speaking (Target 7.0+):** Use PEEL: Point, Example, Explanation, Link.

**Improvement Timeline:** 2 hours/day = +0.5 band per month""",

    "cv": """**📄 CV Guide for Scholarship Applications**

**Sections (in order):**
1. Personal Info — Name, email, LinkedIn
2. Education — Reverse chronological, include CGPA + rank (if good)
3. Research Experience — MOST IMPORTANT for academic scholarships
4. Publications/Conferences — Even submitted papers count
5. Work/Internship — Bullet points showing IMPACT
6. Leadership & Volunteering — with numbers
7. Awards & Scholarships
8. Skills — Languages, tools, IELTS score + date
9. References — 2-3 professors

**Bullet Point Formula:**
[Action verb] + [What you did] + [Result with numbers]
✅ "Developed ML model achieving 94% accuracy, reducing time by 40%"
✅ "Led 8 volunteers reaching 2000+ students across 5 schools"
❌ "Worked on project" | "Led team" | "Helped with research" """,

    "interview": """**🎯 Interview Preparation Guide**

**Top Questions + How to Answer:**

**1. "Tell me about yourself"**
60-second pitch: Field → Key achievement → Why scholarship → Future goal in Pakistan

**2. "Why this scholarship?"**
Know their VALUES: Chevening=leadership, Fulbright=mutual understanding, Rhodes=service
Never say "because it provides full funding"

**3. "What after graduation?"**
Give SPECIFIC institution + role + problem in Pakistan you'll solve

**4. STAR Format for achievements:**
Situation (10%) → Task (10%) → Action (60%) → Result (20%) with NUMBERS

**5. "Why should we choose you?"**
Your unique combo = Academic + Research + Community + Pakistan need

**Common Mistakes:**
• Memorized answers (panels detect immediately)
• Vague future plans
• Not asking questions at end (always prepare 2 questions)
• Speaking too fast when nervous"""
}


# ══════════════════════════════════════════════════════════
# TF-IDF RAG ENGINE
# ══════════════════════════════════════════════════════════
class RAGEngine:
    def __init__(self):
        self.docs = []
        self.vocab = {}
        self.idf = {}
        self.tfidf = []
        self.is_built = False

    def _tokenize(self, text):
        return re.findall(r'[a-z]+', text.lower())

    def build_index(self):
        self.docs = []
        for s in SCHOLARSHIPS:
            text = f"{s['name']} {s['country']} {s['field']} {s['degree']} {s['amount']} deadline {s['deadline']} gpa {s['gpa']} ielts {s['ielts']} {s['notes']}"
            self.docs.append({"text": text, "data": s})

        N = len(self.docs)
        df_count = {}
        tok_docs = []
        for d in self.docs:
            tokens = set(self._tokenize(d["text"]))
            tok_docs.append(tokens)
            for t in tokens:
                df_count[t] = df_count.get(t, 0) + 1

        all_terms = list(df_count.keys())
        self.vocab = {t: i for i, t in enumerate(all_terms)}
        self.idf = {t: math.log((N + 1) / (df_count[t] + 1)) for t in all_terms}

        self.tfidf = []
        for d in self.docs:
            tokens = self._tokenize(d["text"])
            tf = {}
            for t in tokens:
                tf[t] = tf.get(t, 0) + 1
            total = max(len(tokens), 1)
            vec = {t: (tf.get(t, 0) / total) * self.idf.get(t, 0) for t in all_terms}
            self.tfidf.append(vec)

        self.is_built = True

    def retrieve(self, query, top_k=4):
        if not self.is_built:
            return []
        q_tokens = self._tokenize(query)
        q_tf = {}
        for t in q_tokens:
            q_tf[t] = q_tf.get(t, 0) + 1
        total = max(len(q_tokens), 1)
        q_vec = {t: (q_tf.get(t, 0) / total) * self.idf.get(t, 0) for t in q_tf if t in self.idf}

        scores = []
        for i, vec in enumerate(self.tfidf):
            dot = sum(q_vec.get(t, 0) * vec.get(t, 0) for t in q_vec)
            q_norm = math.sqrt(sum(v**2 for v in q_vec.values()))
            d_norm = math.sqrt(sum(v**2 for v in vec.values()))
            sim = dot / (q_norm * d_norm + 1e-9)
            scores.append((sim, i))

        scores.sort(reverse=True)
        return [self.docs[i]["data"] for _, i in scores[:top_k]]

    def format_context(self, results):
        if not results:
            return ""
        lines = ["=== SCHOLARSHIP DATABASE CONTEXT ==="]
        for s in results:
            lines.append(f"• {s['name']} ({s['country']}) | Amount: {s['amount']} | Deadline: {s['deadline']} | Min CGPA: {s['gpa']} | IELTS: {s['ielts']}+ | Success: {s['success']} | Apply: {s['url']}")
        lines.append("=== END CONTEXT ===")
        return "\n".join(lines)


# ══════════════════════════════════════════════════════════
# AI ENGINE
# ══════════════════════════════════════════════════════════
class AIEngine:
    def __init__(self):
        self.client = None
        self.rag = None
        self._connect()

    def _connect(self):
        if not GROQ_OK:
            return
        key = self._get_key()
        if key:
            try:
                self.client = Groq(api_key=key)
            except Exception:
                self.client = None

    def _get_key(self):
        # 1. Streamlit secrets
        try:
            k = str(st.secrets["GROQ_API_KEY"]).strip()
            if k and k != "None":
                return k
        except Exception:
            pass
        # 2. Environment
        k = os.environ.get("GROQ_API_KEY", "").strip()
        if k:
            return k
        # 3. Session state (user entered manually)
        k = st.session_state.get("manual_api_key", "").strip()
        if k:
            return k
        return ""

    def is_active(self):
        return self.client is not None

    def set_rag(self, rag):
        self.rag = rag

    def _call(self, messages, max_tokens=1400):
        if not self.client:
            return None
        try:
            r = self.client.chat.completions.create(
                model="llama3-70b-8192",
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7
            )
            return r.choices[0].message.content
        except Exception:
            return None

    # ── CHAT ─────────────────────────────────────────────
    def chat(self, msg, profile, history):
        if self.client:
            ctx = ""
            if self.rag and self.rag.is_built:
                results = self.rag.retrieve(msg, top_k=4)
                ctx = self.rag.format_context(results)

            cgpa = profile.get("cgpa", 3.0)
            ielts = profile.get("ielts", 6.5)
            field = profile.get("field", "General")
            name = profile.get("name", "Student")

            sys_msg = f"""You are ScholarAI Elite — expert scholarship advisor for Pakistani students.

Student Profile: {name} | CGPA: {cgpa}/4.0 | Field: {field} | IELTS: {ielts}

{ctx}

Rules:
- Use scholarship data above — cite real names, amounts, deadlines
- Personalize to CGPA {cgpa} and IELTS {ielts}
- Be specific, honest, actionable
- Use emojis and bullet points for readability
- Always mention Pakistan impact/return plan"""

            msgs = [{"role": "system", "content": sys_msg}]
            for h in history[-6:]:
                msgs.append({"role": h["role"], "content": h["content"]})
            msgs.append({"role": "user", "content": msg})
            result = self._call(msgs, 1400)
            if result:
                return result

        # Rich local fallback
        return self._local_chat(msg, profile)

    def _local_chat(self, msg, profile):
        m = msg.lower()
        cgpa = float(profile.get("cgpa", 3.0))
        ielts = float(profile.get("ielts", 6.5))
        field = str(profile.get("field", "")).lower()

        if any(k in m for k in ["sop", "statement", "essay", "write"]):
            return KB["sop"]
        if any(k in m for k in ["ielts", "band", "toefl", "english", "language"]):
            return KB["ielts"]
        if any(k in m for k in ["cv", "resume", "curriculum vitae"]):
            return KB["cv"]
        if any(k in m for k in ["interview", "panel", "question"]):
            return KB["interview"]
        if any(k in m for k in ["deadline", "when", "date", "upcoming"]):
            return self._deadlines()
        if any(k in m for k in ["cgpa", "gpa", "grade"]):
            return self._cgpa_advice(cgpa)
        if any(k in m for k in ["6 month", "roadmap", "plan", "timeline", "months before"]):
            return self._roadmap(profile)

        # Default — scholarship matches
        return self._match(cgpa, ielts, field)

    def _match(self, cgpa, ielts, field):
        yes, no = [], []
        for s in SCHOLARSHIPS:
            if cgpa >= s["gpa"] and ielts >= s["ielts"]:
                yes.append(s)
            else:
                no.append(s)

        out = f"**🎯 Scholarship Matches — CGPA: {cgpa} | IELTS: {ielts}**\n\n"
        if yes:
            out += "**✅ YOU QUALIFY NOW:**\n"
            for s in yes[:8]:
                d = datetime.strptime(s["deadline"], "%Y-%m-%d")
                days = (d.date() - date.today()).days
                out += f"• **{s['name']}** ({s['country']}) — {s['amount']}\n"
                out += f"  📅 Deadline: {d.strftime('%b %d, %Y')} ({'🔴 ' if days < 60 else '🟡 '}{days} days) | Success: {s['success']}\n"
                out += f"  💡 {s['notes']}\n\n"

        if no:
            locked = [s for s in no if cgpa >= s["gpa"] and ielts < s["ielts"]]
            if locked:
                out += "**🔒 Unlock with IELTS improvement:**\n"
                for s in locked[:3]:
                    out += f"• {s['name']} — needs IELTS {s['ielts']}+\n"

        out += f"\n**📌 Strategy:** Apply to all {len(yes)} simultaneously. Start SOP now — takes 2-3 months."
        return out

    def _deadlines(self):
        out = "**📅 Upcoming Deadlines 2026:**\n\n"
        sorted_s = sorted(SCHOLARSHIPS, key=lambda x: x["deadline"])
        for s in sorted_s:
            d = datetime.strptime(s["deadline"], "%Y-%m-%d")
            days = (d.date() - date.today()).days
            if days > 0:
                out += f"• **{d.strftime('%b %d')}** — {s['name']} ({s['country']}) | CGPA {s['gpa']}+ | IELTS {s['ielts']}+\n"
        return out

    def _cgpa_advice(self, cgpa):
        if cgpa >= 3.7:
            return f"**🏆 CGPA {cgpa} — ELITE LEVEL**\n\nYou qualify for ALL scholarships including Gates Cambridge (3.7+) and Rhodes (3.7+).\n\n**Strategy:** Get IELTS 7.5+ → Apply Gates Cambridge + Rhodes + Fulbright + Chevening simultaneously."
        elif cgpa >= 3.5:
            return f"**✅ CGPA {cgpa} — COMPETITIVE**\n\nQualifies for Fulbright ✅ Chevening ✅ DAAD ✅ Commonwealth ✅ Australia Awards ✅\n\n**Strategy:** Get IELTS 7.0+ and 1 research publication to become very strong candidate."
        elif cgpa >= 3.0:
            return f"**🟡 CGPA {cgpa} — COMPENSATE**\n\nQualifies for: CSC China ✅ KGSP Korea ✅ Stipendium Hungaricum ✅ DAAD ✅ Commonwealth ✅\n\n**Compensation:** 1 research publication + exceptional SOP + strong references = can still win Fulbright/Chevening."
        else:
            return f"**🔴 CGPA {cgpa} — BUILD FIRST**\n\nCurrrent options: HEC Pakistan ✅\n\n**Action Plan:** Focus on final semesters → research experience → apply HEC now → international scholarships in 2 years."

    def _roadmap(self, profile):
        cgpa = float(profile.get("cgpa", 3.0))
        ielts = float(profile.get("ielts", 6.5))
        research = profile.get("research", "none")
        return f"""**🗺️ 12-Month Scholarship Roadmap**
CGPA: {cgpa} | IELTS: {ielts}

**Months 1-2: Foundation**
• {'✅ CGPA competitive' if cgpa>=3.5 else '🔴 Plan research to compensate CGPA'}
• {'✅ IELTS sufficient' if ielts>=6.5 else '🔴 Register IELTS NOW — priority #1'}
• Make spreadsheet of 10 target scholarships + deadlines
• Contact 3 professors for reference letters

**Months 3-5: Profile Building**
• {'✅ Continue research' if research not in ['none','minimal'] else '🔴 Join research project — ask professor TODAY'}
• Document all community/leadership activities
• Start SOP first draft

**Months 6-8: Documents**
• SOP: Write → Professor review → 3 rounds revision
• CV: Update with quantified achievements
• Collect official transcripts + letters

**Months 9-12: Apply (Deadlines)**
• Jan: Stipendium Hungaricum | Erasmus Mundus
• Feb: Swedish Institute | KGSP Korea
• Mar: CSC China | Aga Khan
• Apr: Australia Awards
• Oct: Fulbright | Chevening | DAAD | Rhodes
• Dec: Gates Cambridge | Commonwealth

**Best bets for you:** {'Fulbright + Chevening + DAAD + Australia Awards' if cgpa>=3.5 and ielts>=6.5 else 'CSC China + KGSP Korea + Stipendium Hungaricum (start here, then improve)'}"""

    # ── CV ANALYSIS ───────────────────────────────────────
    def analyze_cv(self, cv_text):
        if self.client:
            sys = "CV analyst for scholarships. Respond in valid JSON only."
            prompt = f"""Analyze CV. Return ONLY valid JSON (no markdown):
{{"ats_score":<0-100>,"grade":"<A/B/C/D>","assessment":"<2 sentences>","weaknesses":["w1","w2","w3","w4","w5"],"improvements":["i1","i2","i3","i4","i5"],"missing_keywords":["k1","k2","k3","k4","k5"],"sections_found":["s1"],"sections_missing":["s1"]}}

CV:
{cv_text[:3500]}"""
            r = self._call([{"role":"system","content":sys},{"role":"user","content":prompt}], 1000)
            if r:
                try:
                    m = re.search(r'\{[\s\S]*\}', r)
                    if m: return json.loads(m.group())
                except: pass

        # Smart fallback
        tl = cv_text.lower()
        score = 35
        found, missing = [], []
        for sec, kws in {"Education":["university","degree"],"Experience":["internship","work"],"Skills":["skills","programming"],"Research":["research","publication"],"Awards":["award","scholarship"],"Projects":["project","developed"]}.items():
            if any(k in tl for k in kws): found.append(sec); score += 8
            else: missing.append(sec)
        has_nums = bool(re.search(r'\d+%|\d+ (people|students|members)', tl))
        if has_nums: score += 10
        score = min(score, 85)
        return {
            "ats_score": score, "grade": "A" if score>=80 else "B" if score>=65 else "C" if score>=50 else "D",
            "assessment": f"CV has {len(found)}/{len(found)+len(missing)} sections. {'Good quantification found.' if has_nums else 'Add numbers to achievements — biggest weakness.'} Scholarship committees need specific evidence.",
            "weaknesses": ["Achievements not quantified with numbers","Research section insufficient","Leadership not documented with impact","IELTS score missing from skills","No scholarship-specific keywords"],
            "improvements": ["Add metrics: 'improved by 35%', 'led team of 12'","Create dedicated Research section with outcomes","Add Academic Achievements with GPA rank","Document all community service with hours and impact","Add Language Proficiency section with IELTS score and date"],
            "missing_keywords": ["Research", "Leadership", "Impact", "Publication", "International"],
            "sections_found": found or ["Education"],
            "sections_missing": missing
        }

    # ── SOP REWRITE ───────────────────────────────────────
    def rewrite_sop(self, original, target=""):
        if self.client:
            sys = "World-class SOP writer. Respond in valid JSON only."
            prompt = f"""Rewrite SOP for {target or 'scholarship'}. ONLY valid JSON:
{{"rewritten_sop":"<400+ words>","score_before":<25-55>,"score_after":<75-92>,"changes":["c1","c2","c3","c4"],"suggestions":["s1","s2","s3"]}}

ORIGINAL:
{original[:2000]}"""
            r = self._call([{"role":"system","content":sys},{"role":"user","content":prompt}], 2500)
            if r:
                try:
                    m = re.search(r'\{[\s\S]*\}', r)
                    if m: return json.loads(m.group())
                except: pass

        wc = len(original.split())
        has_spec = any(w in original.lower() for w in ["%","led","developed","research","achieved"])
        score = 30 + (10 if has_spec else 0) + (5 if wc > 300 else 0)
        return {
            "rewritten_sop": f"[Add valid Groq API key in Settings for AI rewrite]\n\n{KB['sop']}\n\n---\nYour original SOP ({wc} words):\n{original[:400]}...",
            "score_before": score, "score_after": score + 35,
            "changes": ["Opening needs specific story/moment","Achievements need quantification","Research needs outcomes/results","Future plan needs specific institution in Pakistan"],
            "suggestions": ["Name 1-2 specific professors at target university","Include one quantifiable achievement","Make Pakistan impact plan concrete and specific"]
        }

    # ── REJECTION SIM ─────────────────────────────────────
    def simulate_rejection(self, profile):
        if self.client:
            sys = "Scholarship committee. Respond in valid JSON only."
            prompt = f"""Analyze rejection risk. ONLY valid JSON:
{{"success_probability":<5-90>,"verdict":"<High Risk|Medium Risk|Good Standing|Strong Candidate>","estimated_timeline":"<timeline>","risks":[{{"factor":"f","severity":"High","detail":"d","fix":"f"}}],"top_recommendation":"<action>"}}

Profile: CGPA:{profile.get('cgpa',3.0)}, IELTS:{profile.get('ielts',6.5)}, Research:{profile.get('research','none')}, Leadership:{profile.get('leadership','none')}, Target:{profile.get('target','')}"""
            r = self._call([{"role":"system","content":sys},{"role":"user","content":prompt}], 900)
            if r:
                try:
                    m = re.search(r'\{[\s\S]*\}', r)
                    if m: return json.loads(m.group())
                except: pass

        cgpa = float(profile.get("cgpa", 3.0))
        ielts = float(profile.get("ielts", 6.5))
        score = 55
        risks = []
        if cgpa < 3.0: score -= 30; risks.append({"factor":"Critical CGPA","severity":"High","detail":f"CGPA {cgpa} disqualifies from 80% of international scholarships.","fix":"Apply HEC Pakistan + CSC China now. Build research for 2 years then reapply."})
        elif cgpa < 3.5: score -= 15; risks.append({"factor":"Below-Average CGPA","severity":"Medium","detail":f"CGPA {cgpa} below competitive threshold (3.5+ preferred).","fix":"Compensate with research publication + exceptional SOP + strong references."})
        else: score += 15
        if ielts < 6.0: score -= 30; risks.append({"factor":"Critical IELTS","severity":"High","detail":f"IELTS {ielts} blocks ALL major scholarships. Minimum is 6.0-6.5 everywhere.","fix":"Register for IELTS immediately. 2 hours/day = 0.5 band improvement per month."})
        elif ielts < 6.5: score -= 20; risks.append({"factor":"Low IELTS","severity":"High","detail":f"IELTS {ielts} blocks Fulbright, Chevening, Australia Awards (all need 6.5+).","fix":"One IELTS retake targeting 6.5+ unlocks 8 additional scholarships."})
        else: score += 12
        if profile.get("research","none") in ["none","minimal"]: score -= 15; risks.append({"factor":"No Research","severity":"Medium","detail":"No publications weakens PhD applications significantly.","fix":"Contact professor for research collaboration. Even conference abstract helps."})
        else: score += 10
        if profile.get("leadership","none") in ["none","minimal"]: score -= 10; risks.append({"factor":"Leadership Gap","severity":"Medium","detail":"Chevening requires 2800+ hours leadership. Fulbright/Rhodes heavily value this.","fix":"Start leading ANY initiative NOW. Document with numbers and impact."})
        risks.append({"factor":"SOP Quality","severity":"Medium","detail":"70% rejections are SOP-related. Generic SOPs are immediately rejected.","fix":"Use SOP Improve feature. 3+ revision rounds. Get professor feedback."})
        score = max(8, min(90, score))
        verdict = "High Risk" if score<35 else "Medium Risk" if score<60 else "Good Standing" if score<80 else "Strong Candidate"
        return {"success_probability":score,"verdict":verdict,"estimated_timeline":"18-24 months prep needed" if score<35 else "6-12 months improvement" if score<60 else "Ready — focus on SOP","risks":risks,"top_recommendation":risks[0]["fix"] if risks else "Perfect your SOP"}

    # ── EVALUATE INTERVIEW ────────────────────────────────
    def evaluate_answer(self, question, answer):
        if self.client:
            sys = "Scholarship interview panelist. Respond in valid JSON only."
            prompt = f"""Evaluate answer. ONLY valid JSON:
{{"clarity":<0-25>,"relevance":<0-25>,"evidence":<0-25>,"communication":<0-25>,"grade":"<A+/A/B+/B/C+/C>","strengths":["s1","s2"],"improvements":["i1","i2"],"model_answer_tip":"<tip>"}}

Q: {question}
A: {answer}"""
            r = self._call([{"role":"system","content":sys},{"role":"user","content":prompt}], 600)
            if r:
                try:
                    m = re.search(r'\{[\s\S]*\}', r)
                    if m:
                        data = json.loads(m.group())
                        data["total"] = data.get("clarity",0)+data.get("relevance",0)+data.get("evidence",0)+data.get("communication",0)
                        return data
                except: pass

        words = len(answer.split())
        has_ex = any(k in answer.lower() for k in ["when","example","result","achieved","project","team"])
        has_num = bool(re.search(r'\d+', answer))
        cl = min(23, 10 + words//12); rel = 20 if len(answer)>150 else 12; ev = 22 if (has_ex and has_num) else 16 if has_ex else 10; com = 20 if words>80 else 12
        total = cl+rel+ev+com
        strengths = ["Good length" if words>100 else "Concise", "Specific example included" if has_ex else "Direct answer"]
        improvements = ["Add STAR format: Situation→Task→Action→Result" if not has_ex else "Good structure ✅", "Add numbers/metrics: 'led 12 people', 'improved 35%'" if not has_num else "Good metrics ✅"]
        return {"clarity":cl,"relevance":rel,"evidence":ev,"communication":com,"total":total,"grade":"A" if total>85 else "B+" if total>75 else "B" if total>65 else "C+","strengths":strengths,"improvements":improvements,"model_answer_tip":"30s context + 60s example with measurable result + 30s connect to Pakistan impact."}

    # ── IELTS PROMPT ──────────────────────────────────────
    def ielts_prompt(self, part, topic):
        if self.client:
            r = self._call([{"role":"system","content":"Expert IELTS examiner."},{"role":"user","content":f"Generate IELTS Speaking {part} prompt for: {topic}. Include: prompt card, timing, Band 7+ vocabulary, common mistakes, model opening sentence."}], 700)
            if r: return r

        topics = {
            "Education": "Describe a teacher who significantly influenced you.",
            "Technology": "Describe a technology that changed your daily life.",
            "Environment": "Describe an environmental problem and its solutions.",
            "Culture": "Describe a cultural tradition meaningful to you.",
            "Random": "Describe a significant challenge you overcame."
        }
        q = topics.get(topic, topics["Random"])
        return f"""**🎤 IELTS Speaking {part} — {topic}**

📋 **Prompt:** *"{q}"*
**Say:** What/who + When + Why significant + How it impacted you

⏱️ 1 min prep → 2 min speaking

🎯 **Band 7+ vocabulary:** remarkable, transformative, profound, consequently, furthermore, notably

✅ **Model opening:** "This is something that profoundly shaped my perspective because..."
❌ **Avoid:** Memorized answers, one-word responses, speaking too fast

💡 **Band 7 = natural pace + varied vocab + few errors. Band 8 = all that + idiomatic expressions.**"""

    # ── ROADMAP ───────────────────────────────────────────
    def roadmap(self, profile):
        if self.client:
            cgpa = profile.get("cgpa", 3.0)
            ielts = profile.get("ielts", 6.5)
            field = profile.get("field", "General")
            r = self._call([{"role":"system","content":"Scholarship strategy expert. Be specific with real 2026 deadlines."},{"role":"user","content":f"Create personalized 12-month scholarship roadmap: CGPA:{cgpa}, IELTS:{ielts}, Field:{field}, Research:{profile.get('research','none')}, Leadership:{profile.get('leadership','none')}"}], 1800)
            if r: return r
        return self._roadmap(profile)


# ══════════════════════════════════════════════════════════
# STREAMLIT APP
# ══════════════════════════════════════════════════════════
st.set_page_config(page_title="ScholarAI Elite", page_icon="🎓", layout="wide")

# ── CSS ───────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

:root {
  --cyan: #00ffe0; --blue: #0070ff; --purple: #7000ff;
  --pink: #ff003c; --bg: #050510; --card: rgba(255,255,255,0.04);
  --border: rgba(0,255,224,0.15); --text: #e0e8ff; --sub: #7080a0;
}
* { font-family: 'Space Grotesk', sans-serif; }
.stApp { background: var(--bg); color: var(--text); }
.stApp::before {
  content: ''; position: fixed; inset: 0; z-index: -1;
  background: radial-gradient(ellipse 80% 60% at 20% 10%, rgba(0,112,255,0.12) 0%, transparent 60%),
              radial-gradient(ellipse 60% 40% at 80% 80%, rgba(112,0,255,0.10) 0%, transparent 60%),
              radial-gradient(ellipse 40% 30% at 50% 50%, rgba(0,255,224,0.05) 0%, transparent 70%);
}
h1,h2,h3 { font-family: 'Syne', sans-serif !important; }

/* Cards */
.s-card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 16px; padding: 20px; margin: 10px 0;
  backdrop-filter: blur(10px); transition: all 0.3s;
}
.s-card:hover { border-color: rgba(0,255,224,0.4); transform: translateY(-2px); }

/* Metric cards */
.metric-row { display: flex; gap: 12px; flex-wrap: wrap; margin: 16px 0; }
.metric-box {
  flex: 1; min-width: 120px; background: var(--card);
  border: 1px solid var(--border); border-radius: 12px;
  padding: 16px; text-align: center;
}
.metric-val { font-size: 2rem; font-weight: 700; font-family: 'Syne', sans-serif; background: linear-gradient(135deg, var(--cyan), var(--blue)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.metric-lbl { font-size: 0.75rem; color: var(--sub); margin-top: 4px; text-transform: uppercase; letter-spacing: 1px; }

/* Badges */
.badge { display: inline-block; padding: 3px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; margin: 2px; }
.badge-green { background: rgba(0,255,128,0.15); color: #00ff80; border: 1px solid rgba(0,255,128,0.3); }
.badge-red { background: rgba(255,0,60,0.15); color: #ff6080; border: 1px solid rgba(255,0,60,0.3); }
.badge-yellow { background: rgba(255,200,0,0.15); color: #ffcc00; border: 1px solid rgba(255,200,0,0.3); }
.badge-blue { background: rgba(0,112,255,0.15); color: #60a0ff; border: 1px solid rgba(0,112,255,0.3); }

/* Scholarship card */
.sc-card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 14px; padding: 18px; margin: 10px 0;
  border-left: 3px solid var(--cyan); transition: all 0.3s;
}
.sc-card:hover { border-color: var(--cyan); background: rgba(0,255,224,0.05); }
.sc-name { font-size: 1.1rem; font-weight: 700; color: var(--cyan); font-family: 'Syne', sans-serif; }
.sc-country { color: var(--sub); font-size: 0.85rem; }
.sc-amount { color: #90ff90; font-size: 0.9rem; margin: 6px 0; }

/* Chat */
.chat-user { background: rgba(0,112,255,0.15); border: 1px solid rgba(0,112,255,0.3); border-radius: 16px 16px 4px 16px; padding: 14px 18px; margin: 8px 0; margin-left: 15%; }
.chat-ai { background: rgba(0,255,224,0.06); border: 1px solid var(--border); border-radius: 16px 16px 16px 4px; padding: 14px 18px; margin: 8px 0; margin-right: 15%; }
.chat-label { font-size: 0.7rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 6px; }
.label-user { color: var(--blue); }
.label-ai { color: var(--cyan); }

/* Status dot */
.status-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
.dot-green { background: #00ff80; box-shadow: 0 0 8px #00ff80; animation: pulse 2s infinite; }
.dot-red { background: #ff4060; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.5} }

/* Buttons */
.stButton button {
  background: linear-gradient(135deg, var(--blue), var(--purple)) !important;
  color: white !important; border: none !important;
  border-radius: 10px !important; font-weight: 600 !important;
  transition: all 0.3s !important;
}
.stButton button:hover { transform: translateY(-1px) !important; box-shadow: 0 4px 20px rgba(0,112,255,0.4) !important; }

/* Sidebar */
[data-testid="stSidebar"] { background: rgba(5,5,20,0.95) !important; border-right: 1px solid var(--border) !important; }

/* Inputs */
.stTextInput input, .stTextArea textarea, .stSelectbox select {
  background: rgba(255,255,255,0.05) !important;
  border: 1px solid var(--border) !important; color: var(--text) !important;
  border-radius: 10px !important;
}

/* Progress */
.score-bar { background: rgba(255,255,255,0.08); border-radius: 6px; height: 8px; margin: 6px 0; overflow: hidden; }
.score-fill { height: 100%; border-radius: 6px; background: linear-gradient(90deg, var(--blue), var(--cyan)); transition: width 1s; }

/* Hero */
.hero { text-align: center; padding: 40px 20px; }
.hero h1 { font-size: 3rem; font-family: 'Syne', sans-serif; background: linear-gradient(135deg, var(--cyan), var(--blue), var(--purple)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 10px; }
.hero p { color: var(--sub); font-size: 1.1rem; }
</style>
""", unsafe_allow_html=True)


# ── Session State ─────────────────────────────────────────
def init_state():
    defaults = {
        "page": "Dashboard",
        "profile": {"name": "Scholar", "cgpa": 3.5, "ielts": 6.5, "field": "Computer Science", "degree": "Masters", "country": "Any", "research": "minimal", "leadership": "minimal"},
        "chat_history": [],
        "bookmarks": [],
        "manual_api_key": "",
        "setup_done": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ── Cached Resources ──────────────────────────────────────
@st.cache_resource(show_spinner=False)
def get_rag():
    rag = RAGEngine()
    rag.build_index()
    return rag

def get_engine():
    eng = AIEngine()
    eng.set_rag(get_rag())
    return eng


# ── Sidebar ───────────────────────────────────────────────
with st.sidebar:
    st.markdown('<h2 style="font-family:Syne;color:#00ffe0;font-size:1.5rem;">🎓 ScholarAI Elite</h2>', unsafe_allow_html=True)
    st.markdown("---")

    # API Status
    eng_check = get_engine()
    if eng_check.is_active():
        st.markdown('<span class="status-dot dot-green"></span>**Groq AI Active**', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-dot dot-red"></span>**AI Offline (Smart Fallback)**', unsafe_allow_html=True)
        with st.expander("🔑 Enter API Key"):
            k = st.text_input("Groq API Key", type="password", placeholder="gsk_...", key="key_input")
            if st.button("Connect") and k:
                st.session_state.manual_api_key = k
                st.rerun()

    st.markdown("---")

    pages = ["🏠 Dashboard", "🔍 Scholarships", "🤖 AI Chat", "📄 CV Analyzer",
             "✍️ SOP Improve", "🗺️ Roadmap", "⚠️ Rejection Sim",
             "🎤 IELTS Prep", "🎯 Interview Prep", "🔖 Bookmarks"]

    for p in pages:
        if st.button(p, use_container_width=True, key=f"nav_{p}"):
            st.session_state.page = p.split(" ", 1)[1]

    st.markdown("---")
    st.markdown("**Quick Profile**")
    st.session_state.profile["cgpa"] = st.slider("CGPA", 1.0, 4.0, float(st.session_state.profile.get("cgpa", 3.5)), 0.1)
    st.session_state.profile["ielts"] = st.slider("IELTS", 4.0, 9.0, float(st.session_state.profile.get("ielts", 6.5)), 0.5)


# ── Helper Functions ──────────────────────────────────────
def days_left(deadline_str):
    d = datetime.strptime(deadline_str, "%Y-%m-%d").date()
    return (d - date.today()).days

def deadline_badge(dl_str):
    days = days_left(dl_str)
    if days < 0: return '<span class="badge badge-red">Closed</span>'
    elif days <= 30: return f'<span class="badge badge-red">🔴 {days}d left</span>'
    elif days <= 90: return f'<span class="badge badge-yellow">🟡 {days}d left</span>'
    else: return f'<span class="badge badge-green">🟢 {days}d left</span>'

def show_scholarship_card(s, show_bookmark=True):
    dl = datetime.strptime(s["deadline"], "%Y-%m-%d").strftime("%b %d, %Y")
    badge = deadline_badge(s["deadline"])
    bookmarked = s["id"] in st.session_state.bookmarks
    col1, col2 = st.columns([5, 1])
    with col1:
        st.markdown(f"""
        <div class="sc-card">
          <div class="sc-name">{s['name']}</div>
          <div class="sc-country">🌍 {s['country']} &nbsp;|&nbsp; 🎓 {s['degree']} &nbsp;|&nbsp; 📚 {s['field']}</div>
          <div class="sc-amount">💰 {s['amount']}</div>
          <div style="margin:6px 0">
            📅 {dl} {badge} &nbsp;|&nbsp;
            📊 Min CGPA: {s['gpa']} &nbsp;|&nbsp;
            🗣️ IELTS: {s['ielts']}+ &nbsp;|&nbsp;
            ✅ Success: {s['success']}
          </div>
          <div style="color:#7080a0;font-size:0.85rem;">💡 {s['notes']}</div>
          <a href="{s['url']}" target="_blank" style="color:#0070ff;font-size:0.85rem;">🔗 Apply Here</a>
        </div>
        """, unsafe_allow_html=True)
    if show_bookmark:
        with col2:
            st.markdown("<br><br>", unsafe_allow_html=True)
            if st.button("🔖" if not bookmarked else "💾", key=f"bm_{s['id']}_{random.randint(0,9999)}"):
                if s["id"] in st.session_state.bookmarks:
                    st.session_state.bookmarks.remove(s["id"])
                else:
                    st.session_state.bookmarks.append(s["id"])
                st.rerun()

def score_bar(score, max_score=100):
    pct = int((score / max_score) * 100)
    color = "#00ff80" if pct >= 70 else "#ffcc00" if pct >= 50 else "#ff4060"
    st.markdown(f'<div class="score-bar"><div class="score-fill" style="width:{pct}%;background:{color}"></div></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# PAGES
# ══════════════════════════════════════════════════════════

page = st.session_state.page

# ── DASHBOARD ─────────────────────────────────────────────
if page == "Dashboard":
    st.markdown("""
    <div class="hero">
      <h1>🎓 ScholarAI Elite</h1>
      <p>AI-powered scholarship intelligence for Pakistani students · 16 verified scholarships · Class of 2026</p>
    </div>
    """, unsafe_allow_html=True)

    profile = st.session_state.profile
    cgpa = float(profile["cgpa"])
    ielts = float(profile["ielts"])

    # Count matches
    matches = [s for s in SCHOLARSHIPS if cgpa >= s["gpa"] and ielts >= s["ielts"] and days_left(s["deadline"]) > 0]
    urgent = [s for s in matches if days_left(s["deadline"]) <= 60]
    total_funding = len([s for s in matches if "Full" in s["amount"]])

    st.markdown(f"""
    <div class="metric-row">
      <div class="metric-box"><div class="metric-val">{len(matches)}</div><div class="metric-lbl">You Qualify</div></div>
      <div class="metric-box"><div class="metric-val">{len(urgent)}</div><div class="metric-lbl">Urgent (60d)</div></div>
      <div class="metric-box"><div class="metric-val">{total_funding}</div><div class="metric-lbl">Full Funding</div></div>
      <div class="metric-box"><div class="metric-val">{cgpa}</div><div class="metric-lbl">Your CGPA</div></div>
      <div class="metric-box"><div class="metric-val">{ielts}</div><div class="metric-lbl">Your IELTS</div></div>
    </div>
    """, unsafe_allow_html=True)

    # Setup profile
    if not st.session_state.setup_done:
        with st.expander("⚙️ Setup Your Profile", expanded=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                profile["name"] = st.text_input("Your Name", profile.get("name", "Scholar"))
                profile["field"] = st.selectbox("Field of Study", ["Computer Science","Engineering","Business","Medicine","Biology","Economics","Education","Law","Social Sciences","Other"], index=0)
            with col2:
                profile["degree"] = st.selectbox("Target Degree", ["Masters", "PhD", "Both"])
                profile["country"] = st.selectbox("Preferred Country", ["Any","USA","UK","Germany","Australia","Canada","Japan","South Korea","China","Europe","Pakistan"])
            with col3:
                profile["research"] = st.selectbox("Research Experience", ["none","minimal","coursework projects","conference paper","journal publication"])
                profile["leadership"] = st.selectbox("Leadership Experience", ["none","minimal","club member","team lead","president/founder"])
            if st.button("Save Profile ✅"):
                st.session_state.profile = profile
                st.session_state.setup_done = True
                st.success("Profile saved!")
                st.rerun()

    # Top matches
    st.markdown("### 🏆 Your Top Matches")
    for s in matches[:4]:
        show_scholarship_card(s)

    # Upcoming deadlines
    st.markdown("### 📅 Upcoming Deadlines")
    upcoming = sorted([s for s in SCHOLARSHIPS if days_left(s["deadline"]) > 0], key=lambda x: x["deadline"])[:6]
    for s in upcoming:
        dl = datetime.strptime(s["deadline"], "%Y-%m-%d").strftime("%b %d, %Y")
        badge = deadline_badge(s["deadline"])
        st.markdown(f"• **{s['name']}** ({s['country']}) — {dl} {badge}", unsafe_allow_html=True)


# ── SCHOLARSHIPS ──────────────────────────────────────────
elif page == "Scholarships":
    st.markdown("# 🔍 Scholarship Database")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        search = st.text_input("🔎 Search", placeholder="country, field, name...")
    with col2:
        country_f = st.selectbox("Country", ["All"] + sorted(set(s["country"] for s in SCHOLARSHIPS)))
    with col3:
        degree_f = st.selectbox("Degree", ["All", "Masters", "PhD"])
    with col4:
        min_only = st.checkbox("✅ I Qualify Only", value=False)

    cgpa = float(st.session_state.profile["cgpa"])
    ielts = float(st.session_state.profile["ielts"])

    filtered = SCHOLARSHIPS.copy()
    if search:
        q = search.lower()
        filtered = [s for s in filtered if q in s["name"].lower() or q in s["country"].lower() or q in s["field"].lower()]
    if country_f != "All":
        filtered = [s for s in filtered if country_f in s["country"]]
    if degree_f != "All":
        filtered = [s for s in filtered if degree_f in s["degree"]]
    if min_only:
        filtered = [s for s in filtered if cgpa >= s["gpa"] and ielts >= s["ielts"]]

    st.markdown(f"**Showing {len(filtered)} scholarships**")
    for s in filtered:
        show_scholarship_card(s)


# ── AI CHAT ───────────────────────────────────────────────
elif page == "AI Chat":
    st.markdown("# 🤖 AI Scholarship Advisor")

    engine = get_engine()
    status = "🟢 Groq AI Active" if engine.is_active() else "🟡 Smart Fallback Mode (full data available)"
    st.info(status)

    # Quick questions
    quick = ["Which scholarships match my CGPA?", "How to write a winning SOP?", "What to do 6 months before deadline?", "How to improve my IELTS fast?", "What are upcoming deadlines?", "How to get strong reference letters?"]
    cols = st.columns(3)
    for i, q in enumerate(quick):
        with cols[i % 3]:
            if st.button(q, key=f"qq_{i}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q})
                with st.spinner("Thinking..."):
                    reply = engine.chat(q, st.session_state.profile, st.session_state.chat_history)
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
                st.rerun()

    # Chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user"><div class="chat-label label-user">YOU</div>{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-ai"><div class="chat-label label-ai">SCHOLARAI</div>{msg["content"]}</div>', unsafe_allow_html=True)

    # Input
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_input("Ask anything about scholarships...", key="chat_input", label_visibility="collapsed")
    with col2:
        send = st.button("Send ⚡", use_container_width=True)

    if send and user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.spinner("Searching database..."):
            reply = engine.chat(user_input, st.session_state.profile, st.session_state.chat_history)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()


# ── CV ANALYZER ───────────────────────────────────────────
elif page == "CV Analyzer":
    st.markdown("# 📄 CV Analyzer")
    engine = get_engine()

    tab1, tab2 = st.tabs(["📋 Paste Text", "📁 Upload PDF"])

    with tab1:
        cv_text = st.text_area("Paste your CV here", height=300, placeholder="Copy and paste your entire CV content...")
        if st.button("Analyze CV 🔍", use_container_width=True) and cv_text:
            with st.spinner("Analyzing your CV..."):
                result = engine.analyze_cv(cv_text)

            score = result.get("ats_score", 0)
            grade = result.get("grade", "C")
            col1, col2 = st.columns([1, 3])
            with col1:
                color = "#00ff80" if score>=70 else "#ffcc00" if score>=50 else "#ff4060"
                st.markdown(f'<div style="text-align:center;font-size:4rem;color:{color};font-family:Syne;">{score}</div><div style="text-align:center;color:#7080a0;">ATS Score</div>', unsafe_allow_html=True)
                st.markdown(f'<div style="text-align:center;font-size:2rem;font-family:Syne;color:{color};">{grade}</div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f"**Assessment:** {result.get('assessment','')}")
                score_bar(score)
                st.markdown(f"**Sections Found:** " + ", ".join(result.get("sections_found", [])))
                st.markdown(f"**Sections Missing:** " + ", ".join(result.get("sections_missing", [])))

            col3, col4 = st.columns(2)
            with col3:
                st.markdown("**🔴 Weaknesses:**")
                for w in result.get("weaknesses", []):
                    st.markdown(f"• {w}")
            with col4:
                st.markdown("**✅ Improvements:**")
                for i in result.get("improvements", []):
                    st.markdown(f"• {i}")

            st.markdown("**🔑 Missing Keywords:** " + ", ".join(result.get("missing_keywords", [])))

    with tab2:
        if PDF_OK:
            uploaded = st.file_uploader("Upload CV (PDF)", type=["pdf"])
            if uploaded:
                import pdfplumber
                with pdfplumber.open(uploaded) as pdf:
                    text = "\n".join(p.extract_text() or "" for p in pdf.pages)
                st.text_area("Extracted Text", text[:2000], height=200)
                if st.button("Analyze Uploaded CV"):
                    with st.spinner("Analyzing..."):
                        result = engine.analyze_cv(text)
                    st.json(result)
        else:
            st.warning("Install pdfplumber for PDF upload support.")


# ── SOP IMPROVE ───────────────────────────────────────────
elif page == "SOP Improve":
    st.markdown("# ✍️ SOP Improver")
    engine = get_engine()

    target = st.selectbox("Target Scholarship", ["Fulbright USA", "Chevening UK", "Gates Cambridge", "DAAD Germany", "Australia Awards", "CSC China", "Commonwealth UK", "Other"])
    original = st.text_area("Paste your current SOP", height=300, placeholder="Paste your Statement of Purpose here...")

    if st.button("✨ Rewrite & Improve", use_container_width=True) and original:
        with st.spinner("Rewriting your SOP..."):
            result = engine.rewrite_sop(original, target)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Before Score:** {result.get('score_before', 0)}/100")
            score_bar(result.get("score_before", 0))
        with col2:
            st.markdown(f"**After Score:** {result.get('score_after', 0)}/100")
            score_bar(result.get("score_after", 0))

        st.markdown("**✅ Rewritten SOP:**")
        st.markdown(f'<div class="s-card">{result.get("rewritten_sop","")}</div>', unsafe_allow_html=True)

        col3, col4 = st.columns(2)
        with col3:
            st.markdown("**Changes Made:**")
            for c in result.get("changes", []):
                st.markdown(f"• {c}")
        with col4:
            st.markdown("**Further Suggestions:**")
            for s in result.get("suggestions", []):
                st.markdown(f"• {s}")


# ── ROADMAP ───────────────────────────────────────────────
elif page == "Roadmap":
    st.markdown("# 🗺️ Personalized Roadmap")
    engine = get_engine()

    profile = st.session_state.profile
    col1, col2, col3 = st.columns(3)
    with col1:
        profile["field"] = st.text_input("Field of Study", profile.get("field", "Computer Science"))
    with col2:
        profile["degree"] = st.selectbox("Target Degree", ["Masters", "PhD"])
    with col3:
        target_year = st.selectbox("Target Enrollment", ["2026", "2027"])

    if st.button("Generate My Roadmap 🗺️", use_container_width=True):
        with st.spinner("Creating your personalized plan..."):
            result = engine.roadmap(profile)
        st.markdown(f'<div class="s-card">{result}</div>', unsafe_allow_html=True)


# ── REJECTION SIM ─────────────────────────────────────────
elif page == "Rejection Sim":
    st.markdown("# ⚠️ Rejection Risk Analyzer")
    engine = get_engine()

    profile = dict(st.session_state.profile)
    col1, col2 = st.columns(2)
    with col1:
        profile["target"] = st.selectbox("Target Scholarship", ["Fulbright","Chevening","Gates Cambridge","DAAD","Australia Awards","CSC China","Commonwealth","Stipendium Hungaricum"])
        profile["research"] = st.selectbox("Research Experience", ["none","minimal","coursework projects","conference paper","journal publication"])
    with col2:
        profile["leadership"] = st.selectbox("Leadership Experience", ["none","minimal","club member","team lead","president/founder"])
        profile["work_exp"] = st.selectbox("Work Experience", ["none","<1 year","1-2 years","2+ years","5+ years"])

    if st.button("Analyze My Chances ⚠️", use_container_width=True):
        with st.spinner("Running analysis..."):
            result = engine.simulate_rejection(profile)

        score = result.get("success_probability", 50)
        verdict = result.get("verdict", "Medium Risk")
        color = "#00ff80" if score >= 70 else "#ffcc00" if score >= 40 else "#ff4060"

        col1, col2 = st.columns([1, 3])
        with col1:
            st.markdown(f'<div style="text-align:center;font-size:4rem;font-family:Syne;color:{color};">{score}%</div><div style="text-align:center;color:#7080a0;">Success Probability</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="text-align:center;margin-top:8px;color:{color};font-weight:700;">{verdict}</div>', unsafe_allow_html=True)
        with col2:
            score_bar(score)
            st.markdown(f"**Timeline:** {result.get('estimated_timeline','')}")
            st.markdown(f"**#1 Action:** {result.get('top_recommendation','')}")

        st.markdown("**Risk Factors:**")
        for risk in result.get("risks", []):
            sev = risk.get("severity", "Medium")
            badge = "badge-red" if sev == "High" else "badge-yellow" if sev == "Medium" else "badge-blue"
            st.markdown(f'<div class="s-card"><span class="badge {badge}">{sev}</span> <strong>{risk["factor"]}</strong><br><small style="color:#7080a0">{risk["detail"]}</small><br>✅ <em>{risk["fix"]}</em></div>', unsafe_allow_html=True)


# ── IELTS PREP ────────────────────────────────────────────
elif page == "IELTS Prep":
    st.markdown("# 🎤 IELTS Preparation")
    engine = get_engine()

    tab1, tab2 = st.tabs(["📋 Mock Prompts", "📊 IELTS Guide"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            part = st.selectbox("Speaking Part", ["Part 1 (Introduction)", "Part 2 (Long Turn)", "Part 3 (Discussion)"])
        with col2:
            topic = st.selectbox("Topic", ["Education", "Technology", "Environment", "Culture", "Work & Career", "Health", "Random"])

        if st.button("Generate Prompt 🎤", use_container_width=True):
            with st.spinner("Generating prompt..."):
                result = engine.ielts_prompt(part, topic)
            st.markdown(f'<div class="s-card">{result}</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown(KB["ielts"])


# ── INTERVIEW PREP ────────────────────────────────────────
elif page == "Interview Prep":
    st.markdown("# 🎯 Interview Preparation")
    engine = get_engine()

    questions = [
        "Tell me about yourself and why you're applying for this scholarship.",
        "Why do you want to study in [country] specifically?",
        "What is your most significant achievement?",
        "How will this scholarship help you contribute to Pakistan?",
        "What are your weaknesses and how do you address them?",
        "Where do you see yourself in 10 years?",
        "Why should we choose you over other equally qualified candidates?",
        "Describe a challenge you overcame and what you learned.",
    ]

    mode = st.radio("Mode", ["Single Question Practice", "Mock Interview (5 Questions)"], horizontal=True)

    if mode == "Single Question Practice":
        question = st.selectbox("Select Question", questions + ["Custom Question"])
        if question == "Custom Question":
            question = st.text_input("Enter your custom question")

        answer = st.text_area("Your Answer", height=200, placeholder="Type your answer here... (aim for 200-280 words)")

        if st.button("Evaluate My Answer 🎯", use_container_width=True) and answer:
            with st.spinner("Evaluating..."):
                result = engine.evaluate_answer(question, answer)

            total = result.get("total", 0)
            grade = result.get("grade", "B")
            color = "#00ff80" if total >= 80 else "#ffcc00" if total >= 60 else "#ff4060"

            col1, col2, col3, col4, col5 = st.columns(5)
            for col, label, key in [(col1, "Clarity", "clarity"), (col2, "Relevance", "relevance"), (col3, "Evidence", "evidence"), (col4, "Communication", "communication"), (col5, "Total", "total")]:
                with col:
                    val = result.get(key, 0)
                    max_v = 100 if key == "total" else 25
                    c = color if key == "total" else "#60a0ff"
                    st.markdown(f'<div style="text-align:center;font-size:1.8rem;color:{c};font-family:Syne;">{val}</div><div style="text-align:center;color:#7080a0;font-size:0.8rem;">{label}</div>', unsafe_allow_html=True)

            col6, col7 = st.columns(2)
            with col6:
                st.markdown("**Strengths:**")
                for s in result.get("strengths", []): st.markdown(f"✅ {s}")
            with col7:
                st.markdown("**Improvements:**")
                for i in result.get("improvements", []): st.markdown(f"📌 {i}")

            st.info(f"💡 **Pro Tip:** {result.get('model_answer_tip', '')}")

    else:
        st.markdown("**5-Question Mock Interview**")
        selected_q = random.sample(questions, 5)
        for i, q in enumerate(selected_q):
            st.markdown(f"**Q{i+1}: {q}**")
            ans = st.text_area(f"Answer {i+1}", key=f"mock_{i}", height=120)

        if st.button("Submit Mock Interview", use_container_width=True):
            total_score = 0
            for i, q in enumerate(selected_q):
                ans = st.session_state.get(f"mock_{i}", "")
                if ans:
                    result = engine.evaluate_answer(q, ans)
                    total_score += result.get("total", 0)
                    with st.expander(f"Q{i+1} Feedback — Grade: {result.get('grade', 'B')}"):
                        st.markdown(f"Score: {result.get('total', 0)}/100")
                        for s in result.get("strengths", []): st.markdown(f"✅ {s}")
                        for imp in result.get("improvements", []): st.markdown(f"📌 {imp}")
            avg = total_score // 5
            st.markdown(f"**🏆 Overall Interview Score: {avg}/100**")
            score_bar(avg)


# ── BOOKMARKS ─────────────────────────────────────────────
elif page == "Bookmarks":
    st.markdown("# 🔖 Saved Scholarships")
    bookmarked = [s for s in SCHOLARSHIPS if s["id"] in st.session_state.bookmarks]

    if not bookmarked:
        st.info("No bookmarks yet. Browse scholarships and click 🔖 to save them.")
    else:
        st.markdown(f"**{len(bookmarked)} saved scholarships**")
        for s in bookmarked:
            show_scholarship_card(s)

        if st.button("Clear All Bookmarks"):
            st.session_state.bookmarks = []
            st.rerun()
