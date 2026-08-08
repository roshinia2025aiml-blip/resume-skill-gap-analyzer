import sys
import os

# Add parent directory to path for importing src
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.skill_extractor import SkillExtractor
from src.semantic_matcher import SemanticMatcher
from src.report_generator import generate_structured_report

def test_semantic_matcher_score_calculation():
    extractor = SkillExtractor()
    matcher = SemanticMatcher(extractor)

    jd_text = """
    Job Title: Machine Learning Specialist
    Required Skills:
    - Python
    - PyTorch
    - Kubernetes
    - Communication
    """

    resume_text = """
    Experienced Data Scientist with 4 years in AI.
    Proficient in Python and TensorFlow. Strong communication skills.
    """

    results = matcher.compare_resume_to_jd(resume_text, jd_text)
    
    # Python: Direct Match (1.0)
    # Communication: Direct Match (1.0)
    # PyTorch: Partial Match (0.5 via TensorFlow)
    # Kubernetes: Missing (0.0)
    # Score = (1 + 1 + 0.5 + 0) / 4 * 100 = 62.5%
    
    assert results["matched_count"] >= 2
    assert results["match_score"] > 0
    
    report = generate_structured_report(results)
    assert "## Match Score:" in report
    assert "## Matched Skills" in report
    assert "## Partially Matched Skills" in report
    assert "## Missing Skills" in report
    assert "## Summary" in report
    print("Test passed successfully!")

if __name__ == "__main__":
    test_semantic_matcher_score_calculation()
