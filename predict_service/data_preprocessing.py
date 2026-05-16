import os
import shutil
import re

path_data="data"
path_train_src=os.path.join(path_data,"train")
path_test_src=os.path.join(path_data,"test")
path_output="datasets_yolo"

def standardize_and_clean (src_dir, split_name):
    print(f"Working on folder {src_dir}")

    if not os.path.exists(src_dir):
        print(f"Folder {src_dir} does not exist")
        return

    count=0
    an_limita=2015

    for folder_name in os.listdir(src_dir):
        ani_gasiti_str=re.findall(r"\d{4}",folder_name)
        ani_int = []
        for y in ani_gasiti_str:
            an_val = int(y)
            if 1900 <= an_val <= 2026:
                ani_int.append(an_val)

        este_modern=any(an >= an_limita for an in ani_int) or "Present" in folder_name

        if este_modern:
            nume_temporar=folder_name
            for an_str in ani_gasiti_str:
                nume_temporar=nume_temporar.replace(an_str,'')

            nume_temporar=nume_temporar.replace('Present','').replace('_',' ')
            nume_label="_".join(nume_temporar.split())

            ani_int.sort()
            prefix_ani="_".join(map(str, ani_int))
            if "Present" in folder_name:
                prefix_ani += "Present"

            nume_nou=f"{prefix_ani}_{nume_label}"
            dest_folder_type = "val" if split_name == "test" else "train"
            dest_path = os.path.join(path_output, dest_folder_type, nume_nou)

            if not os.path.exists(dest_path):
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                shutil.copytree(os.path.join(src_dir, folder_name), dest_path)
                count+=1
    print(f"{split_name} ready! Saved {count} new folders in {path_output}")

if __name__ == "__main__":
    if os.path.exists(path_output):
        shutil.rmtree(path_output)

    standardize_and_clean(path_train_src,"train")
    standardize_and_clean(path_test_src,"test")