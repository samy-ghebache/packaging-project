Modules
=======

Package Structure
-----------------

The package is organized as follows:

.. code-block:: text

   tp_packaging_ng20/
   ├── __init__.py            # Package initialization
   ├── fetch_ng20.py          # Document fetching module
   ├── line_counter.py        # Line counting module
   └── lda_utils/             # LDA utilities subpackage
       ├── __init__.py
       ├── trainer.py         # LDA model training
       └── describer.py       # Document description

Module Overview
---------------

fetch_ng20
~~~~~~~~~~

This module handles fetching documents from the 20 Newsgroups dataset. It provides:

- ``fetch_documents(category, n_documents)``: Fetch documents from a category
- ``save_documents(documents, output_dir, category)``: Save documents to files
- ``main()``: CLI entry point

line_counter
~~~~~~~~~~~~

This module provides line counting functionality with doctests. It includes:

- ``count_lines_in_string(text)``: Count lines in a string
- ``count_lines_in_file(file_path)``: Count lines in a file
- ``main()``: CLI entry point

lda_utils.trainer
~~~~~~~~~~~~~~~~~

This module handles training LDA topic models. It provides:

- ``load_text_files(input_dir)``: Load text files recursively
- ``train_lda_model(documents, n_topics, max_features, random_state)``: Train LDA model
- ``save_model(lda_model, vectorizer, output_path)``: Save model as pickle
- ``main()``: CLI entry point

lda_utils.describer
~~~~~~~~~~~~~~~~~~~

This module handles describing documents using trained LDA models. It provides:

- ``load_model(model_path)``: Load a trained model
- ``load_document(doc_path)``: Load a document
- ``get_top_words_per_topic(lda_model, vectorizer, n_words)``: Extract top words
- ``describe_document(document, lda_model, vectorizer, n_topics, n_words)``: Generate description
- ``main()``: CLI entry point

Full API Documentation
----------------------

For detailed API documentation including all parameters, return types, and examples,
see the :doc:`api` page.
