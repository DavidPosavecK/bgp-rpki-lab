# Sigurnost internetskog usmjeravanja u GNS3

[Pregled projekta](../README.md) · [Postavljanje laboratorija](lab.md) · [Analiza incidenta](incident.md)

Cilj timskog projekta bio je provjeriti može li se veza vratiti dok drugi autonomni sustav još uvijek neovlašteno oglašava isti prefiks. U našem pokusu to je bilo moguće. Nakon uključivanja zaštite na R3, R5 primio je sva četiri odgovora na ping. Oglas s R4 povukli smo tek nakon te provjere.

## Kako čitati rezultate

1. **Početno stanje.** R1 oglašava mrežu `198.51.100.0/24` iz AS65010. R5 u [BGP tablici](../evidence/baseline-path.png) vidi putanju `65030 65020 65010`.
2. **Prekid veze.** R3 za isti prefiks prima i putanju `65040`. U ovom pokusu [odabire kraću putanju](../evidence/route-selection.png) prema R4. R4 odbacuje pakete preko rute Null0.
3. **Provjera izvorišta.** Routinator preko RTR-a dostavlja R3 lokalni zapis koji za taj prefiks dopušta AS65010. Pravilo ROV-IN odbija nevaljani oglas s R4. [Ispis na R3](../evidence/recovered-path.webp) potvrđuje povratak putanje preko R2.
4. **Odvojeni pokus.** Statički filtar AS_PATH odbija sve putanje primljene od R4 koje završavaju s AS65040. Takvo pravilo može odbiti i legitimne oglase tog sustava za druge prefikse.

## Što dokazi potvrđuju?

Prvi pokus bez zaštite završio je s [0/2 odgovora](../evidence/unprotected-ping.png). U ponovljenom incidentu zabilježili smo [0/4 prije intervencije](../evidence/incident-ping.png), [4/4 nakon uključivanja ROV-a](../evidence/recovered-ping.webp) i [4/4 nakon povlačenja oglasa](../evidence/cleanup-ping.png). Usporedba ta tri mjerenja pokazuje u kojem se koraku veza vratila.

[Tablica mjerenja](../results/measurements.csv) sadrži broj poslanih i primljenih paketa, gubitak i prosječni RTT u milisekundama. Prazno polje za RTT znači da odgovor nije stigao. Vrijeme BGP konvergencije nismo mjerili. Ovlaštenje je definirano lokalno putem SLURM-a, bez javno potpisanog ROA objekta.

## Što je potrebno za pregled?

Za čitanje rezultata dovoljan je preglednik. Za provjeru datoteka pokreni `py -3 tools/check_lab.py` u korijenskoj mapi na Windowsu ili `python3 tools/check_lab.py` u Ubuntuu. GNS3 je potreban za ponovno postavljanje mreže. Konfiguracije su rekonstruirane prema dokumentaciji i služe kao polazište.
