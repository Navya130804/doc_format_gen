# setup.py

from setuptools import setup, find_packages

setup(
    name="document_formatter_tool",  # This is the official name for pip
    version="1.0.0",
    # find_packages() will automatically find 'config', 'generators', 'utils'
    packages=find_packages(),
    description="A tool to generate professionally formatted documents from JSON data.",
    # This tells the installer to also include non-Python files like your HTML template
    include_package_data=True,
    install_requires=[
        # Add any libraries from your requirements.txt here, for example:
        # "openpyxl",
        # "python-docx",
        # "reportlab"
    ]
)
