
from pathlib import Path
import re
import numpy as np
import random
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter
import pandas as pd
import math

# ive done so much but im prob gonna have to write comments to myself to explain how all of this works for changes later - future me is gonna hate me

cases = []
controls = []

filesToDo = 1000

numVar = 1
numVar2 = 1

currentDir = Path(__file__).resolve().parent

globalMin = None
globalMax = None

# here is where im addign the dataset synth, so its gonna prob be a function generateCohort, and its gonna prob be pretty long, and it wont work till i edit the rest of the code to use it instead of the txt files called alr.

def generateCohorts(numSamples=filesToDo):
    path = Path(__file__).resolve().parent.parent / "data" / "gp2_parkinsons_weights.txt"
    if not path.exists():
        raise FileNotFoundError("incorrect filepath") #debug (kinda)
    
    df = pd.read_csv(path, sep=r"\s+", comment = "#")
    altAlleles = {"A": "G", "C": "T", "G": "A", "T": "C"}
    baseLogit = math.log(0.25 / 0.75)
    
    rsids = df["rsID"].astype(str)
    chroms = df["chr_name"].astype(str)
    positions = df["chr_position"].astype(str)
    effectAlleles = df["effect_allele"].astype(str).str.strip()
    weights = pd.to_numeric(df["effect_weight"], errors="coerce").fillna(0.0)
        
    for cohortType, targetList, shift in (
        ("case", cases, 0.8),
        ("control", controls, -0.8),
    ):

        snpModels = []
        for eff, w in zip(effectAlleles, weights):
            eff = eff if len(eff) == 1 else "A"
            alt = altAlleles.get(eff, "C")
            logit = baseLogit + float(w) + shift
            p = max(0.02, min(0.98, 1.0 / (1.0 + math.exp(-logit))))
            snpModels.append(
                ([eff + eff, eff + alt, alt + alt], [p * p, 2 * p * (1 - p), (1 - p) ** 2])
            )
            
        for i in range(1, numSamples + 1):
            lines = [
                f"# Synthetic Parkinson's 23andMe file for {cohortType} profile #{i:03d}",
                "# rsid\tchromosome\tposition\tgenotype",
            ]
            for rsid, chrom, pos, (choices, geno_weights) in zip(
                rsids, chroms, positions, snpModels
            ):
                genotype = random.choices(choices, weights=geno_weights, k=1)[0]
                lines.append(f"{rsid}\t{chrom}\t{pos}\t{genotype}")
            targetList.append("\n".join(lines) + "\n")

#I think i miught wanna js put the entire dataset synthesizer code in this code then it can generate it and chnage it all to be graph ready - yep, did that, still doesnt work cause i havent changed the rest of the code

#downside: then the UI that we make later cannot have the option to view the data file of anyt individual person. idk if this is a big deal tho, kinda makes the code easier cause we dont need the files in the data folder, and we could run it all at once, not js with the limited amt that we make before.

#ovcerall i like that idea so i think im gonna finish this file then im gonna try my best to do it


def getGraphScale():
    allValues = []

    for file in controls + cases:
        tempFile = re.sub(
            r"# Synthetic Parkinson's 23andMe file for (?:case|control) profile #\d+",
            "",
            file,
        )
        tempFile = re.sub(r"# rsid\tchromosome\tposition\tgenotype", "", tempFile)
        tempFile = re.sub(r"\b(?:[1-9]|1[0-9]|2[0-2])\b", "", tempFile)

        for token in (" ", "#", "rs", "chromosome", "position", "genotype", "\n", "\t"):
            tempFile = tempFile.replace(token, "")

        for char in tempFile:
            if "a" <= char.lower() <= "z":
                allValues.append(ord(char.lower()) - ord("a") + 1)
            elif "0" <= char <= "9":
                allValues.append(int(char))

    return min(allValues), max(allValues)


