from setuptools import setup, find_packages

setup(
    name='acdb_client',
    version='0.1',
    packages=find_packages(),
    install_requires=['requests', 'matplotlib', 'seaborn'],
    entry_points={
        'console_scripts': [
            'acdb-demo=acdb_client.demo:main',
        ]
    },
)
