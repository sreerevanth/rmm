from setuptools import setup, find_packages

setup(
    name="rmm",
    version="1.0.0",
    description="Revanth Multi-Model Orchestration",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "rich>=13.7.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0.1",
    ],
    entry_points={
        "console_scripts": ["rmm=rmm_cli.main:main"],
    },
)
