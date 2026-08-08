import re
from typing import Dict, List, Tuple
from src.skill_extractor import SkillExtractor

# Related skill mappings for semantic partial matching
RELATED_SKILLS_MAP = {
    "PyTorch": ["TensorFlow", "Deep Learning", "Neural Networks"],
    "TensorFlow": ["PyTorch", "Deep Learning", "Keras"],
    "Amazon Web Services": ["Google Cloud Platform", "Microsoft Azure", "Cloud Computing"],
    "Google Cloud Platform": ["Amazon Web Services", "Microsoft Azure", "Cloud Computing"],
    "Microsoft Azure": ["Amazon Web Services", "Google Cloud Platform", "Cloud Computing"],
    "Kubernetes": ["Docker", "Containerization"],
    "Docker": ["Containerization", "Kubernetes"],
    "React": ["JavaScript", "TypeScript", "HTML/CSS"],
    "Node.js": ["JavaScript", "REST API"],
    "FastAPI": ["Python", "REST API", "Flask"],
    "Scikit-Learn": ["Machine Learning", "Python", "Predictive Modeling"],
    "XGBoost": ["Machine Learning", "Scikit-Learn"],
    "Natural Language Processing": ["Machine Learning", "Deep Learning"],
    "Computer Vision": ["Deep Learning", "Machine Learning"],
    "SQL": ["NoSQL", "Data Engineering"],
    "NoSQL": ["SQL", "Data Engineering"]
}

class SemanticMatcher:
    def __init__(self, extractor: SkillExtractor = None):
        self.extractor = extractor or SkillExtractor()

    def compare_resume_to_jd(self, resume_text: str, jd_text: str) -> Dict:
        """
        Executes complete comparative analysis between resume and JD.
        Returns match score, matched skills, partially matched skills, missing skills,
        and summary evaluation.
        """
        jd_requirements = self.extractor.extract_jd_requirements(jd_text)
        resume_skills_by_cat = self.extractor.extract_skills_from_text(resume_text)
        
        # Flatten resume skills into set of canonical names
        resume_canonical_skills = {}
        for cat, items in resume_skills_by_cat.items():
            for item in items:
                resume_canonical_skills[item["canonical"]] = item["context"]

        matched_skills = []
        partially_matched_skills = []
        missing_skills = []

        resume_lower = resume_text.lower()

        for req in jd_requirements:
            skill = req["skill"]
            category = req["category"]
            req_type = req["requirement_type"]

            # 1. Check direct match
            if skill in resume_canonical_skills:
                matched_skills.append({
                    "skill": skill,
                    "requirement_type": req_type,
                    "where_found": resume_canonical_skills[skill],
                    "match_type": "Direct Match"
                })
                continue

            # Check if skill name appears in resume text directly
            skill_pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(skill_pattern, resume_lower):
                matched_skills.append({
                    "skill": skill,
                    "requirement_type": req_type,
                    "where_found": f"Explicitly mentioned in resume content",
                    "match_type": "Keyword Match"
                })
                continue

            # 2. Check partial match via related skills
            related_found = []
            related_candidates = RELATED_SKILLS_MAP.get(skill, [])
            for rel in related_candidates:
                if rel in resume_canonical_skills:
                    related_found.append(rel)

            if related_found:
                rel_names = ", ".join(related_found)
                partially_matched_skills.append({
                    "skill": skill,
                    "requirement_type": req_type,
                    "related_experience": f"Candidate has experience with related skill(s): {rel_names}",
                    "reason": f"Required '{skill}', but resume explicitly highlights '{rel_names}'. Experience is transferable, but direct framework/tool experience is omitted."
                })
                continue

            # 3. Check partial match by category overlap
            cat_skills_in_resume = [item["canonical"] for item in resume_skills_by_cat.get(category, [])]
            if cat_skills_in_resume:
                skills_str = ", ".join(cat_skills_in_resume[:3])
                partially_matched_skills.append({
                    "skill": skill,
                    "requirement_type": req_type,
                    "related_experience": f"General domain experience in {category} ({skills_str})",
                    "reason": f"Demonstrated background in {category}, but '{skill}' specifically is not explicitly documented."
                })
                continue

            # 4. Otherwise, MISSING
            missing_skills.append({
                "skill": skill,
                "requirement_type": req_type,
                "category": category
            })

        total_required = len(jd_requirements)
        n_matched = len(matched_skills)
        n_partial = len(partially_matched_skills)
        n_missing = len(missing_skills)

        if total_required > 0:
            match_score = round(((n_matched + 0.5 * n_partial) / total_required) * 100, 1)
        else:
            match_score = 0.0

        return {
            "match_score": match_score,
            "total_required_skills": total_required,
            "matched_count": n_matched,
            "partial_count": n_partial,
            "missing_count": n_missing,
            "matched_skills": matched_skills,
            "partially_matched_skills": partially_matched_skills,
            "missing_skills": missing_skills,
            "jd_experience": self.extractor.extract_years_experience(jd_text),
            "resume_experience": self.extractor.extract_years_experience(resume_text)
        }
