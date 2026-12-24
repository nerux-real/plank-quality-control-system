# Koka dēļu kvalitātes kontroles sistēma
## Uz mākslīgā intelekta redzi balstīta koka dēļu kvalitātes kontroles sistēma ar MI modeļa apmācību, defektu noteikšanu, Siemens PLC simulāciju (izmantojot S7 protokolu) un statistikas mājaslapu, kas darbojas reāllaikā.

[English README](README.md)

### Noklusējuma PLC servera ports ir 1102.
### Noklusējuma PLC statistikas mājaslapa ir pieejama http://127.0.0.1:5000
### Izmantotā Python versija: 3.15

## PLC saskarnes karte (DB1 - Komandas)

| Nobīde | Nosaukums | Tips | Kurš raksta | Apraksts |
|--------|-----------|------|-------------|----------|
| 0 | cmd_code | INT | Klients | 0=nekas, 1=PASS (izlaist), 2=DROP (izstumt) |
| 2 | part_id | INT | Klients | Detaļas numurs |
| 4.0 | new_cmd | BOOL | Klients | Iestata uz 1, kad komanda ir gatava, PLC atiestata uz 0 |

## PLC saskarnes karte (DB2 - Statuss)

| Nobīde | Nosaukums | Tips | Kurš raksta | Apraksts |
|--------|-----------|------|-------------|----------|
| 0 | heartbeat | INT | PLC | Palielinās katrā ciklā, parāda, ka simulators darbojas |
| 2 | line_state | INT | PLC | 0=apturēta, 1=darbojas, 2=kļūda, 3=avārijas stop |
| 4.0 | cmd_ack | BOOL | PLC | Komanda pieņemta |
| 4.1 | part_at_inspection | BOOL | PLC | Detaļa atrodas pārbaudes vietā |
| 4.2 | part_at_gate | BOOL | PLC | Detaļa atrodas pie izstumšanas vārtiem |
| 4.3 | pusher_active | BOOL | PLC | Stūmējs šobrīd ir aktīvs |
| 6 | waiting_part_id | INT | PLC | Detaļa, kas gaida rezultātu (0=neviena) |
| 8 | last_part_id | INT | PLC | Pēdējā apstrādātā detaļa |
| 10 | last_result | INT | PLC | 1=izlaista, 2=izstumta, 3=palaista garām |
| 12 | count_passed | DINT | PLC | Izlaisto detaļu skaits |
| 16 | count_rejected | DINT | PLC | Izstumto detaļu skaits |
| 20 | fault_code | INT | PLC | 0=nav kļūdas, 1=komanda nokavēta, 2=nezināma detaļa, 3=izstumšana neizdevās, 4=nezināma komanda |

> Pagaidām netiek simulēts: line_state 0, 2, 3; last_result 3; fault_code 1 un 3.

## Projektam nepieciešamo pakotņu instalēšana
``pip install -r requirements.txt``

## Izlasi pirms skriptu palaišanas
Izlem, vai vēlies datu kopu izveidot pats vai izmantot jau gatavos failus (sagatavotu datu kopu un apmācītu MI modeli). Ja izmanto gatavos, pārkopē mapi dataset un failu plank_model.pth no mapes **Ready assets** uz projekta saknes mapi. Ja vēlies datu kopu izveidot pats, izlasi norādījumus nākamajā sadaļā.

## Datu kopas manuāla izveide un sagatavošana
Projektā ir mape "photos". Tajā ir divu veidu fotoattēli - oriģinālie (neapgrieztie) un apmācībai paredzētie (apgrieztie). Vispirms visus labo dēļu fotoattēlus nosauc *L_{i}.jpg* (i palielinās ar katru fotoattēlu), bet bojāto dēļu fotoattēlus - *B_{i}.jpg*. Apgriez tos un ievieto mapē **DELI_Train/DELI**. Pēc tam *L_{i}.jpg* fotoattēlus sagriez vairākos segmentos, nosauc tos *L_{i}_s{y}.jpg*, kur i ir sagrieztā fotoattēla numurs un y ir segmenta numurs (0,1), un ievieto mapē L_segments. Kad apmācības dati ir nosaukti un apgriezti, palaid skriptu **preparations/prepare_dataset.py**, lai sagatavotu datu kopu apmācībai. Pēc tam palaid **preparations/train_model.py**, lai apmācītu MI modeli ar savu datu kopu. Rezultātā projekta saknes mapē jāparādās failam plank_model.pth. Tad projekts ir gatavs palaišanai.

## Kā palaist projektu?
Visu var palaist divos veidos - manuāli vai automātiski.
Vienkāršākais veids ir automātiskais: palaid skriptu **start_all.py**.
Ja palaid manuāli, vispirms palaid **plc_server.py** un tad izvēlies redzes klientu: fake testēšanai ņem attēlus no mapes, bet real izmanto datora vai IP kameru. Piemēram, palaid **vision_client_fake.py**. Pēc tam vari palaist arī **website/app.py**, lai redzētu rezultātu statistiku reāllaikā. Ja izmanto real klientu, nomaini kameru vai IP adresi skripta **vision_client_real.py** 54.-56. rindā.

![Statistikas mājaslapa](demo_pictures/website-screenshot.png)