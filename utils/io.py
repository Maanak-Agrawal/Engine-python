import json
import shutil
import os
# Just a bunch of functions to help work with json files.

def load(path):
	with open (path, 'r') as f:
		data = json.load(f)
	
	return data

def write(path, data):
	with open (path, 'w') as f:
		json.dump(data, f)


def dump(path, data):
	with open(path, 'w') as f:
		json.dump(data, f, indent=4)

def update(path, updateData):
	data = load(path)
	data.update(updateData)
	write(path, data)

def backup(path):
	backupPath = path + '.backup'
	os.makedirs(os.path.dirname(backupPath), exist_ok=True) # make a file with that path.
	shutil.copy2(path, backupPath)

