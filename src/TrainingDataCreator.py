from pathlib import Path
import re
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter

numVar = 1
numVar2 = 1

currentDir = Path(__file__).resolve().parent
controlDir = currentDir.parent / "data" / "Training" / "healthy_controls"
caseDir = currentDir.parent / "data" / "Training" / "parkinsons_cases"


def openControlFile():
    global numVar
    totalsList = []
    count = 0

    while numVar < 100: #change to 100 before final (whatever it is rn is for testing)
        controlFile = controlDir / ("parkinsons_control_" + f"{numVar:03d}" + ".txt")
        if not controlFile.exists():
            numVar += 1
            continue

        with open(controlFile, "r", encoding="utf-8") as file:
            tempControl = file.read()

            # from here i simplify the entire file and stripp the unneeded things and values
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

            tempControlList = []
            for char in tempControl:
                if char.isalpha():
                    tempControlList.append(ord(char.lower()) - ord("a") + 1)
                elif char.isdigit():
                    tempControlList.append(int(char))

            if len(totalsList) == 0:
                totalsList = [0] * len(tempControlList)

            for i in range(min(len(totalsList), len(tempControlList))):
                totalsList[i] += tempControlList[i]

            count += 1

        numVar += 1

    # very end of function where the final average list of every value will get calculated
    if count > 0:
        finalDataControl = [total / count for total in totalsList]
    else:
        finalDataControl = []
    print(finalDataControl) #debug

    #saves the png graph to the graph folder i made
    n = len(finalDataControl)
    x = np.arange(n)
    y = np.array(finalDataControl)

    window = int(n * 0.03)
    if window % 2 == 0:
        window += 1
    window = max(window, 5)
    y_smooth = savgol_filter(y, window_length=window, polyorder=3)
    plt.figure(figsize=(10, 5))
    plt.plot(x, y, color="lightgray", alpha=0.5, label=f"Raw Data ({n} points)")
    plt.plot(x, y_smooth, color="blue", linewidth=2, label=f"Smoothed Trend (window={window})")
    plt.title("Average Graph, Control")
    plt.xlabel("Index")
    plt.ylabel("Value")
    plt.legend()
    plt.grid(True)

    plt.savefig(currentDir / "Training_Graphs" / "Control_Avg_Training.png", dpi=300, bbox_inches="tight")
    plt.close()

    #save the data to the data folder i made
    dataFilepath = currentDir / "Training_Data" / "Control_Avg_Training.txt"
    dataFilepath.write_text(",".join(map(str, finalDataControl)))

openControlFile()