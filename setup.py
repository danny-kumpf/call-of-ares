import setuptools

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setuptools.setup(
    name="call-of-ares",
    version="0.0.1",
    author="Danny Kumpf",
    author_email="dskumpf@gmail.com",
    description="An implementation of the board game Call of Ares",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/pypa/sampleproject",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    packages=setuptools.find_packages(),
    python_requires='>=3.6',
    install_requires=['pygame', 'numpy', 'pyinstaller']
)
