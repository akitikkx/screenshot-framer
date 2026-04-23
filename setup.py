from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="screenshot-framer",
    version="0.3.0",
    author="Ahmed Tikiwa",
    author_email="hello@ahmedtikiwa.com",
    description="A robust, Pillow-based alternative to fastlane frameit for composing premium mobile marketing screenshots.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/ahmedtikiwa/screenshot-framer",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "Pillow>=9.0.0",
    ],
    entry_points={
        "console_scripts": [
            "screenshot-framer=screenshot_framer.cli:main",
        ],
    },
)