def openControlFile(maxFiles=filesToDo):
    totalsControlList = []
    count = 0

    for num in range(maxFiles): #change to 100 before final (whatever it is rn is for testing unless it is 100) nvm doesnt matter made an external variable
    
        controlFile = controls[num]
        tempControl = controlFile

        # from here i simplify the entire file and stripp the unneeded things and values
        tempControl = re.sub(
            r"# Synthetic Parkinson's 23andMe file for (?:case|control) profile #\d+",
            "",
            tempControl,
        )
        tempControl = re.sub(r"# rsid\tchromosome\tposition\tgenotype", "", tempControl)
        tempControl = re.sub(r"\b(?:[1-9]|1[0-9]|2[0-2])\b", "", tempControl)
        for token in (" ", "#", "rs", "chromosome", "position", "genotype", "\n", "\t"):
            tempControl = tempControl.replace(token, "")
        
        print(tempControl) #debug
        
        tempControlList = []
        for char in tempControl:
            if "a" <= char.lower() <= "z":
                tempControlList.append(ord(char.lower()) - ord("a") + 1)
            elif "0" <= char <= "9":
                tempControlList.append(int(char))

        if not tempControlList:
            continue

        if not totalsControlList:
            totalsControlList = [0] * len(tempControlList)

        if len(tempControlList) != len(totalsControlList):
            raise ValueError(f"Control file {num} has {len(tempControlList)} values; expected {len(totalsControlList)}.")

        for i, val in enumerate(tempControlList):
            totalsControlList[i] += val

        count += 1

        print(count) #debug

    # very end of function where the final average list of every value will get calculated
    finalDataControl = [total / count for total in totalsControlList] if count > 0 else []
    print(finalDataControl) #debug

    #saves the png graph to the graph folder i made
    graphsDir = currentDir / "Training_Graphs"
    dataDir = currentDir / "Training_Data"
    graphsDir.mkdir(parents=True, exist_ok=True)
    dataDir.mkdir(parents=True, exist_ok=True)

    if len(finalDataControl) >= 5:
        n = len(finalDataControl)
        x = np.arange(n)
        y = np.array(finalDataControl, dtype=float)

        window = int(n * 0.03)
        if window % 2 == 0:
            window += 1
        window = max(5, min(window, n if n % 2 == 1 else n - 1))
        polyorder = min(3, window - 1)

        ySmooth = savgol_filter(y, window_length=window, polyorder=polyorder)

        plt.figure(figsize=(10, 5))
        plt.plot(x, y, color="lightgray", alpha=0.5, label=f"Raw Data ({n} points)")
        plt.plot(x, ySmooth, color="blue", linewidth=2, label=f"Smoothed Trend (window={window})")
        plt.title("Average Graph, Control")
        plt.xlabel("Index")
        plt.ylabel("Value")
        plt.legend()
        plt.xlim(0, n - 1)
        plt.ylim(globalMin, globalMax)
        plt.grid(True)
        plt.savefig(graphsDir / "Control_Avg_Training.png", dpi=300, bbox_inches="tight")
        plt.close()

    #save the data to the data folder i made
    dataFilepath = dataDir / "Control_Avg_Training.txt"
    dataFilepath.write_text(",".join(map(str, finalDataControl)), encoding="utf-8")
    

def openCaseFile(maxFiles=filesToDo):
    totalsCaseList = []
    count = 0

    for num in range(maxFiles): #change to 100 before final (whatever it is rn is for testing unless it is 100)
    
        caseFile = cases[num]
        tempCase = caseFile

        # from here i simplify the entire file and stripp the unneeded things and values
        tempCase = re.sub(
            r"# Synthetic Parkinson's 23andMe file for (?:case|control) profile #\d+",
            "",
            tempCase,
        )
        tempCase = re.sub(r"# rsid\tchromosome\tposition\tgenotype", "", tempCase)
        tempCase = re.sub(r"\b(?:[1-9]|1[0-9]|2[0-2])\b", "", tempCase)
        for token in (" ", "#", "rs", "chromosome", "position", "genotype", "\n", "\t"):
            tempCase = tempCase.replace(token, "")

        tempCaseList = []
        for char in tempCase:
            if "a" <= char.lower() <= "z":
                tempCaseList.append(ord(char.lower()) - ord("a") + 1)
            elif "0" <= char <= "9":
                tempCaseList.append(int(char))

        if not tempCaseList:
            continue

        if not totalsCaseList:
            totalsCaseList = [0] * len(tempCaseList)

        if len(tempCaseList) != len(totalsCaseList):
            raise ValueError(f"Case file {num} has {len(tempCaseList)} values; expected {len(totalsCaseList)}.")

        for i, val in enumerate(tempCaseList):
            totalsCaseList[i] += val

        print(tempCase) #debug

        count += 1
        
        print(count) #debug

    # very end of function where the final average list of every value will get calculated
    finalDataCase = [total / count for total in totalsCaseList] if count > 0 else []
    print(finalDataCase) #debug

    #saves the png graph to the graph folder i made
    graphsDir = currentDir / "Training_Graphs"
    dataDir = currentDir / "Training_Data"
    graphsDir.mkdir(parents=True, exist_ok=True)
    dataDir.mkdir(parents=True, exist_ok=True)

    if len(finalDataCase) >= 5:
        n = len(finalDataCase)
        x = np.arange(n)
        y = np.array(finalDataCase, dtype=float)

        window = int(n * 0.03)
        if window % 2 == 0:
            window += 1
        window = max(5, min(window, n if n % 2 == 1 else n - 1))
        polyorder = min(3, window - 1)

        ySmooth = savgol_filter(y, window_length=window, polyorder=polyorder)

        plt.figure(figsize=(10, 5))
        plt.plot(x, y, color="lightgray", alpha=0.5, label=f"Raw Data ({n} points)")
        plt.plot(x, ySmooth, color="blue", linewidth=2, label=f"Smoothed Trend (window={window})")
        plt.title("Average Graph, Case")
        plt.xlabel("Index")
        plt.ylabel("Value")
        plt.legend()
        plt.xlim(0, n - 1)
        plt.ylim(globalMin, globalMax)
        plt.grid(True)
        plt.savefig(graphsDir / "Case_Avg_Training.png", dpi=300, bbox_inches="tight")
        plt.close()

    #save the data to the data folder i made
    dataFilepath = dataDir / "Case_Avg_Training.txt"
    dataFilepath.write_text(",".join(map(str, finalDataCase)), encoding="utf-8")


generateCohorts()
globalMin, globalMax = getGraphScale()
openControlFile()
openCaseFile()
