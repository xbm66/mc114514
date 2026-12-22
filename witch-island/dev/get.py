"""Provision only the official 1.21.11 GameTest server for test.py."""
from pathlib import Path
from urllib.request import urlopen
import hashlib

sha = "64bb6d763bed0a9f1d632ec347938594144943ed"
path = Path(__file__).with_name("server.jar")
if not path.exists() or hashlib.sha1(path.read_bytes()).hexdigest() != sha:
    with urlopen(f"https://piston-data.mojang.com/v1/objects/{sha}/server.jar",timeout=90) as response:
        data = response.read()
    if hashlib.sha1(data).hexdigest() != sha:
        raise ValueError("Unexpected server download")
    path.write_bytes(data)
print(path)
