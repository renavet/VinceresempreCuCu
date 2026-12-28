# Cucù: scambio o tengo?

[English version](README.en.md)

La strategia ottima per il **Cucù** (a Napoli anche **Salta Cavallo**) con il mazzo da 40 carte: calcolatrice, dimostrazioni e codice per ricontrollare ogni numero.

## Che cosa fare

1. Ti hanno dato una carta **più alta** della tua: tieni, sei salvo.
2. Ti hanno dato una carta **più bassa o uguale**: scambia.
3. Qualcuno ha scambiato, ma non con te: scambia solo con 1 o 2 (con 8 carte coperte, quasi sempre solo con 1).
4. Nessuno ha ancora scambiato: scambia se la tua carta è uguale o più bassa del numero in tabella.

| Carte coperte | 1° | 2° | 3° | 4° | 5° | 6° | 7° | 8° |
|---|---|---|---|---|---|---|---|---|
| 2 | 4 | **5** |  |  |  |  |  |  |
| 3 | 4 | 5 | **5** |  |  |  |  |  |
| 4 | 3 | 4 | 4 | **5** |  |  |  |  |
| 5 | 3 | 3 | 4 | 4 | **4** |  |  |  |
| 6 | 3 | 3 | 3 | 4 | 4 | **4** |  |  |
| 7 | 3 | 3 | 3 | 3 | 4 | 4 | **4** |  |
| 8 | 2 | 2 | 3 | 3 | 3 | 3 | 3 | **4** |

Le colonne dicono quando parli. In grassetto c'è l'ultimo giocatore, che pesca dal mazzo. Conta solo le carte ancora coperte, compresa la tua.

![Guadagno se solo tu scambi](docs/only-you_it.png)
![Guadagno se scambiano tutti](docs/everyone_it.png)

## Che cosa è dimostrato

- **Se gli altri non scambiano:** scambiare ogni carta fino al 3 conviene se e solo se le carte coperte sono al massimo 5. Dimostrazione a mano, nel [PDF](paper/cucu_it.pdf).
- **Se scambiano tutti:** la tabella è un equilibrio di Nash, verificato in modo esatto al calcolatore da 3 a 8 carte coperte. Il guadagno di chi devia è zero, calcolato con numeri interi su tutte le distribuzioni. Con 2 carte serve una strategia mista.
- **Non è dimostrato** che l'equilibrio sia unico, né che sia la strategia migliore contro chi gioca male. Si guarda un giro alla volta, senza contare le vite rimaste.

## Regole supposte

Chi ha un re o un cavallo lo gira: quelle carte non si scambiano e si saltano. L'ultimo può pescare dal mazzo; se pesca una figura tiene la sua carta. Perde una vita la carta più bassa, e a pari merito la perdono tutti.

## Ricontrollare i conti

```bash
pip install -e ".[dev]"
pytest                          # formule, equilibrio e simulazione: meno di un minuto
python scripts/build_data.py    # risolve tutti i casi: circa 5 minuti
python scripts/build_figures.py # grafici del README
python scripts/build_paper.py   # PDF, serve pdflatex
python scripts/build_site.py    # sito in dist/
```

| Cartella | Contenuto |
|---|---|
| `src/cucu/exact.py` | formule dimostrate e controllo per enumerazione |
| `src/cucu/equilibrium.py` | calcolo e verifica dell'equilibrio |
| `src/cucu/simulate.py` | simulazione indipendente dal resto |
| `data/cucu.json` | unica fonte dei numeri di sito, grafici e PDF |
| `site/`, `paper/` | sito e articoli, in italiano e in inglese |

## Pubblicare il sito

Carica il repository su GitHub con il ramo `main`, poi scegli **GitHub Actions** come sorgente in *Settings, Pages*. A ogni push partono i test e, se passano, il sito si aggiorna.

## Lavori precedenti

Il gioco è già stato studiato, con altre ipotesi, in [Optimal Decision Strategies for the Generalized Cuckoo Card Game](https://www.techrxiv.org/doi/10.36227/techrxiv.21938495).

## Crediti e licenze

Testi, codice e calcoli sviluppati con l'aiuto di Claude, un'intelligenza artificiale. Codice MIT, testi CC BY 4.0.
