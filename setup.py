from setuptools import setup, find_packages

setup(
    name="randomizer-cli",
    version="0.1.0",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "rand=rand_cli.cli:main",
        ],
    },
    python_requires=">=3.10",
    author="AFS Agentics",
    author_email="opensource@afs-agentics.com",
    description="Generate random data from the command line — passwords, UUIDs, integers, strings, lorem ipsum, colors, MAC addresses, and more.",
    license="MIT",
    keywords="cli random password-generator uuid lorem-ipsum dev-tools",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Utilities",
    ],
    url="https://github.com/AFS-Agentics/randomizer-cli",
)
