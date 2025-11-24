import os

def process_text_files(folder_path):
    i = 0
    for filename in os.listdir(folder_path):
        if filename.endswith(".txt"):
            file_path = os.path.join(folder_path, filename)

            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()

            modified_lines = []
            for line in lines:
                stripped_line = line.strip()
                if stripped_line: 
                    if line[0] != "6":
                        modified_line = "0" + line[1:]
                    else:
                        modified_line = line
                        print(filename)
                else:
                    modified_line = line
                modified_lines.append(modified_line)

            with open(file_path, "w", encoding="utf-8") as f:
                f.writelines(modified_lines)
        i += 1
        # print(i)

if __name__ == "__main__":
    folder = "C:/Users/jasper/Desktop/code/tennis bot fr/train/labels"
    process_text_files(folder)
    print("Processing complete.")