# Papers_Methods_LLM_Extraction

This repository contains the original working files developed for the Bachelor Thesis "Ontology-Guided Benchmarking of LLMs for Methodological Data Extraction from Non-Randomized Studies".

It includes the ontology, extraction pipelines, and evaluation results used in the thesis.

======================================================================
1. Repository Overview
======================================================================

This repository is organized into the following main folders:

Ontology/
Contains the developed ontology in Turtle format and supporting extensions.
Main content include:
- Ontology_Methods_TREND.ttl — the main ontology for extraction of methodological data from non-randomized and quasi-experimental studies, based on the TREND guideline.
- Ontology_alignment.ttl — maps the selected ontology terms to several community vocabularies, could be adjusted for future needs.
- Shacl_validation.ttl — SHACL validation file of high impact checks for common extraction errors. Could be extended for future needs.

Pipelines/
Contains two developed extraction pipelines for GPT-based text extraction:
- Direct extraction pipeline — performs extraction in a single run using one complete extraction prompt. It is simpler and faster, but may be less controlled for complex extraction tasks.
- Segmented extraction pipeline — performs extraction in several successive prompt-based steps. Each step extracts a specific subset of the metadata. This approach is more modular and may improve control and consistency for complex ontology-based extraction.

Each pipeline folder contains the script, prompts, input ontology, input and output folders, required to run that pipeline.

Results/
Contains the outputs and evaluation materials produced during the thesis work.
This includes:
- A-Box outputs from the main dataset extraction runs,
- recorded measurements of model efficiency,
- Excel files with annotated Golden Standard, evaluation annotations and result calculation sheets.

======================================================================
2. Requirements
======================================================================

To run the Python extraction scripts, the following is required:

- Windows operating system
- Python 3.10 or newer
- OpenAI Python package
- A valid OpenAI API key
- Internet connection for API access

======================================================================
3. Setup (Windows)
======================================================================

Step 1. Install Python if required

Check if you have Phyton installed and which version:

python --version

or

py --version

If required download Python from the official website and follow official instruction for setup:
https://www.python.org/downloads/

Step 2. Install required packages

Open Command Prompt (you can do it only in the repository root folder) and install the OpenAI package:

pip install openai

If pip is not recognized, try one of the following:

python -m pip install openai

or

py -m pip install openai


Step 3. Set the OpenAI API key as an environment variable

The scripts expect the API key to be stored in the environment variable:
OPENAI_API_KEY

In Command Prompt:

setx OPENAI_API_KEY "your_api_key_here"

In PowerShell:

[Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "your_api_key_here", "User")

After setting the variable, close and reopen the terminal.

To verify that the variable is available in Command Prompt:

echo %OPENAI_API_KEY%

======================================================================
4. How to Run a Pipeline (Windows)
======================================================================

1. Open Command Prompt.

2. Navigate to the chosen pipeline folder.

3. Make sure all required Python packages are installed.

4. Make sure your OPENAI_API_KEY environment variable is set.

5. Place the .pdf papers you want to process into the Papers folder inside the chosen pipeline folder.

6. Run the corresponding batch file:
- run_extraction_direct.bat
or
- run_extraction_segmented.bat

7. The extracted A-Box ontologies will be stored in the Output folder inside the selected pipeline folder.
