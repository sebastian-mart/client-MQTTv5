# Proiectarea Modulelor
## Modulul MQTT
Modulul gestionează conexiunea și comunicarea cu serverul mqtt și oferă o interfață ce permite **modulul aplicație** și utilizatorul să trimită/primească mesaje și să oprescă conexiunea (sau să primescă o notificare dacă se oprește din alte motive) \
Tratează diverse erori (de conexiune, de formatare pachet) prin activarea **mecanismului de oprie** \
Modulul MQTT va fi împărțit în mai multe submodule ce preiau din responsabilitățiile modulului mare, este de dorit ca acestea să fie în fișiere diferite pentru lizibilitatea codului (este posibil să apară probleme te tipul importuri ciclice) \ 
## Submodulul conexiune TCP
Un **wrapper** la modulul **socket** pentru a adăuga o serie de funcționalități
* oferă o **interfață** simplă modulului mqtt
* extragerea **pachetelor mqtt** din **fluxul de date** prin utilizarea câmpului **lungimea pachetului** (meota folosirii caracterlor separatoare precum '\n' intră în conflict cu diferitele câmpuri numerice)
* **tratarea excepțiilor** modulului socket pentru activarea **mecanismului de oprie**
## Submodulul decodificare/codificare pachet
Implementează rutinele de codificare și decodificare a pachetelor oeprând cu obiecte de tip **pachet** și activează **mecanismul de oprire** dacă detectează erori de formatare a pachetelor \
Obiectul **pachet** este un **named tuple** ce conține toate câmpurile pe care un pachet le-ar putea avea și de care aplicația se folosește, acestea fiind doar o selecție din toate câmuprile pe care le oferă standardul mqtt
## Submodulul sesiune
Implementează conceptul de **sesiune** așa cum este definit în standardul mqtt
* asigură așteptarea și trimiteresa pachetelor de tip acknowledge caracteristic mesajlor cu QoS > 0
* aisgură unicitatea **Packet Identifier-urilor**
* salvează sesiunea sau o încarcă în baza de date dacă este cazul
## Submodulul baza de date
Modulul manimulează unul sau mai multe fișiere xml ce compun baza de date
## Modulul aplicație
Menține **interfața grafică** și utilizează modulul mqtt pentru a publica mesaje și a se înregistra la **topciuri** ce respectă următoarea structură \
1. Topicuri de forma **Username/InformațiiPC**
- *Username* este usernameul utilizatorului care publică în unul în unul din sub-topicurile *InformațiiPC*
- *InformațiiPC* poate fi una din parmetrii monitorizați (încărcare procesor, memorie utilizată, temperatură etc.)
- Aplicația nu oferă posibilitatea de a publica mesaje îm topicul *Username* ci doar în sub-topicurile sale
2. Topicuri de tip **Will/Username**
- topicul unde este publicat mesajul will al utilizatorului *Username*
- metoda prin care se primesc mesajele will este descirsă mai jos
**Interfața grafică** se prezintă sub forma unei ferstre de tip **chat** unde pot fi văzute mesajele de pe topicurile la care utilizatorul e abonat și un imput de tip **terminal** unde utilizatorul introduce comenzi de forma
1. subscribe Username/InformațiePC [-s]
- nespcificare unui username este considerată o eroare
- dacă este prezentă opțiunea *-s* se trimite și un pachet de tip SIBSCRIBE la topicul Will/Username pentru a primi mesajul will
2. publish InformațiePC  [-r]
- utilizatorul care publică nu trebuie să își specifice numele în comandă
- dacă este prezentă opțiunea *-r* mesajul este de tip **retain**
> Este posibil ca **modulul aplicație** să fie împărțit în submodule asemănător **modulului mqtt**
## Modulul inițializare
O fereastră unde utilizatorul introduce informațiile de conectare, creează obiectul mqtt și dacă se stabilește conexiunea creează obiectul aplicație, relizează dependența între cele 2 și pornește aplicația
# Proiectarea firelor de execuție
## Segvența de initiere a programului
``` mermaid
sequenceDiagram
    initiere ->> initiere: informatii conectare
    initiere ->> Server: CONNECT
    Server ->> initiere: CONNACK
    create participant mqtt_fir_principal
    initiere ->> mqtt_fir_principal: <<creaza>>
    create participant aplicatie_fir_principal
    initiere ->> aplicatie_fir_principal: <<creaza>>
    activate initiere
    note right of initiere : se asteapta terminarea firelor mqtt si aplicatie
    mqtt_fir_principal ->> initiere: mqtt.join()
    aplicatie_fir_principal ->> initiere: aplicatie.join()
    destroy mqtt_fir_principal
    destroy aplicatie_fir_principal
    deactivate initiere
    note right of initiere: finalul programuui
```
## Cilcul de viață al firului mqtt și mecansimul keep alive
Firul mqtt se ocupă de inițierea firelor ce implementeză comportamntul de **client mqtt** după care așteaptă oprirea aplicației (în acest exemplu oprirea este făcută de utilizator)
``` mermaid 
sequenceDiagram
    create participant sesiune_conversatii
    mqtt_fir_principal ->> sesiune_conversatii: <<creaza>>
    create participant keep_alive
    create participant tcp_rcv
    mqtt_fir_principal ->> tcp_rcv: <<creaza>>
    mqtt_fir_principal ->> keep_alive: <<creaza>>
    activate mqtt_fir_principal
    note right of mqtt_fir_principal: se blocheaza pana la inchiderea aplicatiei
    keep_alive ->> Server : PINGREQ
    activate keep_alive
    note left of keep_alive: asteptare un timp apropiat de keep alive time
    Server ->> tcp_rcv: PINGRESP
    deactivate keep_alive
    keep_alive ->> Server : PINGREQ
    activate keep_alive
    note left of keep_alive: asteptare un timp apropiat de keep alive time
    Server ->> tcp_rcv: PINGRESP
    aplicatie_fir_principal ->> mqtt_fir_principal: close.relese
    deactivate mqtt_fir_principal
    mqtt_fir_principal ->> aplicatie_fir_principal : close_flag = 1
    mqtt_fir_principal ->> Server: DISCONECT
    mqtt_fir_principal ->> keep_alive: kill
    deactivate keep_alive
    activate aplicatie_fir_principal
    note right of aplicatie_fir_principal: se atentioneaza utilizatorul
    deactivate aplicatie_fir_principal
    mqtt_fir_principal ->> sesiune_conversatii: kill
    destroy keep_alive
    destroy sesiune_conversatii
```