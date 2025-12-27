"""
Setup script for Browser Forensics Automation Tool.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="browser-forensics",
    version="1.0.0",
    description="Browser Forensics Automation Tool - Extract and analyze browser artifacts",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Browser Forensics Team",
    packages=find_packages(),
    python_requires=">=3.7",
    install_requires=[
        "jinja2>=3.1.0",
    ],
    extras_require={
        "windows": ["pywin32>=305"],
        "linux": ["python-keyring>=23.0.0"],
        "macos": ["pyobjc-framework-Security>=9.0"],
    },
    entry_points={
        "console_scripts": [
            "browser-forensics=browser_forensics.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Information Technology",
        "Topic :: Security",
        "Topic :: System :: Systems Administration",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)

