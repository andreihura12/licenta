import os
import shutil
import re
import matplotlib.pyplot as plt

path_data = "data"
path_train_src = os.path.join(path_data, "train")
path_test_src = os.path.join(path_data, "test")
path_output = "datasets"

total_foldere_analizate = 0
total_foldere_păstrate = 0
total_foldere_eliminate = 0


def standardize_and_clean(src_dir, split_name):
    global total_foldere_analizate, total_foldere_păstrate, total_foldere_eliminate
    print(f"Working on folder {src_dir}")

    if not os.path.exists(src_dir):
        print(f"Folder {src_dir} does not exist")
        return

    count = 0
    an_limita = 2015

    for folder_name in os.listdir(src_dir):
        total_foldere_analizate += 1

        ani_gasiti_str = re.findall(r"\d{4}", folder_name)
        ani_int = []
        for y in ani_gasiti_str:
            an_val = int(y)
            if 1900 <= an_val <= 2026:
                ani_int.append(an_val)

        este_modern = any(an >= an_limita for an in ani_int) or "Present" in folder_name

        if este_modern:
            total_foldere_păstrate += 1
            nume_temporar = folder_name
            for an_str in ani_gasiti_str:
                nume_temporar = nume_temporar.replace(an_str, '')

            nume_temporar = nume_temporar.replace('Present', '').replace('_', ' ')
            nume_label = "_".join(nume_temporar.split())

            ani_int.sort()
            prefix_ani = "_".join(map(str, ani_int))
            if "Present" in folder_name:
                prefix_ani += "Present"

            nume_nou = f"{prefix_ani}_{nume_label}"
            dest_folder_type = "val" if split_name == "test" else "train"
            dest_path = os.path.join(path_output, dest_folder_type, nume_nou)

            if not os.path.exists(dest_path):
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                shutil.copytree(os.path.join(src_dir, folder_name), dest_path)
                count += 1
        else:
            total_foldere_eliminate += 1

    print(f"{split_name} ready! Saved {count} new folders in {path_output}")


def genereaza_grafic_dataset():
    print("\n[Grafic] Se generează analiza statistică a datasetului...")

    fig, ax = plt.subplots(figsize=(7, 5))

    categorii = ['Păstrate (Modern/Euro 6)', 'Eliminate (Istorice)']
    valori = [total_foldere_păstrate, total_foldere_eliminate]
    culori = ['#2ecc71', '#e74c3c']  # Verde pentru acceptat, Roșu pentru eliminat

    bars = ax.bar(categorii, valori, color=culori, edgecolor='black', width=0.4)

    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height} clase',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10, fontweight='bold')

    ax.set_ylabel('Număr de clase (Foldere)', fontsize=11, fontweight='bold')
    ax.set_title(
        f'Impactul Filtrării Algoritmice asupra Datasetului Brut\n(Total analizate: {total_foldere_analizate})',
        fontsize=11, fontweight='bold', pad=15)
    ax.grid(axis='y', linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig('statistici_filtrare_dataset.png', dpi=300)
    print("[Succes] Graficul a fost salvat ca 'statistici_filtrare_dataset.png'!")


if __name__ == "__main__":
    if os.path.exists(path_output):
        shutil.rmtree(path_output)

    standardize_and_clean(path_train_src, "train")
    standardize_and_clean(path_test_src, "test")

    if total_foldere_analizate > 0:
        genereaza_grafic_dataset()