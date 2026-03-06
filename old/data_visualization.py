import pandas as pd
import matplotlib.pyplot as plt

# Charger les données
data = pd.read_excel("data_ahmed.xlsx")
df = pd.DataFrame(data)

# Renommer automatiquement les colonnes si nécessaire
# On suppose que les 5 premières colonnes sont : Détails, Datasets, puis 5 colonnes pour les durées
# et les 5 suivantes pour les conditions audio
expected_cols = ['Détails', 'Datasets', '5.5', '10.5', '15', '20', '27.5', 
                 'chuchotement', 'chuchotement2', 'fast', 'slow', 'english']

# Remplacer les colonnes nan ou mal nommées par les noms attendus
current_cols = df.columns.tolist()
if len(current_cols) >= len(expected_cols):
    df.columns = expected_cols
else:
    # Si le fichier a moins de colonnes que prévu, compléter avec expected_cols
    df.columns = current_cols + expected_cols[len(current_cols):]

# Colonnes pour durées et conditions
durees = ['5.5', '10.5', '15', '20', '27.5']
conditions = ['chuchotement', 'chuchotement2', 'fast', 'slow', 'english']

# Convertir les colonnes en numériques (au cas où Excel ait mis du texte)
df[durees] = df[durees].apply(pd.to_numeric, errors='coerce')
df[conditions] = df[conditions].apply(pd.to_numeric, errors='coerce')

# --- 1. Graphique des performances par durée pour chaque dataset ---
plt.figure(figsize=(10, 6))
for dataset in df['Datasets'].unique():
    subset = df[df['Datasets'] == dataset]
    plt.plot(durees, subset[durees].values.flatten(), marker='o', label=dataset)
plt.title("Performance selon la durée d'extrait par dataset")
plt.xlabel("Durée (sec)")
plt.ylabel("Performance (ex: précision)")
plt.legend()
plt.grid(True)
plt.tight_layout()

all_values = df[durees + conditions]
ymin = all_values.min().min()-0.02

plt.ylim(ymin, ymin + 0.16)

plt.show()

# --- 2. Graphique des performances pour conditions audio particulières ---
plt.figure(figsize=(10, 6))
for dataset in df['Datasets'].unique():
    subset = df[df['Datasets'] == dataset]
    plt.plot(conditions, subset[conditions].values.flatten(), marker='o', label=dataset)
plt.title("Performance sur conditions audio spécifiques par dataset")
plt.xlabel("Conditions audio")
plt.ylabel("Performance")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# --- 3. Barres comparant la moyenne des performances sur durées vs conditions ---
df['moyenne_durees'] = df[durees].mean(axis=1)
df['moyenne_conditions'] = df[conditions].mean(axis=1)
width = 0.35

plt.figure(figsize=(10, 6))
plt.bar(df['Datasets'], df['moyenne_durees'], width=width, label='Moyenne durées')
plt.bar(df['Datasets'], df['moyenne_conditions'], width=width, label='Moyenne conditions', alpha=0.7, bottom=df['moyenne_durees'])
plt.title("Moyenne des performances : Durée vs Conditions audio")
plt.ylabel("Performance moyenne")
plt.legend()
plt.grid(axis='y')
plt.tight_layout()
plt.show()
