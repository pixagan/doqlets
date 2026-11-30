# Copyright 2026 Pixagan Technologies


from setuptools import setup, find_packages
from pathlib import Path

setup(
    name="doqlets",
    version="0.1.0", 
    author="Anil Variyar",
    author_email="pixagan@gmail.com",
    description="Doqlets is an Intelligence Memory Layer for your Agents and RAG",
    long_description=Path("README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    url="https://github.com/pixagan/doqlets",
    packages=find_packages(),
    install_requires=[
        "laeyerz",
        "chromadb",
        "python-dotenv",
        'uuid',
        "pymongo",
        "bson",
        "datetime",
        "openai",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
    keywords="ai agents workflow rag llm graph",
    license="Proprietary",
    python_requires=">=3.8",  # Minimum Python version required
    project_urls={
    "Source": "https://github.com/pixagan/doqlets",
    "Documentation": "https://pixagan.ai/doqlets",
}
)
