Usage Guide
===========

This guide provides detailed usage instructions for all command-line tools.

fetch-ng20: Fetch Documents
----------------------------

Download documents from the 20 Newsgroups dataset.

Basic Usage
~~~~~~~~~~~

.. code-block:: bash

   fetch-ng20 <category> <n_documents> <output_dir>

Arguments
~~~~~~~~~

- ``category``: Category name from 20 Newsgroups (e.g., sci.space, rec.sport.baseball)
- ``n_documents``: Number of documents to fetch
- ``output_dir``: Output directory path

Examples
~~~~~~~~

.. code-block:: bash

   # Fetch 10 documents from sci.space
   fetch-ng20 sci.space 10 ./data

   # Fetch 50 documents from multiple categories
   fetch-ng20 sci.space 50 ./data
   fetch-ng20 rec.sport.baseball 50 ./data

Available Categories
~~~~~~~~~~~~~~~~~~~~

- alt.atheism
- comp.graphics
- comp.os.ms-windows.misc
- comp.sys.ibm.pc.hardware
- comp.sys.mac.hardware
- comp.windows.x
- misc.forsale
- rec.autos
- rec.motorcycles
- rec.sport.baseball
- rec.sport.hockey
- sci.crypt
- sci.electronics
- sci.med
- sci.space
- soc.religion.christian
- talk.politics.guns
- talk.politics.mideast
- talk.politics.misc
- talk.religion.misc

train-lda: Train LDA Model
---------------------------

Train a Latent Dirichlet Allocation topic model on text documents.

Basic Usage
~~~~~~~~~~~

.. code-block:: bash

   train-lda <input_dir> <output_model> [options]

Arguments
~~~~~~~~~

- ``input_dir``: Path to directory containing text files
- ``output_model``: Path where the trained model (pickle) will be saved

Options
~~~~~~~

- ``--n-topics N``: Number of topics to discover (default: 10)
- ``--max-features M``: Maximum number of features for vectorizer (default: 1000)

Examples
~~~~~~~~

.. code-block:: bash

   # Train with default parameters (10 topics, 1000 features)
   train-lda ./data ./models/model.pkl

   # Train with custom parameters
   train-lda ./data ./models/model.pkl --n-topics 20 --max-features 2000

   # Train on a specific subdirectory
   train-lda ./data/sci.space ./models/space_model.pkl --n-topics 5

describe-doc: Describe Document
--------------------------------

Analyze a document and display its top topics with most important words.

Basic Usage
~~~~~~~~~~~

.. code-block:: bash

   describe-doc <document_path> <model_path> [options]

Arguments
~~~~~~~~~

- ``document_path``: Path to the document to describe
- ``model_path``: Path to the trained model (pickle file)

Options
~~~~~~~

- ``--n-topics N``: Number of top topics to display (default: 3)
- ``--n-words W``: Number of top words per topic (default: 5)

Examples
~~~~~~~~

.. code-block:: bash

   # Describe with default parameters
   describe-doc ./data/sci.space/0.txt ./models/model.pkl

   # Show top 5 topics with 10 words each
   describe-doc ./data/sci.space/0.txt ./models/model.pkl --n-topics 5 --n-words 10

Example Output
~~~~~~~~~~~~~~

.. code-block:: text

   Document description:

   Topic 1 (weight: 0.4532): space, nasa, orbit, launch, mission
   Topic 2 (weight: 0.3210): satellite, earth, planet, astronomy, telescope
   Topic 3 (weight: 0.1543): research, science, data, study, analysis

count-lines: Count Lines
-------------------------

Count the number of lines in a file.

Basic Usage
~~~~~~~~~~~

.. code-block:: bash

   count-lines <file_path>

Arguments
~~~~~~~~~

- ``file_path``: Path to the file

Examples
~~~~~~~~

.. code-block:: bash

   # Count lines in a file
   count-lines ./data/sci.space/0.txt

   # Use with other commands
   for file in ./data/sci.space/*.txt; do
       echo "$file: $(count-lines $file) lines"
   done

Complete Workflow Example
--------------------------

Here's a complete workflow from fetching data to analyzing documents:

.. code-block:: bash

   # 1. Fetch documents from multiple categories
   fetch-ng20 sci.space 50 ./data
   fetch-ng20 rec.sport.baseball 50 ./data
   fetch-ng20 comp.graphics 50 ./data

   # 2. Train an LDA model on all documents
   train-lda ./data ./models/model.pkl --n-topics 10 --max-features 1000

   # 3. Analyze documents
   describe-doc ./data/sci.space/0.txt ./models/model.pkl
   describe-doc ./data/rec.sport.baseball/0.txt ./models/model.pkl

   # 4. Check document sizes
   count-lines ./data/sci.space/0.txt
   count-lines ./data/rec.sport.baseball/0.txt
