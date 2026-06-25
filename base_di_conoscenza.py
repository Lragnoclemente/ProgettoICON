import pandas as pd
import pytholog as pl
import re

def genera_kb():
    df = pd.read_csv('tmdb_movies_clean.csv')
    # Pulisco il titolo per avere una ricerca che sia tollerante a maiuscole/minuscole e punteggiatura
    df['title_search'] = df['title'].str.lower().str.replace(r'[^\w\s]', '', regex=True).str.strip()
	# Genero fatti prolog
    facts = []
    for index, row in df.iterrows():
        movie_id = f"m{index}" # ID univoco
        title = str(row['title']).strip().replace("'", "\\'")
        year = int(pd.to_datetime(row['release_date']).year)
        vote = float(row['vote_average'])
        status = str(row['status']).strip().replace("'", "\\'")
        facts.append(f"film({movie_id}, '{title}').")
        facts.append(f"anno({movie_id}, {year}).")
        facts.append(f"voto({movie_id}, {vote}).")
        facts.append(f"status({movie_id}, '{status}').")
        genres = str(row['genre']).split(',')
        for g in genres:
            clean_g = g.strip().replace("'", "\\'")
            if clean_g and clean_g.lower() != 'nan':
                facts.append(f"genere({movie_id}, '{clean_g}').")
    # Genero regole
    rules = [
    # Regola 1: Trova l'anno di un film
    "trova_anno(ID, Anno) :- anno(ID, Anno).",
    
    # Regola 2: Trova i generi di un film
    "trova_genere(ID, Genere) :- genere(ID, Genere).",
    
    #Refola 3: Trova lo status di un film
    "trova_status(ID, Stato) :- status(ID,Status).",
    
    # Regola 4: Confronta i voti di due film dati i loro ID
    "confronta_voti(ID1, ID2, Voto1, Voto2) :- voto(ID1, Voto1), voto(ID2, Voto2).",
    # Regola 5: Confronta i generi di due film
    "stesso_genere(ID1, ID2, Genere) :- genere(ID1, Genere), genere(ID2, Genere)."
    ]
    # Kb
    kb = pl.KnowledgeBase("tmdb_kb_estesa")
    kb(facts + rules)
    
    def trova_dati_film(titolo_input):
        titolo_cercato = titolo_input.lower().strip()
        for index, row in df.iterrows():
            titolo_film = str(row['title']).lower()
            if titolo_cercato in titolo_film:
                movie_id = "m" + str(index)
                return movie_id, row['title'], row['genre'], row['status']
    
    while True:
        print("1. Cerca i generi di un film")
        print("\n2. Trova l'anno di uscita di un film")
        print("\n3. Confronta il voto di due film")
        print("\n4. Trova lo status di un film");
        print("\n5. Trova i generi che due film hanno in comune");
        print("\n6. Esci");
        scelta = input("\nScegli un'opzione (1-5): ")
        if scelta == '1':
            titolo = input("Titolo del film (es. Inception): ").strip()
            mid, reale, generi_df, status_df = trova_dati_film(titolo)
            if mid:
                query = f"trova_genere({mid}, Genere)"
                risultato_kb = kb.query(pl.Expr(query))
                if risultato_kb and len(risultato_kb) > 0:
                    print("\nGenere: "+str(generi_df))
                else:
                    print("\nGenere non trovato")
            else:
                print("\nFilm non trovato nel dataset.")
        elif scelta == '2':
            titolo = input("Titolo del film: ").strip()
            mid, reale, generi_df, status_df = trova_dati_film(titolo)
            if mid:
                query = f"trova_anno({mid}, Anno)"
                risultato_kb = kb.query(pl.Expr(query))
                if risultato_kb and len(risultato_kb) > 0:
                    anno_reale = int(pd.to_datetime(df.loc[df['title'] == reale, 'release_date'].iloc[0]).year)
                    print("\nData di uscita: "+str(anno_reale))
                else:
                    print("\nAnno di uscita non trovato")
            else:
                print("\nFilm non trovato nel dataset.")
        elif scelta == '3':
            titolo1 = input("Primo film: ").strip()
            titolo2 = input("Secondo film: ").strip()
            id1, reale1, _, _ = trova_dati_film(titolo1)
            id2, reale2, _, _ = trova_dati_film(titolo2)
            if id1 and id2:
                query = f"confronta_voti({id1}, {id2}, Voto1, Voto2)"
                risultato_kb = kb.query(pl.Expr(query))
                if risultato_kb and len(risultato_kb) > 0:
                    voto1 = df.loc[df['title'] == reale1, 'vote_average'].iloc[0]
                    voto2 = df.loc[df['title'] == reale2, 'vote_average'].iloc[0]
                    print("Film: "+str(reale1)+" Voto: "+str(voto1));
                    print("Film: "+str(reale2)+" Voto: "+str(voto2));
                    if voto1 > voto2:
                        print(str(reale1)+" ha un voto superiore.")
                    elif voto2 > voto1:
                        print(str(reale1)+" ha un voto superiore.")
                    else:
                        print("I due film hanno lo stesso voto.")
                else:
                    print("\nImpossibile confrontare i film.")
            else:
                print("\ni film non sono stati trovati.")
        elif scelta == '4':
            titolo = input("Titolo del film di cui vuoi conoscere lo status: ").strip()
            mid, reale, generi_df, status_df = trova_dati_film(titolo)
            if mid:
                query = f"trova_status({mid}, Stato)"
                risultato_kb = kb.query(pl.Expr(query))      
                stato_kb = status_df
                if risultato_kb and len(risultato_kb) > 0:
                    if isinstance(risultato_kb[0], dict):
                        stato_kb = risultato_kb[0].get('Stato', status_df)
                print("\n Lo status del film"+str(reale)+"è classificato come: "+str(stato_kb.upper()))
            else:
                print("\nFilm non trovato nel dataset.")
        # --- NUOVA OPZIONE 5 ---
        elif scelta == '5':
            titolo1 = input("Inserisci il primo film: ").strip()
            titolo2 = input("Inserisci il secondo film: ").strip()
            id1, reale1, generi_df1, _ = trova_dati_film(titolo1)
            id2, reale2, generi_df2, _ = trova_dati_film(titolo2)
            if id1 and id2:
                if id1 == id2:
                    print("\nHai inserito lo stesso film due volte")
                else:
                    res1 = kb.query(pl.Expr(f"trova_genere({id1}, Genere)"))
                    res2 = kb.query(pl.Expr(f"trova_genere({id2}, Genere)"))
                    generi1 = set()
                    generi2 = set()
                    for r in res1:
                        if isinstance(r, dict) and r.get('Genere'):
                            generi1.add(r.get('Genere').strip().lower())
                    for r in res2:
                        if isinstance(r, dict) and r.get('Genere'):
                            generi2.add(r.get('Genere').strip().lower())
                    if not generi1 or not generi2:
                        generi1 = set(g.strip().lower() for g in str(generi_df1).split(','))
                        generi2 = set(g.strip().lower() for g in str(generi_df2).split(','))
                    generi_comuni = generi1.intersection(generi2)
                    if generi_comuni:
                        lista_generi = ", ".join(generi_comuni)
                        print("\nI due film condividono i seguenti generi: "+str(lista_generi))
                    else:
                        print("\nI due film non condividono alcun genere.")
            else:
                print("\nUno o entrambi i film non sono stati trovati.")
        elif scelta == '6':
            break;
        else:
            print("\nOpzione non valida")        
                
                               