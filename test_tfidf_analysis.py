#!/usr/bin/env python3
"""
Test TF-IDF keyword extraction to see what's actually being extracted.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
import re

def analyze_tfidf_extraction(text):
    """Analyze what TF-IDF extracts from a job description."""

    # Split into sentences (same as current implementation)
    sentences = [s.strip() for s in text.split(".") if s.strip()]

    if len(sentences) < 2:
        sentences = [s.strip() for s in text.split("\n") if s.strip()]

    print(f"Number of sentences: {len(sentences)}\n")

    # Configure vectorizer (same as production)
    vectorizer = TfidfVectorizer(
        max_features=100,
        stop_words="english",
        ngram_range=(1, 2),
        min_df=1,
        lowercase=True,
    )

    # Fit and transform
    try:
        tfidf_matrix = vectorizer.fit_transform(sentences)
        feature_names = vectorizer.get_feature_names_out()
        tfidf_scores = tfidf_matrix.sum(axis=0).A1

        # Create (term, score) tuples
        keyword_scores = list(zip(feature_names, tfidf_scores))
        keyword_scores.sort(key=lambda x: x[1], reverse=True)

        return keyword_scores[:20]
    except Exception as e:
        print(f"Error: {e}")
        return []


# Test with realistic job description
job_description = """
Senior Python Developer - Remote Position

We are seeking an experienced Senior Python Developer to join our growing team.

Required Skills:
- 5+ years of Python development experience
- Strong expertise in Django and FastAPI frameworks
- Experience with REST API design and microservices architecture
- Proficiency in PostgreSQL and MongoDB databases
- Familiarity with Docker and Kubernetes for containerization
- Experience with CI/CD pipelines and DevOps practices
- Strong understanding of software design patterns and best practices

Nice to Have:
- Experience with AWS or Azure cloud platforms
- Knowledge of React or Vue.js for frontend development
- Familiarity with Redis for caching
- Experience with message queues (RabbitMQ, Kafka)

Responsibilities:
- Design and develop scalable backend services
- Build and maintain REST APIs
- Optimize database queries and performance
- Collaborate with cross-functional teams
- Mentor junior developers
"""

print("=" * 80)
print("JOB DESCRIPTION (excerpt):")
print("=" * 80)
print(job_description[:300] + "...\n")

print("=" * 80)
print("TOP 20 KEYWORDS EXTRACTED BY TF-IDF:")
print("=" * 80)

keywords = analyze_tfidf_extraction(job_description)

for i, (keyword, score) in enumerate(keywords, 1):
    print(f"{i:2d}. {keyword:30s} (score: {score:.3f})")

print("\n" + "=" * 80)
print("ANALYSIS:")
print("=" * 80)

# Categorize keywords
technical_skills = []
generic_terms = []
important_missing = []

expected_keywords = [
    "python", "django", "fastapi", "postgresql", "mongodb",
    "docker", "kubernetes", "aws", "azure", "redis", "kafka"
]

extracted_keywords = [kw for kw, score in keywords]

for kw in extracted_keywords:
    if any(tech in kw.lower() for tech in ["python", "django", "fastapi", "postgresql",
                                             "mongodb", "docker", "kubernetes", "aws",
                                             "azure", "redis", "kafka", "react", "vue"]):
        technical_skills.append(kw)
    else:
        generic_terms.append(kw)

for expected in expected_keywords:
    if not any(expected in kw.lower() for kw in extracted_keywords):
        important_missing.append(expected)

print(f"\n✅ Technical skills extracted: {len(technical_skills)}")
for skill in technical_skills:
    print(f"   - {skill}")

print(f"\n⚠️  Generic/non-technical terms: {len(generic_terms)}")
for term in generic_terms[:10]:  # Show first 10
    print(f"   - {term}")

if important_missing:
    print(f"\n❌ Important keywords MISSING: {len(important_missing)}")
    for missing in important_missing:
        print(f"   - {missing}")

print("\n" + "=" * 80)
print("CONCLUSION:")
print("=" * 80)

if len(technical_skills) < 5:
    print("❌ PROBLEM: Very few technical skills extracted!")
    print("   TF-IDF is extracting generic terms instead of job requirements.")
elif len(generic_terms) > len(technical_skills):
    print("⚠️  WARNING: More generic terms than technical skills!")
    print("   Many extracted keywords are not relevant for resume matching.")
else:
    print("✅ Extraction looks reasonable")

if important_missing:
    print(f"\n❌ CRITICAL: Missing {len(important_missing)} important technical terms!")
    print("   These should be in the top 20 keywords but were not extracted.")
