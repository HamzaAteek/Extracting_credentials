"""
Setup script for Advanced Credential Extraction Engine
"""

from setuptools import setup, find_packages
from pathlib import Path

# قراءة README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

# قراءة requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    with open(requirements_file, encoding="utf-8") as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="credential-extraction-engine",
    version="1.0.0",
    description="Advanced credential extraction engine using Regex and Machine Learning",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Professional Security Engineer",
    author_email="",
    url="",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Information Technology",
        "Topic :: Security",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "cred-extract=main:main",
            "cred-train=train_model:main",
        ],
    },
    keywords="security credential extraction regex machine-learning nlp",
    project_urls={
        "Documentation": "https://github.com/your-repo/docs",
        "Source": "https://github.com/your-repo",
        "Tracker": "https://github.com/your-repo/issues",
    },
)

