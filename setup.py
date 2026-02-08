#!/usr/bin/env python3
"""
GROCHENN - Setup Script
Post-installation setup for downloading models
"""

from setuptools import setup, find_packages
from setuptools.command.install import install
import subprocess
import sys


class PostInstallCommand(install):
    """Post-installation for installation mode."""
    def run(self):
        install.run(self)
        # Run model setup after installation
        print("\n" + "=" * 60)
        print("Running post-installation setup...")
        print("=" * 60)
        subprocess.call([sys.executable, 'setup_models.py'])


setup(
    name='grochenn',
    version='1.0.0',
    description='AI Product Detection System with YOLOv8',
    author='GROCHENN Team',
    packages=find_packages(),
    install_requires=[
        'opencv-python>=4.8.0',
        'ultralytics>=8.0.0',
        'torch>=2.0.0',
        'torchvision>=0.15.0',
        'PyQt6>=6.6.0',
        'PyQt6-sip>=13.6.0',
        'pyserial>=3.5',
        'pandas>=2.0.0',
        'openpyxl>=3.1.0',
        'PyYAML>=6.0',
        'numpy>=1.24.0',
        'Pillow>=10.0.0',
        'SpeechRecognition>=3.10.0',
        'tqdm>=4.65.0',  # For progress bars
    ],
    cmdclass={
        'install': PostInstallCommand,
    },
    python_requires='>=3.8',
)
