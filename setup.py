from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ib_trader",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A modular trading system for Interactive Brokers",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ib-trader",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "ibapi>=10.24.1",
        "python-dotenv>=0.19.0",
        "pandas>=1.3.0",
        "numpy>=1.21.0",
    ],
    extras_require={
        "dev": [
            "pytest>=6.2.5",
            "black>=21.12b0",
            "flake8>=4.0.1",
            "mypy>=0.910",
            "pre-commit>=2.15.0",
        ],
    },
)
