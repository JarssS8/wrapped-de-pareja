import random,datetime as dt
R=random.Random(7)
A,B='Hugo 🐻','Marta ✨'
txt=["Buenos días amor","Ya estoy en la ofi","Qué tal la mañana?","Tengo un hambre…","Comemos juntos?","Te quiero","Te amo","jajajaja","JAJAJAJA","jeje","Vale","Llego en 10","Me voy a la ducha","Qué cenamos hoy?","Pizza?","Te echo de menos","Eres lo mejor","Mira esto","Qué guapa","Qué guapo","Perdón, estaba en una reunión","Ya salgo","Cuidado con el coche","Buenas noches","Descansa mi vida","Amor","Lo vemos esta noche?","Ponemos un podcast?","Mañana mercadillo?","Compramos billetes?","Mira este hotel","Qué ganas de viaje","Hoy gimnasio","Estoy reventado","No me lo puedo creer","Ahora te llamo","Gracias amor","Te paso la ubicación","Ya en casa","Mañana madrugo"]
media=["‎imagen omitida","‎sticker omitido","‎audio omitido","‎video omitido"]
lines=[]
def add(t,who,msg): lines.append(f"[{t.day}/{t.month}/{t.year%100}, {t.hour}:{t.minute:02d}:{t.second:02d}] {who}: {msg}")
t0=dt.datetime(2024,10,3,21,14,5)
add(t0,A,"Hola! Eres la del concierto del sábado?");add(t0+dt.timedelta(minutes=2),B,"Jajaja sí, la que te pisó 😅");add(t0+dt.timedelta(minutes=3),A,"Pues pisas fuerte, que lo sepas")
d=dt.date(2024,10,4)
while d<=dt.date(2026,12,10):
    if d.year==2026: n=R.choice([60,90,120,150,180,220]) if d.weekday()<5 else R.choice([20,40,60])
    else: n=R.choice([30,50,80])
    if d.month==2 and d.year==2026: n=int(n*2.2)
    for _ in range(n):
        h=R.choice([8,9,10,11,12,12,13,13,14,16,17,18,20,21,22,23,0])
        t=dt.datetime(d.year,d.month,d.day,h,R.randrange(60),R.randrange(60))
        who=A if R.random()<0.49 else B
        msg=R.choice(media) if R.random()<0.12 else R.choice(txt)+R.choice(["",""," 🧡"," 😂"," ❤️"])
        add(t,who,msg)
    d+=dt.timedelta(days=1)
lines[3:]=sorted(lines[3:],key=lambda s:dt.datetime.strptime(s[1:s.index(']')],'%d/%m/%y, %H:%M:%S'))
open('_chat.txt','w',encoding='utf-8').write("[3/10/24, 21:14:00] Hugo 🐻: ‎Los mensajes y las llamadas están cifrados de extremo a extremo.\n"+"\n".join(lines)+"\n")
print(len(lines))
rows=["Fecha,Descripción,Importe,Moneda,Pagado por,Categoría"]
trips=[("2026-01-17","Forfait esquí",128.0),("2026-02-14","Cena San Valentín",86.5),("2026-03-21","Hostal montaña",142.0),("2026-04-11","Vuelo Capadocia",389.9),("2026-04-13","Globo aerostático",320.0),("2026-05-09","Gasolina puente",61.2),("2026-06-20","Góndola Venecia",90.0),("2026-06-21","Hotel Venecia",268.0),("2026-07-12","Kayak lago",45.0),("2026-08-15","Chiringuito",54.3),("2026-09-26","Mercadillo",37.5),("2026-10-24","Casa rural",180.0),("2026-11-28","Cena aniversario",96.4),("2026-12-05","Furgoneta camper",245.0)]
for f,dsc,v in trips: rows.append(f"{f},{dsc},{v:.2f},EUR,{R.choice(['Hugo','Marta'])},{R.choice(['Viajes','Comida','Ocio'])}")
open('tricount_generado.csv','w').write("\n".join(rows)+"\n")
