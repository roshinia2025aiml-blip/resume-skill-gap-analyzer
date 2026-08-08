import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.skill_extractor import SkillExtractor
from src.semantic_matcher import SemanticMatcher
from src.report_generator import generate_structured_report

def run_demo():
    sample_resume = """
    JOHN DOE
    Senior Machine Learning Engineer & AI Specialist
    
    EXPERIENCE:
    - 4+ years of professional experience in Machine Learning and Data Science.
    - Expert in Python, PyTorch, Scikit-Learn, and SQL.
    - Built and deployed NLP text classification models using Transformers (BERT/DistilBERT) and SpaCy.
    - Integrated model serving REST APIs using FastAPI and Docker.
    - Worked on Google Cloud Platform (GCP - BigQuery, Vertex AI) for data warehousing.
    - Demonstrated strong problem solving and cross-functional teamwork in Agile/Scrum environments.
    """

    sample_jd = """
    Job Title: Senior Machine Learning Engineer

    Requirements:
    - 4+ years of professional experience in Machine Learning.
    - Proficiency in Python, PyTorch, or TensorFlow.
    - Experience in Natural Language Processing (NLP) and Large Language Models.
    - Hands-on experience with SQL, Docker, and CI/CD pipelines.
    - Cloud experience with Amazon Web Services (AWS) or Google Cloud Platform (GCP).
    - Knowledge of Kubernetes (K8s) and Microservices architecture (Nice-to-have).
    - AWS Machine Learning Specialty certification (Nice-to-have).
    - Excellent Problem Solving and Teamwork & Collaboration skills.
    """

    extractor = SkillExtractor()
    matcher = SemanticMatcher(extractor)

    results = matcher.compare_resume_to_jd(sample_resume, sample_jd)
    report = generate_structured_report(results)

    print("==================================================")
    print("DEMO RESUME SKILL-GAP REPORT OUTPUT:")
    print("==================================================")
    print(report)
    print("==================================================")

if __name__ == "__main__":
    run_demo()
