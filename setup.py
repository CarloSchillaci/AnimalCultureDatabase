from setuptools import setup, find_packages

setup(
    name='acdb-client',
    version='1.0.0',
    packages=find_packages(),
    install_requires=[
        'flask>=2.0.0',
        'flask-sqlalchemy>=3.1.1',
        'flask-restx>=1.3.0',
        'flask-cors>=4.0.0',
        'requests>=2.31.0',
        'pandas>=2.2.1',
        'numpy>=1.26.4',
        'matplotlib>=3.8.3',
        'seaborn>=0.13.2',
        'folium>=0.15.1',
        'squarify>=0.4.3',
        'networkx>=3.2.1'
    ],
    author='Carlo Schillaci',
    author_email='carlo.schillaci@example.com',
    description='A client library for the Animal Culture Database (ACDB)',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    url='https://github.com/carlo/acdb-client',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Science/Research',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
    python_requires='>=3.8',
)