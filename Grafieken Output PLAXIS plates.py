import os
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# INSTELLINGEN
# =========================
excel_file = 'TU Delft keerwand inkoopstation zonder verankering.xlsx'

plot_keerwand = True
plot_ankerwand = False   # Zet op False als de ankerwand-sheets niet bestaan

plot_M = True
plot_Q = True
plot_N = True

invert_y_axis = False   # Zet op True als diepte naar beneden moet lopen

# Map waarin alle resultaten worden opgeslagen
output_folder = 'Resultaten moment_dwarskracht en normaallijn'
os.makedirs(output_folder, exist_ok=True)

# =========================
# HULPFUNCTIES
# =========================
def clean_columns(df):
    df.columns = df.columns.str.strip()
    return df

def lees_sheet(sheet_name):
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    return clean_columns(df)

def plot_lijn(df_huidig, df_nieuw, grootheid, excel_eenheid, plot_eenheid, wandnaam, omschrijving, output_folder):
    """
    Plot 1 grafiek voor één grootheid (M/Q/N) van één wand.
    excel_eenheid = exacte eenheid zoals die in Excel-kolomnamen staat
    plot_eenheid  = nette weergave voor de as-labels
    """
    hoofd_col = f'{grootheid} [{excel_eenheid}]'
    min_col = f'{grootheid}_min [{excel_eenheid}]'
    max_col = f'{grootheid}_max [{excel_eenheid}]'
    y_col = 'Y [m]'

    # Controle op kolommen
    benodigde_kolommen = [hoofd_col, min_col, max_col, y_col]
    for col in benodigde_kolommen:
        if col not in df_huidig.columns:
            raise KeyError(f"Kolom '{col}' niet gevonden in huidige situatie van {wandnaam}")
        if col not in df_nieuw.columns:
            raise KeyError(f"Kolom '{col}' niet gevonden in nieuwe situatie van {wandnaam}")

    fig, ax = plt.subplots(figsize=(10, 12))

    # Huidige situatie - hoofdwaarde
    ax.plot(
        df_huidig[hoofd_col],
        df_huidig[y_col],
        color='gray',
        linewidth=1.5,
        label=f'{grootheid} huidige situatie'
    )

    # Nieuwe situatie - hoofdwaarde
    ax.plot(
        df_nieuw[hoofd_col],
        df_nieuw[y_col],
        color='black',
        linewidth=1.5,
        label=f'{grootheid} nieuwe situatie'
    )

    # Nieuwe situatie - band min/max
    ax.fill_betweenx(
        df_nieuw[y_col],
        df_nieuw[min_col],
        df_nieuw[max_col],
        color='yellow',
        alpha=0.4,
        label=f'{grootheid}[min] - {grootheid}[max] nieuwe situatie'
    )

    # Huidige situatie - min/max lijnen
    ax.plot(
        df_huidig[min_col],
        df_huidig[y_col],
        color='red',
        linewidth=1,
        linestyle='--',
        label=f'{grootheid}[min] huidige situatie'
    )
    ax.plot(
        df_huidig[max_col],
        df_huidig[y_col],
        color='red',
        linewidth=1,
        linestyle='--',
        label=f'{grootheid}[max] huidige situatie'
    )

    # Labels
    ax.set_xlabel(f'{grootheid} [{plot_eenheid}]', fontsize=16)
    ax.set_ylabel('Y [m]', fontsize=16)
    ax.set_title(f'{omschrijving} {wandnaam}', fontsize=18)

    #Ticks
    ax.tick_params(axis='both', labelsize=14)

    if invert_y_axis:
        ax.invert_yaxis()

    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(loc='best', fontsize = 14)

    plt.tight_layout()

    # Bestandsnaam opslaan in output map
    bestandsnaam = f'{grootheid.lower()}lijn_{wandnaam}.png'
    save_path = os.path.join(output_folder, bestandsnaam)
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close(fig)

    print(f'Opgeslagen: {save_path}')

# =========================
# DEFINITIE VAN TE PLOTTEN GROOTHEDEN
# =========================
grootheden = []

# LET OP:
# excel_eenheid = exact zoals in Excel
# plot_eenheid  = wat je op de figuur wilt tonen

if plot_M:
    grootheden.append(('M', 'kN m/m', 'kNm/m′', 'Momentlijn'))

if plot_Q:
    grootheden.append(('Q', 'kN/m', 'kN/m′', 'Dwarskrachtlijn'))

if plot_N:
    grootheden.append(('N', 'kN/m', 'kN/m′', 'Normaalkrachtlijn'))

# =========================
# DATA PER WAND INLEZEN
# =========================
wanden = {}

if plot_keerwand:
    wanden['keerwand'] = {
        'huidig': lees_sheet('Huidige situatie keerwand'),
        'nieuw': lees_sheet('Nieuwe situatie keerwand')
    }

if plot_ankerwand:
    wanden['ankerwand'] = {
        'huidig': lees_sheet('Huidige situatie ankerwand'),
        'nieuw': lees_sheet('Nieuwe situatie ankerwand')
    }

# =========================
# PLOTTEN
# =========================
for wandnaam, data in wanden.items():
    df_huidig = data['huidig']
    df_nieuw = data['nieuw']

    for grootheid, excel_eenheid, plot_eenheid, omschrijving in grootheden:
        plot_lijn(
            df_huidig=df_huidig,
            df_nieuw=df_nieuw,
            grootheid=grootheid,
            excel_eenheid=excel_eenheid,
            plot_eenheid=plot_eenheid,
            wandnaam=wandnaam,
            omschrijving=omschrijving,
            output_folder=output_folder
        )