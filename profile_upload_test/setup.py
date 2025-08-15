from setuptools import setup, find_packages

setup(
    name="profile_upload_test",
    version="0.1",
    author="Cascadee=",
    author_email="your.email@example.com",
    description="Automation framework for profile upload using Behave and Selenium.",
    long_description="Behavior-driven test automation project using Selenium and Behave for validating profile upload functionality.",
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/profile_upload_test",

    packages=find_packages(),
    include_package_data=True,

    install_requires=[
        'behave>=1.2.6',
        'selenium>=4.0.0',
        'webdriver-manager>=3.0.0',
        'Pillow>=9.0.0',
        'boto3>=1.26.0',
        'python-dotenv>=1.0.0',
    ],

    python_requires='>=3.7',  

    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Framework :: Behave',
        'Topic :: Software Development :: Testing',
    ],

    keywords='automation testing behave selenium profile-upload',
)
