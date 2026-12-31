# Tek

Vpiši datum, kilometre, čas v obliki 00:25:00 in po želji opombo. Izberi **Shrani zasebno**. Pri 5 km v 25 minutah je tempo 5:00 min/km. V zgodovini klikni **Deli s prijatelji** ali **Prekliči deljenje**. Deljenje označi zapis za prikaz v skupnem viru objav.

Osebni seštevek zajema vse lastne teke od ponedeljka do nedelje. Lestvica upošteva samo deljene teke prijavljenega in potrjenih prijateljev. Isti seštevek razvrstimo po uporabniškem imenu. Osebe brez deljenega teka izpustimo.

## Povezovanje

- Član 1 v usmerjevalnik vključi privzeti izvoz iz frontend/src/pages/runs/RunsPage.tsx kot `<RunsPage key={user.id} request={request} />`. Stabilna funkcija request sprejme pot in RequestInit, doda osnovni URL in Authorization Bearer, ohrani glave, ob napaki vrže izjemo in vrne razčlenjen JSON. Vir objav naj preverja potrjeno prijateljstvo in runs.is_shared pri vsaki poizvedbi.
- Prijava uporablja app.auth.get_current_user_id. Brez nje API vrne 503. Za lestvico je potrebna tabela friendships s stolpci requester_id, addressee_id in status (accepted). Brez nje vrne 503 samo lestvica.
- V app/main.py ob združitvi ohrani usmerjevalnika users in runs. Oba uvozi pred create_all. Tabela runs nastane ob zagonu. Uporabnik ne določa user_id.
- V backend zaženi `python -m pytest -q tests/test_runs.py`. Testi uporabijo SQLite in nadomestijo prijavo. Nato na skupnem strežniku preveri še prijavo, MySQL in dva računa v viru objav.

| Klic | Rezultat |
|---|---|
| POST /runs | Zasebni tek. Primer telesa `{"date":"2026-12-31","distance_km":5,"duration_s":1500}` |
| GET /runs | Lastna zgodovina s tempom pace_s |
| PATCH /runs/{id}/share | Telo `{"is_shared":true}` ali false za preklic. Tuj ID vrne 404. |
| GET /runs/weekly?day=2026-12-31 | Osebna razdalja za teden izbranega dne |
| GET /runs/leaderboard?day=2026-12-31 | Lestvica za isti teden |

Stran pošlje lokalni datum. Brez day API uporabi trenutni datum UTC.
