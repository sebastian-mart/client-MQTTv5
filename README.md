# Conspect al pachetelor MQTT
Urmează a pachetelor mqtt prin prisma funcționalitățiilor pe care le vom folosi
# CONNECT
Trimis către server dupa obținerea informațiilor de autentificare \
Informații necesare pentru creerea unui pachet connect:
* username
* parolă
* informații will (mesaj, will retain, will QoS)
* clean start
* timp keep alive
## Câmpuri a căror valoare depinde de inputul utilizatorului:
* Variable Header/Connect Flags/Will Retain
* Variable Header/Connect Flags/Will QoS (2 biți)
* Variable Header/Connect Flags/Clean Start
* Variable Header/Keep Alive (Two Byte Integer)
* Payload/Will Payload
* Payload/User Name
* Payload/Password
## Câmpuri a căror valoare este dată de aplicație: 
* Variable Header/Connect Flags/User Name Flag: 1 [hardcodat în funcția de encode]
* Variable Header/Connect Flags/Password Flag: 1 [hardcodat în funcția de encode]
* Variable Header/Connect Flags/Will Retain Flag: 1 [hardcodat în funcția de encode]
* Variable Header/Properties/Session Expiry Interval (Four Byte Integer): lipsește dacă clean sesion e setat și este [hardcoadt de funcția de send] altfel
* Variable Header/Properties/Recive Maximum (Two Byte Integer): [hardcodat în funcția de send] {stabilește numărul de QoS>0 concurente}
* Variable Header/Properties/Maximum Packet Size (Four Byte Integer): [hardcodat în funcția de send]
* Payload/Client Identifier: (UTF-8 Encoded String) [generat în funcția send plecând de la username] {este posibil ca serverul să stabilescă altă valoare pentru ClientID}
* Payload/Will Properties/Will Delay Interval: (Four Byte Integer) [hardcodat în funcția send]
* Payload/Will Topic: [generat după username] {urmează formatul stabilit mai jos}
## Câmpuri a căror valoare este dată de standard: 
* Fixed Header/MQTT Control Packet type:1
* Fixed Header/Flags:0
* Variable Header/Protocol Name: UTF-8 Encoded String cu val MQTT
* Variable Header/Protocol Version: 5
* Variable Header/Connect Flags/Rezerved: 0
# CONNACK
Pachet primit de la server pe care clientul îl așteaptă "un timp rezonabil" în faza de initiere a programului
Pachetul este verificat și dacă este formatat corect și indică comunicarea cu serverul (reson code corect etc) se pornesc mecanismele ce permit comunicarea utilizatorului cu serverul
## Câmpuri a căror valoare poate influența flow-ul aplicației
* Valriable Header/Connect Acknowledge Flags/Sesion Present {comportamentul e descris }
* Valriable Header/Connect Reason Code {dacă nu e zero progamul se închide și motivul este înregistrat în log dacă nu chiar trimis la utilizator}
* Variable Header/CONNACK Properties/Session Expiry Interval (Four Byte Integer) {dacă es235
3te prexent reprezintă valoarea folosită pentru session expiry}
* Variable Header/CONNACK Properties/Recive Maximum (Two Byte Integer) {poate fi diferit de cel trimis; dacă e absent e 65,535; dacă e 0 e eroare}
* Variable Header/CONNACK Properties/Maximum QoS (Byte) {2 dacă lipsește}
* Variable Header/CONNACK Properties/Maximum Packet Size (Four Byte Integer) {maxim dacă lipsește}
* Variable Header/CONNACK Properties/Server Keep Alive (Two Byte Integer) {dacă lipsește e valoarea setată de utilizator}
## Câmpuri a căror valoare este dată de standard
* Fixed Headr/MQTT Control Packet type:2
* Fixed Header/Flags:0
* Valriable Header/Connect Acknowledge Flags {primii 7 biți au valoarea 0}
# PUBLISH 
Pachet trimis și primit de aplicație
## Câmpuri a căror valoare este ține de modulul aplicație
* Fixed Header/PUBLISH Flags/Retain {la primire aplicația nu are un coportament diferit dacă este setat}
* Variable Header/Topic Name
* Payload
## Câmpuri a căror valoare este ține de modulul mqtt
* Fixed Header/MQTT Control Packet type (3)
* Fixed Header/PUBLISH Flags/DUP {la primire aplicația nu are un coportament diferit dacă este setat; aplicația retrimite pachete cu QoS 1 după o perioadă de timp fără primirea unui ackn}
* Fixed Header/PUBLISH Flags/QoS level [la trimitere este minimul ditre cel acceptat de server și cel dorit de utilizator; la primire dacă QoS >0 trebuie tratat ca atare]
* Variable Header/Packet Identifier [se ocupă modulul sesiune]
# PUBACK
Pachet gestionat de modulul sesiune
* Fixed Header/MQTT Control Packet type: 4
* Fixed Header/Flags: 0
* Variable Header/Packet Identifier [se ocupă modulul sesiune]
* Variable Header/Reason Code {înregistrat în log și eventual închis programul; aplicația nu prevede un sistem de anunțare a utilizatorului dacă un PUBLISH nu este trimis cu succes}
# PUBREC
Pachet gestionat de modulul sesiune
* Fixed Header/MQTT Control Packet type: 5
* Fixed Header/Flags: 0
* Variable Header/Packet Identifier [se ocupă modulul sesiune]
* Variable Header/Reason Code {înregistrat în log și eventual închis programul; aplicația nu prevede un sistem de anunțare a utilizatorului dacă un PUBLISH nu este trimis cu succes}
# PUBREL
Pachet gestionat de modulul sesiune
* Fixed Header/MQTT Control Packet type: 6
* Fixed Header/Flags: 2
* Variable Header/Packet Identifier [se ocupă modulul sesiune]
* Variable Header/Reason Code {înregistrat în log și eventual închis programul; aplicația nu prevede un sistem de anunțare a utilizatorului dacă un PUBLISH nu este trimis cu succes}
# PUBCOMP
Pachet gestionat de modulul sesiune
* Fixed Header/MQTT Control Packet type: 7
* Fixed Header/Flags: 0
* Variable Header/Packet Identifier [se ocupă modulul sesiune]
* Variable Header/Reason Code {înregistrat în log și eventual închis programul; aplicația nu prevede un sistem de anunțare a utilizatorului dacă un PUBLISH nu este trimis cu succes}
# SUBSCRIBE
Pachet trimis
* Fixed Header/MQTT Control Packet type: 8
* Fixed Header/Flags: 0
* Variable Header/Packet Identifier [se ocupă modulul sesiune]
* Payload/Topic Filer [generat de modulul aplicație] {1 topic filter per pachet}
* Payload/Subscription Options/Maximum QoS [ales de utilizator]
* Payload/Subscription Options/No Local [hardocodat ca 0 în funcția de encode]
* Payload/Subscription Options/Retain As Published [hardcodat ca 0 în ecnode] {nu afectează mesajele retain de la momentul subscribe-ului}
* Payload/Subscription Options/Retain Handling [hardcodat ca 1 în ecnode] {Send retained messages at subscribe only if the subscription does not currently exist; permite subscribții multiple fără a primi același mesaj retain de mai multe ori}
* Payload/Subscription Options/Rezerved: 0
# SUBACK
Pachet primit
* Fixed Header/MQTT Control Packet type: 9
* Fixed Header/Flags: 0
* Variable Header/Packet Identifier [se ocupă modulul sesiune]
* Payload/Reason Code {trecut în log}
# PINGREQ
Trimis pentru keep alive
* Fixed Header/MQTT Control Packet type: 12
* Fixed Header/Flags: 0
# PINGRESP
Primit, nu afectează flow-ul programului
* Fixed Header/MQTT Control Packet type: 13
* Fixed Header/Flags: 0
# DISCONNECT
Primirea lui trebuie să activeze mecnismul de oprire
* Fixed Header/MQTT Control Packet type: 13
* Fixed Header/Flags: 0
* Variable Header/Reason Code {trecut în log}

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