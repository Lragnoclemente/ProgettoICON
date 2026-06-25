import pandas as pd
import numpy as np

def esegui_pulizia():
    df = pd.read_csv('dataset_movies.csv')
    # Rimuovo le righe con valori nulli 
    df_clean = df.dropna(subset=['vote_average', 'vote_count', 'popularity', 'title', 'genre'])
    # Rimuovo i film con 0 voti
    df_clean = df_clean[df_clean['vote_count'] > 0]
    # Definizione della categoria status
    def categorize_status(row):
        vote_count = row['vote_count']
        vote_avg = row['vote_average']
        if vote_count < 1000:
            return 'Sconosciuto'
        elif vote_avg < 6.5:
            return 'Deludente'
        elif vote_avg <= 7.5:
            return 'Solido'
        else:
            return 'Capolavoro'
    df_clean['status'] = df_clean.apply(categorize_status, axis=1)
    # Salvo il dataset pulito
    df_clean.to_csv('tmdb_movies_clean.csv', index=False)
    print("La pulizia del dataset è stata completa");
    # Informazioni sulla pulizia
    print("\nDistribuzione della nuova colonna 'status'")
    print(df_clean['status'].value_counts())
    print("\nPercentuali:")
    print(df_clean['status'].value_counts(normalize=True) * 100)
    print("\nAnteprima delle prime 5 righe")
    print(df_clean[['title', 'vote_average', 'vote_count', 'popularity', 'status']].head(10))