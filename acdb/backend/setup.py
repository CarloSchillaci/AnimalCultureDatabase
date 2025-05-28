from setuptools import setup, find_packages

setup(
    name="acdb-backend",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        'flask>=3.0.2',
        'flask-sqlalchemy>=3.1.1',
        'flask-restx>=1.3.0',
        'pandas>=2.2.1',
        'numpy>=1.26.4',
    ],
    python_requires='>=3.11',
) 