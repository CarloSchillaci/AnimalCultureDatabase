from setuptools import setup, find_packages

setup(
    name="acdb-client",
    version="1.0.0",
    packages=["acdb_client"],
    package_dir={"acdb_client": "acdb_client"},
    install_requires=[
        "requests>=2.31.0",
        "pandas>=2.2.1",
        "numpy>=1.26.4",
        "matplotlib>=3.8.3",
        "seaborn>=0.13.2",
    ],
    python_requires=">=3.8",
) 