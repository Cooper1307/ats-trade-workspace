Subject: Re: YS-BLD170A Controller - Bedradingsschema & Bevestiging U,V,W Kortsluitremming

Beste heer Santermans,

Hartelijk dank voor uw snelle en verhelderende toelichting. U heeft volkomen gelijk over de remwerking!

Hieronder vindt u de exacte bevestiging van de U,V,W-kortsluitremming én een overzichtelijke, niet-vervormende aansluittabel voor uw werkplaats in Hasselt.

====================================================================
DEEL 1: BEVESTIGING VAN DE INTERNE U,V,W KORTSLUITREMMING
====================================================================

Uw technische analyse klopt 100%:
1. Werking van de controller bij 1500 µs (Middenstand / Nulstroom):
   - Zodra het PWM-stuursignaal terugkeert naar de neutrale 1500 µs, sluit de microcontroller van de YS-BLD170A alle onderste MOSFET's (Low-side) gelijktijdig kort naar massa (GND).
   - Hierdoor worden de fasen U, V en W van de motoren intern met elkaar doorverbonden.
   - De draaiende borstelloze motoren werken direct als kortgesloten generatoren: de inductieve tegen-EMK wekt een enorme elektromagnetische tegenkracht op, waardoor de wielen direct en krachtig worden afgeremd (dynamische kortsluitremming).
2. Geen externe "negatieve remmen" nodig:
   - Omdat u geen elektromagnetische veerdrukremmen heeft, blijven de klemmen [B+] en [B-] op de controller simpelweg ONGEBRUIKT. De wielen remmen automatisch puur op de motorfasen.
   *(Opmerking voor zware hellingen: Omdat tegen-EMK afneemt wanneer het toerental 0 nadert, levert kortsluitremming maximale vertraging tijdens uitloop en sterke stilstandweerstand op vlakke en matige hellingen. Bij extreme hellingen en zware belading kan een zeer lichte kruip optreden omdat er geen fysieke mechanische tandvergrendeling is).*

====================================================================
DEEL 2: EXACTE AANSLUITTABEL (BEDRADINGSSCHEMA COCKPIT)
====================================================================

Om weergaveproblemen in uw e-mailprogramma te vermijden, volgt hier de exacte aansluitlijst per klem:

[A. STUUR- & VOEDINGSCIRCUIT (Vanaf 20-polige connector)]:
-----------------------------------------------------------------------------------------
Aansluitklem op Controller │ Bestemming / Component                  │ Functie
-----------------------------------------------------------------------------------------
Klem [5V]                  │ Voeding (+) PWM-Omvormer (Servotester)  │ +5V Hulpvoeding
Klem [0V]                  │ Massa (-) PWM-Omvormer & Gemeenschappelijk│ 0V Signaalmassa (GND)
Klem [CH1] & Klem [CH2]    │ Parallel verbonden met Signaal (PWM Uit)│ Gelijktijdige synchrone
                           │ van de PWM-omvormer                     │ loop voor- en achterwiel
Klemmen [B+] en [B-]       │ NIET AANSLUITEN (Open laten)            │ Niet nodig (geen remspoel)
-----------------------------------------------------------------------------------------

[B. AANSLUITING VAN DE COCKPIT-COMPONENTEN OP HET SYSTEEM]:
-----------------------------------------------------------------------------------------
Component                  │ Aansluiting op het systeem               │ Werking
-----------------------------------------------------------------------------------------
5K Ohm Potentiometer       │ Buitenste pin 1 --> Klem [5V]           │ Levert de variabele
                           │ Buitenste pin 2 --> Klem [0V] (GND)     │ stuurspanning:
                           │ Middelste loper --> Signaalingang       │ 2.5V = Neutraal (1500 µs)
                           │                     van uw stuurtoestel │ 5.0V = Max vooruit (2000 µs)
                           │                                         │ 0.0V = Max achteruit (1000 µs)
-----------------------------------------------------------------------------------------
Start / Stop Schakelaar    │ Als verbreekcontact (NC) geplaatst      │ Onderbreekt het 5V signaal:
(Noodstop)                 │ in de 5V voedingslijn naar de omvormer  │ signaal valt direct weg,
                           │                                         │ controller activeert de
                           │                                         │ U,V,W-kortsluitremming!
-----------------------------------------------------------------------------------------
Vooruit / Achteruit        │ Geschakeld via uw stuurtoestel          │ Keert de pulswaarde om
Schakelaar                 │                                         │ tussen 1500-2000 µs (vooruit)
                           │                                         │ en 1000-1500 µs (achteruit)
-----------------------------------------------------------------------------------------

[C. DIP-SWITCH INSTELLING (OP BEIDE CONTROLLERS)]:
- Schakelaar 1# van de rode DIP-switch: Omhoog zetten naar "ON / H" (Synchrone modus).
- Schakelaar 3# en 4#: Gebruiken om eventueel de draairichting van motor 1# of 2# om te keren indien een wiel mechanisch verkeerd om draait.

Met deze zuivere aansluiting behoudt u uw volledige 4x4 differentiële besturing én de automatische U,V,W-kortsluitremming bij gas los.

Hopelijk biedt deze tabel u de helderheid die u nodig heeft voor de opbouw. Veel succes in de werkplaats!

Met vriendelijke groet,

Cooper Chen
Technical Sales Director
ATS International Trading
E-mail: cooper.c@atstrading.cn