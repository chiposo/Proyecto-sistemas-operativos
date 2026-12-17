import random
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

split=32
# MODIFICACIÓN GUI: Se conservan las funciones del código de consola.
def tamano_bloque(bloque):
    return bloques_asignados.get(bloque[0],bloque[1])

def imprimirmemoria():
    partes=[]
    direccion=0
    for bloque in memoria:
        if(direccion==memoria_sel//2 and direccion!=0):
            partes.append("|")
        if(bloque[0]==0):
            partes.append(f"[0,{bloque[1]},0]")
        else:
            partes.append(f"[[{bloque[0]},{bloque[1]},{bloque[2]}] {tamano_bloque(bloque)}]")
        direccion=direccion+tamano_bloque(bloque)
    print(" ".join(partes))

def generarproceso():
    global idproceso
    idproceso=idproceso+1
    tamano=random.randint(1,tamanoproceso)
    quantum=random.randint(1,quantumproceso)
    proceso=[idproceso,tamano,quantum]
    return proceso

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

    memoria[mejor]=proceso
    if(sobrante>0):
        memoria.insert(mejor+1,[0,sobrante,0])

    listaRR.append(proceso)
    return True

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

        # MODIFICACIÓN 3: Omitimos la impresión de cada split para el nuevo formato.
        memoria[mejor]=[0,mitad,0]
        memoria.insert(mejor+1,[0,mitad,0])

    #asignamos el bloque al proceso
    # MODIFICACIÓN 3: Conservamos el tamaño solicitado y guardamos el bloque aparte.
    bloques_asignados[proceso[0]]=memoria[mejor][1]
    memoria[mejor]=proceso
    listaRR.append(proceso)
    return True

def roundrobin():
    if(len(listaRR)==0):
        print("No hay procesos")
        return None

    proceso=listaRR.pop(0)
    # MODIFICACIÓN 4: Conservamos los tres datos originales en la salida de RR.
    if(algoritmo==1):
        print("Atendiendo proceso: ",proceso)
    else:
        print(f"Atendiendo proceso: [{proceso[0]},{proceso[1]},{proceso[2]}]")
    proceso[2]=proceso[2]-quantumsistema

    if(proceso[2]<=0):
        proceso[2]=0
        # MODIFICACIÓN 4: Mensaje de finalización según el algoritmo.
        if(algoritmo==1):
            print("Proceso terminado: ",proceso)
        else:
            print(f"Proceso {proceso[0]} terminado")
        return proceso
    else: 
        listaRR.append(proceso)
        return None

def liberarmemoria(proceso):
    for i in range(len(memoria)):
        if(memoria[i][0]==proceso[0]):
            # MODIFICACIÓN 5: Liberamos el bloque completo, no solo el tamaño solicitado.
            if(algoritmo==1):
                print("descargando proceso: ",proceso)
            tamano=tamano_bloque(memoria[i])
            memoria[i]=[0,tamano,0]
            bloques_asignados.pop(proceso[0],None)
            break

def condensarhuecos():
    i=0
    direccion=0
    while(i<len(memoria)-1):
        # MODIFICACIÓN 6: Calculamos la dirección real con el tamaño del bloque.
        tamano=tamano_bloque(memoria[i])
        if(memoria[i][0]==0 and memoria[i+1][0]==0):
            if(algoritmo==1 or (tamano==memoria[i+1][1] and direccion%(2*tamano)==0)):
                memoria[i][1]=memoria[i][1]+memoria[i+1][1]
                memoria.pop(i+1)
                # MODIFICACIÓN 6: Conservamos el mensaje original en Mejor Ajuste.
                if(algoritmo==1):
                    print("Condensando huecos")
                i=0
                direccion=0
                continue
        direccion=direccion+tamano
        i=i+1

# MODIFICACIÓN GUI: Sustituimos input, teclado y sleep por controles y after.
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")
app=ctk.CTk()
app.title("Simulador S.O. - Memoria y Round Robin")
app.geometry("1050x720")
app.minsize(760,600)
app.configure(fg_color="#eef1f5")
app.grid_columnconfigure(0,weight=1)
app.grid_rowconfigure(4,weight=1)

def panel(fila):
    f=ctk.CTkFrame(app,fg_color="white",corner_radius=8)
    f.grid(row=fila,column=0,sticky="nsew",padx=16,pady=5)
    return f

ctk.CTkLabel(app,text="Simulador S.O. | Memoria y Round Robin",font=("Arial",24,"bold")).grid(row=0,column=0,sticky="w",padx=20,pady=12)
config=panel(1)
campos=[]
for i,t in enumerate(["Algoritmo","Memoria","Máx. proceso (KB)","Quantum máximo","Quantum sistema"]):
    config.grid_columnconfigure(i,weight=1)
    ctk.CTkLabel(config,text=t).grid(row=0,column=i,padx=6,pady=(8,0))
    if i==0: w=ctk.CTkOptionMenu(config,values=["Mejor ajuste","Buddy System"])
    elif i==1: w=ctk.CTkOptionMenu(config,values=["1 MB","4 MB","8 MB"]); w.set("4 MB")
    else:
        w=ctk.CTkEntry(config,width=100); w.insert(0,["700","10","3"][i-2])
    w.grid(row=1,column=i,padx=6,pady=(0,10),sticky="ew")
    campos.append(w)
control=panel(2)
mem_panel=panel(3)
ctk.CTkLabel(mem_panel,text="Estado de la memoria",font=("Arial",17,"bold")).pack(anchor="w",padx=12,pady=5)
canvas=tk.Canvas(mem_panel,height=65,bg="white",highlightthickness=0)
canvas.pack(fill="x",padx=12,pady=5)
info=ctk.CTkLabel(mem_panel,text="Azul: ocupado   |   Gris: libre")
info.pack(anchor="w",padx=12)
contenido=panel(4)
contenido.grid_columnconfigure(0,weight=1); contenido.grid_columnconfigure(1,weight=2)
contenido.grid_rowconfigure(1,weight=1)
ctk.CTkLabel(contenido,text="Lista Round Robin",font=("Arial",17,"bold")).grid(row=0,column=0,pady=5)
ctk.CTkLabel(contenido,text="Consola de eventos",font=("Arial",17,"bold")).grid(row=0,column=1,pady=5)
rr=ctk.CTkTextbox(contenido,fg_color="#f1f4f8",font=("Consolas",13))
rr.grid(row=1,column=0,sticky="nsew",padx=8,pady=8)
log=ctk.CTkTextbox(contenido,fg_color="#202936",text_color="white",font=("Consolas",12))
log.grid(row=1,column=1,sticky="nsew",padx=8,pady=8)
rr.configure(state="disabled"); log.configure(state="disabled")
estado=ctk.CTkLabel(app,text="Configura los parámetros e inicia la simulación")
estado.grid(row=5,column=0,pady=8)
activo=False
pausado=False
pendiente=None
memoria=[]

# MODIFICACIÓN GUI: Los print de las funciones originales van a la consola gráfica.
def print(*args,sep=" ",end="\n"):
    log.configure(state="normal")
    log.insert("end",sep.join(map(str,args))+end)
    log.see("end")
    log.configure(state="disabled")

def dibujar(event=None):
    canvas.delete("all")
    if not memoria: return
    ancho=max(canvas.winfo_width()-2,1)
    x=1
    for b in memoria:
        tam=tamano_bloque(b)
        w=ancho*tam/memoria_sel
        canvas.create_rectangle(x,5,x+w,58,fill="#a9d4fa" if b[0] else "#d6d9df",outline="#65758b")
        if w>=48: canvas.create_text(x+w/2,31,text=(f"P{b[0]}" if b[0] else "Libre")+f"\n{tam} KB",font=("Arial",10))
        x+=w

canvas.bind("<Configure>",dibujar)

def actualizar():
    dibujar()
    rr.configure(state="normal"); rr.delete("1.0","end")
    rr.insert("end","ID | KB | Quantum\n"+"\n".join(str(p) for p in listaRR))
    rr.configure(state="disabled")
    libre=sum(b[1] for b in memoria if b[0]==0)
    estado.configure(text=f"Ciclo: {ciclo}   |   Libre: {libre} KB   |   Ocupada: {memoria_sel-libre} KB   |   Terminados: {totalterminados}")

def iniciar():
    global algoritmo,memoria_sel,tamanoproceso,quantumproceso,quantumsistema,memoria,listaRR,bloques_asignados,idproceso,procesopendiente,ciclo,totalterminados,activo,pausado,en_espera
    if activo: return
    try:
        algoritmo=1 if campos[0].get()=="Mejor ajuste" else 2
        memoria_sel=int(campos[1].get().split()[0])*1024
        tamanoproceso,quantumproceso,quantumsistema=[int(w.get()) for w in campos[2:]]
        if not 1<=tamanoproceso<=memoria_sel or min(quantumproceso,quantumsistema)<1: raise ValueError
    except ValueError:
        messagebox.showerror("Configuración inválida","Usa enteros positivos y un tamaño máximo que no exceda la memoria."); return
    memoria=[[0,memoria_sel,0]]; listaRR=[]; bloques_asignados={}
    idproceso=ciclo=totalterminados=0; en_espera=False
    procesopendiente=generarproceso()
    log.configure(state="normal"); log.delete("1.0","end"); log.configure(state="disabled")
    for w in campos: w.configure(state="disabled")
    activo=True; pausado=False; boton_pausa.configure(text="Pausar")
    ejecutar_ciclo()

def ejecutar_ciclo():
    global ciclo,totalterminados,procesopendiente,en_espera,pendiente
    pendiente=None
    if not activo or pausado: return
    ciclo=ciclo+1
    print("\n-------------CICLO ",ciclo,"------")
    # MODIFICACIÓN 7: Mostramos el proceso nuevo solo en su primer intento.
    if(algoritmo==1):
        print("proceso listo para entrar: ",procesopendiente)
    elif(not en_espera):
        print(f"Proceso nuevo: [{procesopendiente[0]},{procesopendiente[1]},{procesopendiente[2]}]")

    #aqui seleccionaremos el algoritmo
    if(algoritmo==1):
        entro=mejorajuste(procesopendiente)
    else:
        entro=buddysystem(procesopendiente)

    # MODIFICACIÓN 7: Mensajes de espera y asignación para Buddy System.
    if(entro):
        if(algoritmo==1):
            print("Entra proceso: ",procesopendiente)
        elif(en_espera):
            print(f"Proceso [{procesopendiente[0]},{procesopendiente[1]},{procesopendiente[2]}] asignado a memoria")
        en_espera=False
        procesopendiente=generarproceso()
    else:
        if(algoritmo==1):
            print("No hay espacio para el proceso")
        else:
            print(f"Proceso [{procesopendiente[0]},{procesopendiente[1]},{procesopendiente[2]}] en espera de memoria")
            en_espera=True

    # MODIFICACIÓN 8: Imprimimos la memoria antes de atender el proceso.
    if(algoritmo==1):
        print("Memoria: ",memoria)
    else:
        imprimirmemoria()
    procesoterminado=roundrobin()

    if(procesoterminado !=None):
        liberarmemoria(procesoterminado)
        condensarhuecos()
        totalterminados=totalterminados+1

    # MODIFICACIÓN 8: Nuevo formato de RR, memoria final y memoria libre.
    if(algoritmo==1):
        print("Lista RR: ",listaRR)
        print("Memoria final: ",memoria)
    else:
        print("Lista RR:")
        print("".join(f"[{p[0]},{p[1]},{p[2]}]" for p in listaRR))
        print("Estado de la memoria:")
        imprimirmemoria()
        memorialibre=sum(bloque[1] for bloque in memoria if bloque[0]==0)
        print("Memoria libre:",memorialibre,"KB")
    #print("Proceso pendiente: ",procesopendiente)
    actualizar()
    pendiente=app.after(int(velocidad.get()*1000),ejecutar_ciclo)

def pausar():
    global pausado,pendiente
    if not activo: return
    pausado=not pausado
    boton_pausa.configure(text="Continuar" if pausado else "Pausar")
    if pausado and pendiente is not None:
        app.after_cancel(pendiente); pendiente=None
    elif not pausado: ejecutar_ciclo()

def detener():
    global activo,pendiente,pausado
    if not activo: return
    activo=False; pausado=False
    if pendiente is not None: app.after_cancel(pendiente); pendiente=None
    for w in campos: w.configure(state="normal")
    boton_pausa.configure(text="Pausar")
    print("\nSimulacion terminada")
    print("Total de procesos terminados:",totalterminados)
    ocupada=sum(tamano_bloque(b) for b in memoria if b[0]!=0)
    print("total de memoria ocupada:",round(ocupada/memoria_sel*100,2),"%")

ctk.CTkButton(control,text="Iniciar",command=iniciar,fg_color="#28864a").pack(side="left",padx=8,pady=10)
boton_pausa=ctk.CTkButton(control,text="Pausar",command=pausar,fg_color="#64748b"); boton_pausa.pack(side="left",padx=8)
ctk.CTkButton(control,text="Detener",command=detener,fg_color="#c84b4b").pack(side="left",padx=8)
ctk.CTkLabel(control,text="Intervalo (s)").pack(side="left",padx=8)
velocidad=ctk.CTkSlider(control,from_=0.25,to=4,number_of_steps=15,width=130); velocidad.set(1); velocidad.pack(side="left",padx=8)
app.mainloop()
