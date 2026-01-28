Installation
============

Requirements
------------

- Python >= 3.8
- scikit-learn >= 1.0.0
- numpy >= 1.20.0

From Source
-----------

Clone the repository and install the package:

.. code-block:: bash

   # Navigate to the project directory
   cd tp_packaging

   # Install the package
   pip install .

   # Or install in editable mode (for development)
   pip install -e .

With Development Dependencies
-----------------------------

To install the package with development dependencies (pytest, sphinx, etc.):

.. code-block:: bash

   pip install -e ".[dev]"

Using requirements.txt
----------------------

You can also install dependencies using the requirements file:

.. code-block:: bash

   pip install -r requirements.txt

Verification
------------

After installation, verify that the command-line tools are available:

.. code-block:: bash

   fetch-ng20 --help
   train-lda --help
   describe-doc --help
   count-lines --help
