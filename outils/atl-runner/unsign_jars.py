"""Retire les signatures (META-INF/*.SF|*.RSA|*.DSA|*.EC) des jars d'un dossier.

Hors OSGi, les jars Eclipse d'un même paquetage (org.eclipse.core.runtime)
peuvent être signés par des certificats différents, ce que la JVM refuse sur
un classpath plat. Usage : python unsign_jars.py <dossier>
"""
import os
import re
import sys
import zipfile

SIG = re.compile(r"^META-INF/[^/]+\.(SF|RSA|DSA|EC)$", re.IGNORECASE)

folder = sys.argv[1]
for name in os.listdir(folder):
    if not name.endswith(".jar"):
        continue
    path = os.path.join(folder, name)
    with zipfile.ZipFile(path) as zin:
        entries = zin.namelist()
        if not any(SIG.match(e) for e in entries):
            continue
        tmp = path + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if SIG.match(item.filename):
                    continue
                data = zin.read(item.filename)
                if item.filename == "META-INF/MANIFEST.MF":
                    # supprime les sections de condensés par entrée (Name: ... SHA-256-Digest)
                    text = data.decode("utf-8").replace("\r\n", "\n")
                    main = text.split("\n\n", 1)[0]
                    data = (main.rstrip("\n") + "\n\n").encode("utf-8")
                zout.writestr(item, data)
    os.replace(tmp, path)
    print("signature retirée :", name)
