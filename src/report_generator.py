from typing import Dict, List

# Predefined actionable recommendations database
SUGGESTIONS_DB = {
    "PyTorch": "Add a recent deep learning project utilizing PyTorch (e.g., fine-tuning a transformer model or custom CV pipeline) or highlight transferable experience from TensorFlow.",
    "TensorFlow": "Mention any neural network modeling projects built with TensorFlow/Keras or highlight PyTorch equivalence in bullet points.",
    "Google Cloud Platform": "Document cloud project deployments using GCP services (BigQuery, Vertex AI, GCS) or take the GCP Associate Cloud Engineer path.",
    "Amazon Web Services": "Rephrase existing cloud infrastructure bullets to mention specific AWS services used (EC2, S3, SageMaker) or pursue the AWS ML Specialty certification.",
    "Kubernetes": "Include container orchestration details in your work history (e.g., deploying Docker containers to Kubernetes / Helm charts).",
    "Docker": "Add containerization details to your project descriptions, specifying Dockerfile creation and multi-container docker-compose setups.",
    "CI/CD": "Mention automated testing, GitHub Actions workflows, or deployment automation pipelines built for past projects.",
    "MLOps": "Incorporate MLOps tools like MLflow, DVC, or Feast into your model lifecycle bullet points.",
    "Microservices": "Detail how backend APIs or services were decoupled into microservice architectures using FastAPI, Docker, or gRPC.",
    "React": "Highlight front-end UI projects or components built with React/TypeScript and connect them to backend API endpoints.",
    "Agile/Scrum": "Emphasize experience participating in 2-week sprints, Jira ticket tracking, and cross-functional team standups."
}

def generate_suggestion_for_skill(skill_name: str, category: str = "") -> str:
    """Returns customized actionable career coaching advice for a skill gap."""
    if skill_name in SUGGESTIONS_DB:
        return SUGGESTIONS_DB[skill_name]
    
    cat_lower = category.lower()
    if "technical" in cat_lower or "framework" in cat_lower:
        return f"Add a targeted hands-on project demonstrating practical implementation of {skill_name}, and list specific metrics or outcomes achieved."
    elif "tool" in cat_lower or "cloud" in cat_lower:
        return f"Highlight exposure to {skill_name} in your tools section or take a certified online course (e.g., Coursera / Udemy) to bridge this tool gap."
    elif "soft" in cat_lower:
        return f"Rephrase existing bullet points to showcase demonstrated impact in {skill_name} (e.g., leading cross-functional reviews, mentoring peers)."
    elif "certif" in cat_lower:
        return f"Consider completing the official {skill_name} exam or list in-progress preparation on your resume."
    else:
        return f"Incorporate keywords related to {skill_name} into your professional summary or work history bullet points."

def generate_summary(results: Dict) -> str:
    """Generates a 2-3 sentence overall assessment of resume fit."""
    score = results["match_score"]
    matched = results["matched_count"]
    missing = results["missing_count"]
    
    if score >= 80:
        return f"The candidate demonstrates an outstanding fit for this role with a match score of {score}%, covering {matched} required key skills directly. Minor gaps in nice-to-have tools can easily be addressed with quick resume rephrasing or minor project highlights. Overall, the resume is strongly aligned for an interview call."
    elif score >= 50:
        return f"The candidate presents a solid foundation with a {score}% match score, exhibiting strong core competencies but leaving several critical skill gaps unaddressed. By tailoring existing bullet points to highlight transferable experience and addressing the {missing} missing skills through targeted project descriptions, fit can be substantially improved. Recommended for tailored resubmission."
    else:
        return f"The candidate's current resume shows a low match score of {score}% with significant skill gaps across key required domains. Additional hands-on projects, framework certifications, and structural resume optimization are recommended before applying to this position."

def generate_structured_report(results: Dict) -> str:
    """Outputs structured skill-gap report matching the exact prompt output format."""
    lines = []
    
    # 1. Match Score
    lines.append(f"## Match Score: {results['match_score']}%")
    lines.append("")
    
    # 2. Matched Skills
    lines.append("## Matched Skills")
    if results["matched_skills"]:
        for item in results["matched_skills"]:
            lines.append(f"- {item['skill']}: {item['where_found']}")
    else:
        lines.append("- None directly matched.")
    lines.append("")
    
    # 3. Partially Matched Skills
    lines.append("## Partially Matched Skills")
    if results["partially_matched_skills"]:
        for item in results["partially_matched_skills"]:
            lines.append(f"- {item['skill']}: {item['related_experience']} — {item['reason']}")
    else:
        lines.append("- None partially matched.")
    lines.append("")
    
    # 4. Missing Skills
    lines.append("## Missing Skills")
    if results["missing_skills"]:
        for item in results["missing_skills"]:
            suggestion = generate_suggestion_for_skill(item['skill'], item.get('category', ''))
            lines.append(f"- {item['skill']}: {suggestion}")
    else:
        lines.append("- None. All required skills were found!")
    lines.append("")
    
    # 5. Summary
    lines.append("## Summary")
    lines.append(generate_summary(results))
    
    return "\n".join(lines)
