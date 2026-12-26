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

#I think i miught wanna js put the entire dataset synthesizer code in this code then it can generate it and chnage it all to be graph ready

#downside: then the UI that we make later cannot have the option to view the data file of anyt individual person. idk if this is a big deal tho, kinda makes the code easier cause we dont need the files in the data folder, and we could run it all at once, not js with the limited amt that we make before.

#ovcerall i like that idea so i think im gonna finish this file then im gonna try my best to do it

def openControlFile():
    global numVar
    totalsList = []
    count = 0

    while numVar < 100: #change to 100 before final (whatever it is rn is for testing unless it is 100)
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
    
def openCaseFile(max_files=100):
    totals_case_list = []
    count = 0

    for num in range(max_files): #change to 100 before final (whatever it is rn is for testing unless it is 100)
        case_file = caseDir / f"parkinsons_case_{num:03d}.txt"
        if not case_file.exists():
            continue

        temp_case = case_file.read_text(encoding="utf-8")

        # from here i simplify the entire file and stripp the unneeded things and values
        temp_case = re.sub(
            r"Synthetic Parkinson's 23andMe file for (?:case|control) profile",
            "",
            temp_case,
        )
        temp_case = re.sub(r"\b(?:[1-9]|1[0-9]|2[0-2])\b", "", temp_case)
        for token in (" ", "#", "rs", "chromosome", "position", "genotype", "\n", "\t"):
            temp_case = temp_case.replace(token, "")

        temp_case_list = []
        for char in temp_case:
            if "a" <= char.lower() <= "z":
                temp_case_list.append(ord(char.lower()) - ord("a") + 1)
            elif "0" <= char <= "9":
                temp_case_list.append(int(char))

        if not temp_case_list:
            continue

        if not totals_case_list:
            totals_case_list = [0] * len(temp_case_list)
        elif len(temp_case_list) > len(totals_case_list):
            totals_case_list.extend([0] * (len(temp_case_list) - len(totals_case_list)))

        for i, val in enumerate(temp_case_list):
            totals_case_list[i] += val

        count += 1

    # very end of function where the final average list of every value will get calculated
    final_data_case = [total / count for total in totals_case_list] if count > 0 else []
    print(final_data_case) #debug

    #saves the png graph to the graph folder i made
    graphs_dir = currentDir / "Training_Graphs"
    data_dir = currentDir / "Training_Data"
    graphs_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    if len(final_data_case) >= 5:
        n = len(final_data_case)
        x = np.arange(n)
        y = np.array(final_data_case, dtype=float)

        window = int(n * 0.03)
        if window % 2 == 0:
            window += 1
        window = max(5, min(window, n if n % 2 == 1 else n - 1))
        polyorder = min(3, window - 1)

        y_smooth = savgol_filter(y, window_length=window, polyorder=polyorder)

        plt.figure(figsize=(10, 5))
        plt.plot(x, y, color="lightgray", alpha=0.5, label=f"Raw Data ({n} points)")
        plt.plot(x, y_smooth, color="blue", linewidth=2, label=f"Smoothed Trend (window={window})")
        plt.title("Average Graph, Case")
        plt.xlabel("Index")
        plt.ylabel("Value")
        plt.legend()
        plt.grid(True)
        plt.savefig(graphs_dir / "Case_Avg_Training.png", dpi=300, bbox_inches="tight")
        plt.close()

    #save the data to the data folder i made
    data_filepath = data_dir / "Case_Avg_Training.txt"
    data_filepath.write_text(",".join(map(str, final_data_case)), encoding="utf-8")

openControlFile()
openCaseFile()
