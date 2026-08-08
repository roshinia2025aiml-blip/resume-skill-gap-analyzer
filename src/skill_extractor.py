import re
import json
import os
from typing import Dict, List, Set, Tuple

class SkillExtractor:
    def __init__(self, taxonomy_path: str = None):
        if taxonomy_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            taxonomy_path = os.path.join(base_dir, "data", "skills_taxonomy.json")
        
        self.taxonomy = self._load_taxonomy(taxonomy_path)
        self.alias_to_canonical = self._build_alias_map()

    def _load_taxonomy(self, path: str) -> Dict:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _build_alias_map(self) -> Dict[str, Tuple[str, str]]:
        """Maps synonym/alias strings -> (canonical_skill_name, category)"""
        alias_map = {}
        for category, skills in self.taxonomy.items():
            for canonical, aliases in skills.items():
                alias_map[canonical.lower()] = (canonical, category)
                for alias in aliases:
                    alias_map[alias.lower()] = (canonical, category)
        return alias_map

    def extract_skills_from_text(self, text: str) -> Dict[str, List[Dict[str, str]]]:
        """
        Scans text for taxonomy skills, returning found canonical skills grouped by category,
        along with match context snippet.
        """
        text_lower = text.lower()
        found_skills = {}

        for category, skills in self.taxonomy.items():
            found_skills[category] = []
            for canonical, aliases in skills.items():
                all_terms = [canonical] + aliases
                matched = False
                matched_snippet = ""

                for term in all_terms:
                    # Word boundary search
                    pattern = r'\b' + re.escape(term.lower()) + r'\b'
                    match = re.search(pattern, text_lower)
                    if match:
                        matched = True
                        start = max(0, match.start() - 30)
                        end = min(len(text), match.end() + 30)
                        matched_snippet = text[start:end].replace('\n', ' ').strip()
                        break

                if matched:
                    found_skills[category].append({
                        "canonical": canonical,
                        "context": f"...{matched_snippet}..." if matched_snippet else "Explicitly mentioned"
                    })

        return found_skills

    def extract_jd_requirements(self, jd_text: str) -> List[Dict]:
        """
        Extracts skills from JD and categorizes each as 'Must-have' or 'Nice-to-have'
        based on nearby language markers.
        """
        extracted_skills = self.extract_skills_from_text(jd_text)
        jd_lower = jd_text.lower()
        requirements = []

        # Sections split if available
        preferred_section_start = max(
            jd_lower.find("preferred"),
            jd_lower.find("nice-to-have"),
            jd_lower.find("nice to have"),
            jd_lower.find("bonus"),
            jd_lower.find("plus")
        )

        for category, skill_list in extracted_skills.items():
            for skill_info in skill_list:
                canonical = skill_info["canonical"]
                alias_terms = self.taxonomy.get(category, {}).get(canonical, []) + [canonical]
                
                is_nice_to_have = False
                for term in alias_terms:
                    pos = jd_lower.find(term.lower())
                    if pos != -1 and preferred_section_start != -1 and pos >= preferred_section_start:
                        is_nice_to_have = True
                        break

                req_type = "Nice-to-have" if is_nice_to_have else "Must-have"
                requirements.append({
                    "skill": canonical,
                    "category": category,
                    "requirement_type": req_type,
                    "jd_context": skill_info["context"]
                })

        return requirements

    def extract_years_experience(self, text: str) -> str:
        """Extracts required or claimed years of experience (e.g. '4+ years')"""
        pattern = r'(\d+\+?\s*(?:-\s*\d+)?\s*(?:years?|yrs?)(?:\s*of\s*experience)?)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            return ", ".join(matches[:3])
        return "Not explicitly specified"
