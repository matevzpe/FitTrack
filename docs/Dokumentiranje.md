# Dokumentiranje FitTracka

## Zaledje

Iz korena projekta zaženi v virtualnem okolju s Python 3.12.

```sh
python -m pip install -r backend/requirements.txt "Sphinx>=8,<10"
python -m sphinx -E -W -b html backend/docs backend/docs/_build
```

Odpri backend/docs/_build/index.html. Gradnja uporabi začasno bazo SQLite v pomnilniku.
Vsak član naj svoje javne funkcije opiše z docstringom v slogu Google (povzetek, Args, Returns, Raises).
V backend/docs/index.rst dodaj naslov in direktivo za svoj obstoječi modul, na primer

```rst
.. automodule:: app.routers.users
   :members:
```

Modul teka se vključi samodejno, ko obstaja. Interaktivne klice preveri na /docs zagnanega API.

## Uporabniški vmesnik

Ko je v frontend/src koda TypeScript, izvedi v frontend. V obstoječem projektu najprej namesti tudi odvisnosti aplikacije.

```sh
npm install --save-dev typedoc@0.28.20 typescript@5.9.3 @types/react@19
npx typedoc --options typedoc.json
```

Odpri frontend/docs/_build/index.html. Za nove izvožene funkcije uporabi TSDoc.

```ts
/**
 * Vrne tempo v sekundah na kilometer.
 * @param seconds - Trajanje teka v sekundah.
 * @param km - Pozitivna razdalja v kilometrih.
 * @returns Zaokrožen tempo.
 */
export function paceSeconds(seconds: number, km: number) {
  return Math.round(seconds / km);
}
```

Map _build in node_modules ne dodajaj v Git. Pred oddajo znova zgradi dokumentacijo na združeni veji.

## Prispevki k skupinskemu poročilu

Za vsako zaključeno nalogo dodaj vrstico z dejanskimi podatki. Navedi tudi pregledovalca in povezavo do njegovega pregleda.

| Datum | Član | Sprint | Naloga in način izvedbe | Odločitev in razlog | Preizkus in rezultat | Issue, commit, PR, pregled |
|---|---|---|---|---|---|---|
| | | | | | | |

Poročilo razdeli na cilj in obseg, infrastrukturo, potek po sprintih, individualne prispevke vseh šestih članov, skupno delo in preglede, odločitve, težave z rešitvami ter končno stanje. Član 5 zbere prispevke in preveri povezave.
