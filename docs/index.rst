.. TP Packaging NG20 documentation master file

Welcome to TP Packaging NG20's documentation!
=============================================

A Python package for working with the 20 Newsgroups dataset and LDA (Latent Dirichlet Allocation) topic modeling.

.. toctree::
   :maxdepth: 2
   :caption: Contents:

   installation
   usage
   api
   modules

Overview
--------

This package provides four command-line tools:

1. **fetch-ng20**: Download documents from the 20 Newsgroups dataset
2. **train-lda**: Train an LDA topic model on text documents
3. **describe-doc**: Describe a document using a trained LDA model
4. **count-lines**: Count the number of lines in a file

Quick Start
-----------

Installation
~~~~~~~~~~~~

.. code-block:: bash

   pip install .

Basic Usage
~~~~~~~~~~~

.. code-block:: bash

   # Fetch 10 documents from sci.space category
   fetch-ng20 sci.space 10 ./data

   # Train an LDA model
   train-lda ./data ./models/model.pkl --n-topics 10

   # Describe a document
   describe-doc ./data/sci.space/0.txt ./models/model.pkl

   # Count lines in a file
   count-lines ./data/sci.space/0.txt

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
