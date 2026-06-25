import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, RepeatedKFold, RandomizedSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, roc_auc_score

def esegui_classificatore():
    df = pd.read_csv('tmdb_movies_clean.csv')
    # Estraiamo l'anno dalla release_date (es. "2010-05-15" -> 2010)
    df['release_year'] = pd.to_datetime(df['release_date']).dt.year
    # Contiamo quanti generi ha ogni film (es. "Action|Drama" -> 2). 
    df['genre_count'] = df['genre'].apply(lambda x: len(str(x).split(',')) if pd.notna(x) else 1)
    # Selezioniamo le feature (X) e il target (y)
    features = ['popularity', 'release_year', 'genre_count']
    X = df[features]
    y = df['status']
    # Suddivisione dataset
    X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
    )
    print("Dataset diviso: "+str(len(X_train))+" Righe per training,"+str(len(X_test))+" righe di test");
    #Scalanatura dei dati
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    #Valutazione Iniziale
    knn_base = KNeighborsClassifier()
    knn_base.fit(X_train_scaled, y_train)
    y_pred_base = knn_base.predict(X_test_scaled)
    print("\nclassification report del modello base:")
    print(classification_report(y_test, y_pred_base, zero_division=0))
    roc_base = roc_auc_score(y_test, knn_base.predict_proba(X_test_scaled), multi_class='ovr')
    print("\nROC AUC Score: "+str(roc_base))

    # Definiamo lo spazio dei parametri da cercare
    param_dist = {
    'n_neighbors': list(range(1,50)),
    'weights': ['uniform', 'distance'],       
    'metric': ['euclidean', 'manhattan', 'hamming'] 
    }

    # Cross-validation ripetuta per risultati più stabili
    cv = RepeatedKFold(n_splits=5, n_repeats=3, random_state=42)

    # RandomizedSearchCV
    random_search = RandomizedSearchCV(
    estimator=KNeighborsClassifier(),
    param_distributions=param_dist,
    n_iter=20,                  # 20 combinazioni casuali
    cv=cv,
    scoring='roc_auc_ovr',      # Ottimizziamo per il ROC AUC
    random_state=42,
    n_jobs=-1                   
    )
    random_search.fit(X_train_scaled, y_train)
    print("\nMigliori parametri trovati:" + str(random_search.best_params_))
    print("\nMiglior ROC AUC Score in Cross-Validation: "+ str(random_search.best_score_))
    # 7. VALUTAZIONE Finale
    knn_best = random_search.best_estimator_
    y_pred_best = knn_best.predict(X_test_scaled)
    print("\nClassification Report (Ottimizzato): ")
    print(classification_report(y_test, y_pred_best, zero_division=0))
    roc_best = roc_auc_score(y_test, knn_best.predict_proba(X_test_scaled), multi_class='ovr')
    print("ROC AUC Score (Ottimizzato): "+str(roc_best))
    # Confronto
    print("\nMIGLIORAMENTO: Il ROC AUC è passato da "+str(roc_base)+" a "+str(roc_best))
    # Predizione
    print("Inserisci i dati di un nuovo film per prevederne lo STATUS.")
    print("(Scrivi 'q' in qualsiasi campo per tornare al menu principale)\n")

    while True:
        pop_input = input("Inserisci la Popolarità del film (esempio: 45.0): ")
        if pop_input.lower() == 'q':
            break
        popularity = float(pop_input)
        year_input = input("Inserisci l'Anno di rilascio (esempio: 2024): ")
        if year_input.lower() == 'q':
            break
        release_year = int(year_input)
        genre_input = input("Inserisci il Numero di generi (esempio: 2): ")
        if genre_input.lower() == 'q':
            break
        genre_count = int(genre_input)
        nuovo_film = pd.DataFrame({
            'popularity': [popularity],
            'release_year': [release_year],
            'genre_count': [genre_count]
        })
        nuovo_film_scaled = scaler.transform(nuovo_film)
        predizione = knn_best.predict(nuovo_film_scaled)[0]
        probabilita = knn_best.predict_proba(nuovo_film_scaled)[0]
        print("\nRisultato predizione")
        print("Lo STATUS previsto per questo film è:"+str(predizione.upper()))
        print("\nDistribuzione delle probabilità tra le classi:")
        for classe, prob in zip(knn_best.classes_, probabilita):
            print("\n"+classe+": "+ str(prob * 100))    
