import nbformat
from nbclient import NotebookClient
nb_path='SkygraphMapper.ipynb'
nb = nbformat.read(nb_path, as_version=4)
client = NotebookClient(nb, timeout=600, kernel_name='python3')
client.execute()
nbformat.write(nb, nb_path)
print('EXEC_OK')
