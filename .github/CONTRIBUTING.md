# FitTrack – delo z Gitom

1. Izberi nalogo (issue) in jo dodeli sebi.
2. Iz veje `develop` ustvari vejo `feature/<številka>-<opis>` ali `fix/<številka>-<opis>`. Za nalogo #4 je primer `feature/4-git-pravila`.
3. Vsak commit naj vsebuje eno spremembo. Sporočilo zapiši v obliki `tip: opis (#številka)`, na primer `docs: dodana pravila za Git (#4)`. Uporabi `feat`, `fix`, `docs`, `test` ali `chore`.
4. Odpri pull request v `develop` in izpolni [predlogo](pull_request_template.md). V opis dodaj številko naloge, na primer `Closes #4`.
5. Pred združitvijo razreši pripombe, preveri rezultate CI in pridobi odobritev vsaj enega drugega člana. PR združi avtor.

Na `main` in `develop` ne delamo neposrednih sprememb. Ob koncu sprinta združimo `develop` v `main` prek pull requesta.

Ker je privzeta veja `main`, po združitvi v `develop` dokončano nalogo zapri ročno.
