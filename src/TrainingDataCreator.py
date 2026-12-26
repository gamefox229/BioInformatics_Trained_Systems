from pathlib import Path
import re
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter

print("SCRIPT STARTED", __file__)

numVar = 1
numVar2 = 1

currentDir = Path(__file__).resolve().parent
controlDir = currentDir.parent / "data" / "Training" / "healthy_controls"
caseDir = currentDir.parent / "data" / "Training" / "parkinsons_cases"


def openControlFile():
    global numVar
    found = 0
    while numVar < 10: #change to 100 before final (10 for testing)
        controlFile = controlDir / ("parkinsons_control_" + f"{numVar:03d}" + ".txt")
        numVar += 1
        if not controlFile.exists():
            continue
        found += 1
        with open(controlFile, "r", encoding="utf-8") as file:
            tempControl = file.read()
            
            #from here i simplify the entire file and stripp the unneeded things and values
            
            tempControl = tempControl.replace("Synthetic Parkinson's 23andMe file for control profile", "")
            tempControl = re.sub(r"\b(?:[1-9]|1[0-9]|2[0-2])\b", "", tempControl)
            tempControl = tempControl.replace(" ", "")
            tempControl = tempControl.replace("#", "")
            tempControl = tempControl.replace("rs", "")
            tempControl = tempControl.replace("chromosome", "")
            tempControl = tempControl.replace("position", "")
            tempControl = tempControl.replace("genotype", "")
            tempControl = tempControl.replace("\n", "")
            tempControl = tempControl.replace("\t", "")
            print(tempControl) # for debug only, remove later
            
            #here i am gonna add the code to replace all of the chars with numbers 1-10 or smth for the graph data
            
            tempControl = "".join(str(ord(char.lower()) - ord('a') + 1) if char.isalpha() else char for char in tempControl)
            
            tempControlList = list(tempControl)
            
            print(tempControl) # for debug only, remove later
            print(tempControlList) # for debug only, remove later
            
    if found == 0:
        print("No files found in:", controlDir)


openControlFile()