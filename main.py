import os
import pulizia_dataset
import classificatore
import base_di_conoscenza
def main():
    dataset_pulito = "tmdb_movies_clean.csv";
    dataset_raw = "dataset_movies.csv";
    if not os.path.exists(dataset_pulito):
       print("\nIl dataset non risulta pulito. Procedo alla pulizia del dataset")
       if os.path.exists(dataset_raw):
           pulizia_dataset.esegui_pulizia()
           print("Pulizia completata con successo!")
       else:
           print("\nNon è stato trovato il dataset da pulire. Il programma si interrompera'")
           return
    else:
       print("\nIl dataset risulta pulito.")
       print("Salto la fase di pulizia e procedo direttamente al menu.")
    while True:
        print("\n==========")
        print("MENU PRINCIPALE")
        print("\n==========")
        print("1. Classificatore")
        print("2. Knowledge base")
        print("3. Esci dal programma")
        
        scelta = input("\nScegli un'opzione (1-3): ")
        
        if scelta == '1':
            classificatore.esegui_classificatore()            
        elif scelta == '2':
            base_di_conoscenza.genera_kb()
        elif scelta == '3':
            break     
        else:
            print("\nOpzione non valida. Inserisci 1, 2 o 3.")
       
if __name__ == "__main__":
    main()