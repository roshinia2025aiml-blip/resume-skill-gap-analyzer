import argparse
import sys
import os
import json

# Ensure UTF-8 output encoding for Windows Command Prompt / PowerShell
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Ensure src modules can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.pdf_parser import extract_text
from src.skill_extractor import SkillExtractor
from src.semantic_matcher import SemanticMatcher
from src.report_generator import generate_structured_report

def main():
    parser = argparse.ArgumentParser(
        description="AI Resume & Job Description Skill-Gap Analyzer (CLI for PowerShell / CMD)",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument("-r", "--resume", type=str, help="Path to resume file (.pdf, .docx, .txt) or inline resume text")
    parser.add_argument("-j", "--jd", type=str, help="Path to job description file (.txt, .pdf) or inline JD text")
    parser.add_argument("-s", "--sample", type=str, choices=["ml_engineer", "data_scientist", "fullstack"], help="Use pre-loaded sample job description")
    parser.add_argument("-o", "--output", type=str, help="Path to save the generated markdown report (e.g. report.md)")

    args = parser.parse_args()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    sample_jds_path = os.path.join(base_dir, "data", "sample_jds", "sample_jds.json")
    
    sample_jds = {}
    if os.path.exists(sample_jds_path):
        with open(sample_jds_path, "r", encoding="utf-8") as f:
            sample_jds = json.load(f)

    # Resolve Resume Text
    resume_text = ""
    if args.resume:
        if os.path.exists(args.resume):
            with open(args.resume, "rb") as f:
                resume_text = extract_text(f.read(), args.resume)
        else:
            resume_text = args.resume
    else:
        print("\n=======================================================")
        print("[*] AI Resume & Job Description Skill-Gap Analyzer CLI")
        print("=======================================================\n")
        print("Enter path to your Resume file (.pdf, .docx, .txt):")
        resume_input = input("> ").strip().strip('"').strip("'")
        
        if os.path.exists(resume_input):
            with open(resume_input, "rb") as f:
                resume_text = extract_text(f.read(), resume_input)
        elif resume_input:
            resume_text = resume_input
        else:
            print("[!] Error: No resume provided.")
            sys.exit(1)

    # Resolve JD Text
    jd_text = ""
    if args.sample:
        sample_map = {
            "ml_engineer": "Senior Machine Learning Engineer",
            "data_scientist": "Senior Data Scientist",
            "fullstack": "Full-Stack AI Developer"
        }
        role_key = sample_map.get(args.sample)
        jd_text = sample_jds.get(role_key, "")
    elif args.jd:
        if os.path.exists(args.jd):
            with open(args.jd, "rb") as f:
                jd_text = extract_text(f.read(), args.jd)
        else:
            jd_text = args.jd
    else:
        print("\nOptions for Job Description:")
        print(" 1. Use sample Senior ML Engineer role")
        print(" 2. Use sample Senior Data Scientist role")
        print(" 3. Use sample Full-Stack AI Developer role")
        print(" 4. Enter path to custom Job Description file (.txt, .pdf)")
        jd_choice = input("> ").strip().strip('"').strip("'")
        
        if jd_choice in ["1", "Senior ML Engineer", "ml_engineer"]:
            jd_text = sample_jds.get("Senior Machine Learning Engineer", "")
        elif jd_choice in ["2", "Senior Data Scientist", "data_scientist"]:
            jd_text = sample_jds.get("Senior Data Scientist", "")
        elif jd_choice in ["3", "Full-Stack Developer", "fullstack"]:
            jd_text = sample_jds.get("Full-Stack AI Developer", "")
        elif os.path.exists(jd_choice):
            with open(jd_choice, "rb") as f:
                jd_text = extract_text(f.read(), jd_choice)
        elif jd_choice:
            jd_text = jd_choice
        else:
            print("[!] Error: No job description provided.")
            sys.exit(1)

    print("\n[...] Analyzing Resume against Job Description using NLP Semantic Matcher...\n")
    
    extractor = SkillExtractor()
    matcher = SemanticMatcher(extractor)
    
    results = matcher.compare_resume_to_jd(resume_text, jd_text)
    report_md = generate_structured_report(results)

    print("=" * 60)
    print(report_md)
    print("=" * 60)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report_md)
        print(f"\n[+] Skill-Gap Report saved to '{args.output}'")

if __name__ == "__main__":
    main()

