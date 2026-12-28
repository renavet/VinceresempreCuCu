# Cucù: swap or keep?

[Versione italiana](README.md)

The optimal strategy for **Cucù** (also **Salta Cavallo** in Naples) with a 40-card deck: a calculator, proofs, and code to check every number. The game is related to Ranter-Go-Round and Chase the Ace.

## What to do

1. You were handed a **higher** card than yours: keep it, you are safe.
2. You were handed a **lower or equal** card: swap.
3. Someone swapped, but not with you: swap only a 1 or a 2 (with 8 cards face down, almost always only a 1).
4. Nobody has swapped yet: swap if your card is equal to or lower than the number in the table.

| Cards face down | 1st | 2nd | 3rd | 4th | 5th | 6th | 7th | 8th |
|---|---|---|---|---|---|---|---|---|
| 2 | 4 | **5** |  |  |  |  |  |  |
| 3 | 4 | 5 | **5** |  |  |  |  |  |
| 4 | 3 | 4 | 4 | **5** |  |  |  |  |
| 5 | 3 | 3 | 4 | 4 | **4** |  |  |  |
| 6 | 3 | 3 | 3 | 4 | 4 | **4** |  |  |
| 7 | 3 | 3 | 3 | 3 | 4 | 4 | **4** |  |
| 8 | 2 | 2 | 3 | 3 | 3 | 3 | 3 | **4** |

Columns show when you act. Bold marks the last player, who draws from the deck. Count only the cards still face down, including yours.

![Gain if only you swap](docs/only-you_en.png)
![Gain if everyone may swap](docs/everyone_en.png)

## What is proved

- **If the others don't swap:** swapping every card up to 3 is right if and only if at most 5 cards are face down. Proved by hand in the [PDF](paper/cucu_en.pdf).
- **If everyone may swap:** the table is a Nash equilibrium, checked exactly by computer for 3 to 8 face-down cards. The gain from deviating is zero, computed with integers over all deals. With 2 cards a mixed strategy is needed.
- **Not proved:** that the equilibrium is unique, or that it is the best strategy against weak players. It looks at one round at a time and ignores the lives left.

## Assumed rules

Anyone dealt a king or a knight turns it up: those cards can't be swapped and are skipped. The last player may draw from the deck, and keeps their own card if they draw a figure. The lowest card loses a life; if there is a tie, all tied players lose one.

## Check the numbers

```bash
pip install -e ".[dev]"
pytest                          # formulas, equilibrium and simulation: under a minute
python scripts/build_data.py    # solve every case: about 5 minutes
python scripts/build_figures.py # README charts
python scripts/build_paper.py   # PDFs, needs pdflatex
python scripts/build_site.py    # website in dist/
```

| Folder | Contents |
|---|---|
| `src/cucu/exact.py` | proved formulas and a check by enumeration |
| `src/cucu/equilibrium.py` | finds and verifies the equilibrium |
| `src/cucu/simulate.py` | simulation that shares no code with the rest |
| `data/cucu.json` | single source for the site, charts and PDFs |
| `site/`, `paper/` | website and papers, in Italian and English |

## Publish the site

Push the repository to GitHub on the `main` branch, then choose **GitHub Actions** as the source under *Settings, Pages*. Every push runs the tests and, if they pass, updates the site.

## Earlier work

The game has already been studied, under other assumptions, in [Optimal Decision Strategies for the Generalized Cuckoo Card Game](https://www.techrxiv.org/doi/10.36227/techrxiv.21938495).

## Credits and licences

Text, code and calculations developed with the help of Claude, an AI. Code under MIT, text under CC BY 4.0.
