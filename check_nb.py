import json
nb = json.load(open('marketing_lab.ipynb'))
print(len(nb['cells']), 'cells')
