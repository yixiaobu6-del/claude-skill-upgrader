"""Claude Skill Upgrader - Claude技能升级框架"""

from setuptools import setup, find_packages

setup(
    name="claude-skill-upgrader",
    version="1.0.0",
    description="Claude技能自动诊断与升级框架，支持24种升级方案",
    author="Your Name",
    author_email="your@email.com",
    url="https://github.com/yourname/claude-skill-upgrader",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pyyaml>=6.0",
        "click>=8.0",
        "rich>=12.0",
        "jinja2>=3.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "black>=22.0",
            "mypy>=0.9",
        ]
    },
    entry_points={
        "console_scripts": [
            "skill-upgrader=upgrader.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)