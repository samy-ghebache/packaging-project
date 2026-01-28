Créer un package Python avec :
un exécutable en ligne de commande qui :
prend en argument
une catégorie C de ng20
un nombre N de documents
un nom de dossier D utilisé pour la sortie
qui récupère du texte de ng20, sélectionne les N premiers documents de la catégorie C de ng20
crée un dossier D/C et enregistre dedans des fichiers txt correspondants aux documents (i.txt avec i le numéro du document)
un autre exécutable en ligne de commande qui
prend en argument
un chemin vers un dossier qui contient nos textes
un chemin vers un dossier qui contiendra (la sortie) le modèle entraîné (pickle)
récupère tous les fichiers txt de manière récursive
entraine un modèle LDA 
https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.LatentDirichletAllocation.html
enregistre le modèle sous forme de pickle suivant l’argument fourni en ligne de commande
un autre exécutable en ligne de commande qui
prend en argument
un chemin vers un document
un chemin vers le modèle
affiche dans la sortie standard une description du document (3 premiers topics décrits par les 5 mots les plus importants)
un autre exécutable en ligne de commande qui
prend en argument un chemin vers un fichier
compte le nombre de lignes et l’affiche sur la sortie standard
pour celà, définir une fonction qui prend en entrée une chaîne de caractères et retourne le nombre de lignes
pour celà, définir une fonction qui prend en entrée un chemin de fichier et retourne le nombre de lignes
définir un doctest, pour celà, on pourra utiliser le code suivant qui crée un fichier temporaire et permet d’accéder à son chemin (cf https://docs.python.org/fr/3/library/tempfile.html) :


import tempfile

with tempfile.NamedTemporaryFile() as tmp:
    print(tmp.name)
    tmp.write(b"hello")

Pour ce package :
faire en sorte que ce package soit installable
indiquer dans le fichier readme.rst ou readme.md comment installer et utiliser le package
documenter les fonctions avec des docstrings en adoptant le style Google
https://www.sphinx-doc.org/en/master/usage/extensions/example_google.html
générer une documentation avec sphinx
inclure la documentation définie dans les docstrings (utiliser sphinx-apidoc) dans la documentation générée
utiliser le module logging de Python pour logger tous les appels
respecter les bonnes pratiques définies dans le support de cours

● pyproject.toml
● setup.cfg
● requirements.txt
● readme.rst
● src
○ nom_du_package
■ __init__.py
■ module_a.py
■ module_b
● __init__.py
● sous_module_c.py
● sous_module_d.py
