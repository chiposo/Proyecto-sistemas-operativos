import random
import time
import msvcrt
split=32
print("SIMULADOR DE MEJOR AJUSTE SISTEMAS OPERATIVOS\n")
print("CONFIGURACION\n")
#Aqui se pregunta lo que el usuario le quiere asignar a la maquina
#memoria
#pedimos el tipo de algoritmo que se desea usar
algoritmo=int(input("Algortimo: \n 1.Mejor ajuste \n 2.Buddy syste\n elige una opcion: "))
#1.Pedir valores
opmem=int(input("Memoria: \n 1. 1MB \n 2. 4MB \n 3. 8MB \n elige una opcion: "))
if(opmem==1):
    memoria_sel=1*1024
elif(opmem==2):
    memoria_sel=4*1024
elif(opmem==3):
    memoria_sel=8*1024

tamanoproceso=int(input("Tamano maximo de memomoria por proceso, escribir en KB: "))
quantumproceso=int(input("Ingresa el quantum maximo por proceso"))
quantumsistema=int(input("Ingresa el quantum del sistema"))

velocidadsel=1

#2. iniciar la memoria
memoria=[[0,memoria_sel,0]]
listaRR=[]
print("estado inicial del sistema\n")
print("Memoria: ",memoria)
print("Lista RR",listaRR)

#3.Generamos el proceso
idproceso=0
def generarproceso():
    global idproceso
    idproceso=idproceso+1
    tamano=random.randint(1,tamanoproceso)
    quantum=random.randint(1,quantumproceso)
    proceso=[idproceso,tamano,quantum]
    return proceso


procesopendiente=generarproceso()
print("proceso listo para entrar: ",procesopendiente)

#4. Mejor ajuste
def mejorajuste(proceso):
    mejor=-1

    #aqui leemos la memoria
    for i in range(len(memoria)):
        if(memoria[i][0]==0 and memoria[i][1]>=proceso[1]):
            if(mejor==-1 or memoria[i][1]<memoria[mejor][1]):
                mejor=i

    if(mejor==-1):
        return False
    sobrante=memoria[mejor][1]-proceso[1]

    if(sobrante>=split):
        memoria[mejor]=proceso
        memoria.insert(mejor+1,[0,sobrante,0])
    else:
        proceso[1]=memoria[mejor][1]
        memoria[mejor]=proceso

    listaRR.append(proceso)
    return True

#4.1 Buddy system

def buddysystem(proceso):
    mejor=-1
    #buscamos bloque dispponible
    for i in range(len(memoria)):
        if(memoria[i][0]==0 and memoria[i][1]>=proceso[1]):
            if(mejor==-1 or memoria[i][1]<memoria[mejor][1]):
                mejor=i

    if(mejor==-1):
        return False

    #dividiremos el bloque en mitades
    while(memoria[mejor][1]//2>=proceso[1] and memoria[mejor][1]//2>=split):
        mitad=memoria[mejor][1]//2

        print("dividiendo el bloque en dos de: ",mitad,"KB")
        memoria[mejor]=[0,mitad,0]
        memoria.insert(mejor+1,[0,mitad,0])

    #asignamos el bloque al proceso
    proceso[1]=memoria[mejor][1]
    memoria[mejor]=proceso
    listaRR.append(proceso)
    return True

#5. Round robin
def roundrobin():
    if(len(listaRR)==0):
        print("No hay procesos")
        return None

    proceso=listaRR.pop(0)
    print("Atendiendo proceso: ",proceso)
    proceso[2]=proceso[2]-quantumsistema

    if(proceso[2]<=0):
        proceso[2]=0
        print("Proceso terminado: ",proceso)
        return proceso
    else: 
        listaRR.append(proceso)
        return None

#6. Liberamos memoria y condensamos huecoss

def liberarmemoria(proceso):
    for i in range(len(memoria)):
        if(memoria[i][0]==proceso[0]):
            print("descargando proceso: ",proceso)
            memoria[i]=[0,proceso[1],0]
            break

def condensarhuecos():
    i=0
    direccion=0
    while(i<len(memoria)-1):
        tamano=memoria[i][1]
        if(memoria[i][0]==0 and memoria[i+1][0]==0):
            if(algoritmo==1 or (tamano==memoria[i+1][1] and direccion%(2*tamano)==0)):
                memoria[i][1]=memoria[i][1]+memoria[i+1][1]
                memoria.pop(i+1)
                print("Condensando huecos")
                i=0
                direccion=0
                continue
        direccion=direccion+tamano
        i=i+1



#7. Simulacion

ciclo=0
totalterminados=0


print("\n INICIANDO SIMULACION")
print("+ aumentar la velocidad")
print("- disminuir la velocidad")
print("S. terminar simulacion")

while True: 
    ciclo=ciclo+1
    print("\n-------------CICLO ",ciclo,"------")
    print("proceso listo para entrar: ",procesopendiente)

    #aqui seleccionaremos el algoritmo
    if(algoritmo==1):
        entro=mejorajuste(procesopendiente)
    else:
        entro=buddysystem(procesopendiente)

    if(entro):
        print("Entra proceso: ",procesopendiente)
        procesopendiente=generarproceso()
    else:
        print("No hay espacio para el proceso")

        
    print("Memoria: ",memoria)
    procesoterminado=roundrobin()

    if(procesoterminado !=None):
        liberarmemoria(procesoterminado)
        condensarhuecos()
        totalterminados=totalterminados+1

    print("Lista RR: ",listaRR)
    print("Memoria final: ",memoria)
    #print("Proceso pendiente: ",procesopendiente)
    time.sleep(velocidadsel)

    #Control de velocidad y paro
    if(msvcrt.kbhit()):
        tecla=msvcrt.getwch()

        if(tecla=="+" and velocidadsel>0.25):
            velocidadsel=velocidadsel/2
        elif(tecla=="-" and velocidadsel<4):
            velocidadsel=velocidadsel*2
        elif(tecla=="s" or tecla=="S"):
            break
print("\n Simulacion terminada")

#8. Estadisticas finales
memoriaocupada=0
for i in range(len(memoria)):
    if(memoria[i][0]!=0):
        memoriaocupada=memoriaocupada+memoria[i][1]
porcentaje=(memoriaocupada/memoria_sel)*100

print("\n estadisticas finales")
print("Total de procesos terminados: ",totalterminados)
print("total de memoria ocupada: ",round(porcentaje,2),"%")